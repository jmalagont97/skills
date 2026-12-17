#!/usr/bin/env python3
"""Deterministic CLI helper for the MARP skill.

Subcommands:
  check-env       Discover node/npx, Chromium/Brave, LibreOffice, and pdftoppm.
  validate-md     Lint Marp Markdown before export (transitions, SVG, MathJax, images).
  export          Export Marp Markdown to html, pdf, pptx-solid, pptx-editable.
  render-preview  Render PDF pages to PNGs using pdftoppm.
  verify-outputs  Structurally verify generated HTML, PDF, and PPTX deliverables.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def find_browser() -> str | None:
    env_chrome = os.environ.get("CHROME_PATH")
    if env_chrome and os.path.isfile(env_chrome) and os.access(env_chrome, os.X_OK):
        return env_chrome

    for name in (
        "chromium",
        "chromium-browser",
        "google-chrome",
        "google-chrome-stable",
        "brave",
        "brave-browser",
        "microsoft-edge",
    ):
        found = shutil.which(name)
        if found:
            return found

    home = Path.home()
    patterns = [
        str(home / ".cache/puppeteer/chrome/*/chrome-linux64/chrome"),
        str(home / ".cache/ms-playwright/chromium-*/chrome-linux64/chrome"),
    ]
    for pattern in patterns:
        matches = sorted(glob.glob(pattern), reverse=True)
        for m in matches:
            if os.path.isfile(m) and os.access(m, os.X_OK):
                return m
    return None


def inspect_env() -> dict:
    node = shutil.which("node")
    npm = shutil.which("npm")
    npx = shutil.which("npx")
    browser = find_browser()
    libreoffice = shutil.which("libreoffice") or shutil.which("soffice")
    pdftoppm = shutil.which("pdftoppm")
    pdfinfo = shutil.which("pdfinfo")

    missing = []
    if not npx:
        missing.append({"tool": "npx / node", "impact": "All exports", "hint": "Install Node.js LTS (provides node, npm, npx)."})
    if not browser:
        missing.append({"tool": "Chromium / Chrome / Brave", "impact": "pdf, pptx-solid, pptx-editable", "hint": "Install chromium or google-chrome, or set CHROME_PATH."})
    if not libreoffice:
        missing.append({"tool": "libreoffice / soffice", "impact": "pptx-editable", "hint": "Install LibreOffice (e.g., sudo apt install libreoffice)."})
    if not pdftoppm:
        missing.append({"tool": "pdftoppm", "impact": "render-preview visual inspection", "hint": "Install poppler-utils (e.g., sudo apt install poppler-utils)."})

    supported_formats = []
    if npx:
        supported_formats.append("html")
        if browser:
            supported_formats.extend(["pdf", "pptx-solid"])
            if libreoffice:
                supported_formats.append("pptx-editable")

    return {
        "tools": {
            "node": node,
            "npm": npm,
            "npx": npx,
            "browser": browser,
            "libreoffice": libreoffice,
            "pdftoppm": pdftoppm,
            "pdfinfo": pdfinfo,
        },
        "supported_formats": supported_formats,
        "missing": missing,
        "ready": bool(npx and browser),
    }


def cmd_check_env(args: argparse.Namespace) -> int:
    report = inspect_env()
    out_path = Path(args.output)
    write_json(out_path, report)
    print(f"Success! Environment report written to: {out_path}")
    return 0 if report["tools"]["npx"] else 1


def split_frontmatter_and_slides(text: str) -> tuple[str, list[str]]:
    fm = ""
    body = text
    m = re.match(r"\A---\s*\n(.*?)\n---\s*\n", text, flags=re.DOTALL)
    if m:
        fm = m.group(1)
        body = text[m.end() :]
    slides = re.split(r"\n---\s*\n", body)
    return fm, slides


def cmd_validate_md(args: argparse.Namespace) -> int:
    in_path = Path(args.input)
    out_path = Path(args.output)
    if not in_path.is_file():
        write_json(out_path, {"ok": False, "errors": [f"Input file not found: {in_path}"], "warnings": [], "stats": {}})
        print(f"Error: Input file not found: {in_path}", file=sys.stderr)
        return 1

    text = in_path.read_text(encoding="utf-8")
    fm, slides = split_frontmatter_and_slides(text)
    errors: list[str] = []
    warnings: list[str] = []

    if not fm:
        errors.append("Missing YAML frontmatter at top of Markdown file.")
    else:
        if not re.search(r"(?m)^marp:\s*true\b", fm):
            errors.append("Frontmatter must include 'marp: true'.")
        if not re.search(r"(?m)^math:\s*mathjax\b", fm):
            warnings.append("Frontmatter should set 'math: mathjax' for portable inline SVG equations.")
        if re.search(r"(?m)^transition\s*:", fm):
            errors.append("Slide-to-slide 'transition:' directive in frontmatter is forbidden (breaks intra-slide progressive builds).")

    if re.search(r"<!--\s*_transition\s*:", text):
        errors.append("Per-slide '<!-- _transition: ... -->' directives are forbidden (breaks intra-slide progressive builds).")

    # Check blank lines inside <svg>...</svg>
    for idx, m in enumerate(re.finditer(r"<svg\b[^>]*>.*?</svg>", text, flags=re.DOTALL | re.IGNORECASE), start=1):
        svg_block = m.group(0)
        if re.search(r"\n\s*\n", svg_block):
            errors.append(f"SVG block #{idx} contains blank line(s), which breaks CommonMark HTML block parsing.")

    # Check duplicate IDs inside <defs>...</defs> across the document
    defs_ids: dict[str, int] = {}
    for defs_m in re.finditer(r"<defs\b[^>]*>(.*?)</defs>", text, flags=re.DOTALL | re.IGNORECASE):
        for id_m in re.finditer(r'\bid\s*=\s*["\']([^"\']+)["\']', defs_m.group(1)):
            ident = id_m.group(1)
            defs_ids[ident] = defs_ids.get(ident, 0) + 1
    dup_ids = sorted(k for k, v in defs_ids.items() if v > 1)
    if dup_ids:
        errors.append(f"Duplicate SVG <defs> id(s) across frames (breaks HTML rendering): {', '.join(dup_ids[:10])}")

    # Check raw $...$ inside HTML <table>...</table> blocks
    for idx, tbl_m in enumerate(re.finditer(r"<table\b[^>]*>.*?</table>", text, flags=re.DOTALL | re.IGNORECASE), start=1):
        if re.search(r"(?<!\\)\$[^$\n]+\$", tbl_m.group(0)):
            errors.append(f"HTML <table> #{idx} contains raw '$...$' math; Markdown-it does not parse MathJax inside raw HTML tables. Use HTML <i>/<sup>/<sub> or Markdown pipe tables.")

    # Check external image references (must be 100% inline SVG)
    for img_m in re.finditer(r"!\[[^\]]*\]\(([^)]+)\)", text):
        target = img_m.group(1).strip()
        if not target.startswith("data:"):
            errors.append(f"External Markdown image reference forbidden (use inline SVG): {target}")
    for img_m in re.finditer(r'<img\b[^>]*\bsrc\s*=\s*["\']([^"\']+)["\']', text, flags=re.IGNORECASE):
        target = img_m.group(1).strip()
        if not target.startswith("data:"):
            errors.append(f"External <img> reference forbidden (use inline SVG): {target}")

    stats = {
        "frames": len(slides),
        "svg_blocks": len(re.findall(r"<svg\b", text, flags=re.IGNORECASE)),
        "defs_unique_ids": len(defs_ids),
        "bytes": len(text.encode("utf-8")),
    }
    ok = len(errors) == 0
    write_json(out_path, {"ok": ok, "errors": errors, "warnings": warnings, "stats": stats})
    if ok:
        print(f"Success! Validation passed ({stats['frames']} frames). Report: {out_path}")
        return 0
    print(f"Validation failed with {len(errors)} error(s). Report: {out_path}", file=sys.stderr)
    return 1


def run_marp(cmd: list[str], cwd: Path, env: dict[str, str], timeout: int) -> tuple[int, str, str]:
    proc = subprocess.run(cmd, cwd=str(cwd), env=env, capture_output=True, text=True, timeout=timeout)
    return proc.returncode, proc.stdout, proc.stderr


def cmd_export(args: argparse.Namespace) -> int:
    in_path = Path(args.input).resolve()
    out_dir = Path(args.out_dir).resolve()
    out_path = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)

    if not in_path.is_file():
        write_json(out_path, {"ok": False, "error": f"Input file not found: {in_path}", "exports": {}})
        print(f"Error: Input file not found: {in_path}", file=sys.stderr)
        return 1

    env_info = inspect_env()
    npx = env_info["tools"]["npx"]
    browser = args.chrome_path or env_info["tools"]["browser"]
    libreoffice = env_info["tools"]["libreoffice"]

    if not npx:
        write_json(out_path, {"ok": False, "error": "npx not found on PATH.", "exports": {}})
        print("Error: npx not found on PATH.", file=sys.stderr)
        return 1

    requested = [f.strip().lower() for f in args.formats.split(",") if f.strip()]
    valid_tokens = {"html", "pdf", "pptx-solid", "pptx-editable"}
    unknown = [f for f in requested if f not in valid_tokens]
    if unknown:
        write_json(out_path, {"ok": False, "error": f"Unsupported format(s): {', '.join(unknown)}", "exports": {}})
        print(f"Error: Unsupported format(s): {', '.join(unknown)}", file=sys.stderr)
        return 1

    base_env = os.environ.copy()
    if browser:
        base_env["CHROME_PATH"] = browser

    results: dict[str, dict] = {}
    all_ok = True

    for fmt in requested:
        if fmt == "html":
            dest = out_dir / f"{args.name}.html"
            cmd = [
                npx, "--yes", "@marp-team/marp-cli", str(in_path),
                "--html", "--bespoke.transition=false", "--bespoke.progress",
                "-o", str(dest),
            ]
        elif fmt == "pdf":
            if not browser:
                results[fmt] = {"ok": False, "error": "Missing Chromium/Chrome/Brave binary for PDF export.", "hint": "Install chromium or set CHROME_PATH."}
                all_ok = False
                continue
            dest = out_dir / f"{args.name}.pdf"
            cmd = [npx, "--yes", "@marp-team/marp-cli", str(in_path), "--html", "--pdf", "-o", str(dest)]
        elif fmt == "pptx-solid":
            if not browser:
                results[fmt] = {"ok": False, "error": "Missing Chromium/Chrome/Brave binary for PPTX export.", "hint": "Install chromium or set CHROME_PATH."}
                all_ok = False
                continue
            dest = out_dir / f"{args.name}_solido.pptx"
            cmd = [npx, "--yes", "@marp-team/marp-cli", str(in_path), "--html", "--pptx", "-o", str(dest)]
        else:  # pptx-editable
            if not browser or not libreoffice:
                missing_parts = []
                if not browser:
                    missing_parts.append("Chromium/Chrome/Brave")
                if not libreoffice:
                    missing_parts.append("LibreOffice")
                results[fmt] = {
                    "ok": False,
                    "error": f"Missing {' and '.join(missing_parts)} for editable PPTX export.",
                    "hint": "Install missing dependencies (e.g., sudo apt install libreoffice chromium).",
                }
                all_ok = False
                continue
            dest = out_dir / f"{args.name}_editable.pptx"
            cmd = [npx, "--yes", "@marp-team/marp-cli", str(in_path), "--html", "--pptx", "--pptx-editable", "-o", str(dest)]

        try:
            rc, stdout, stderr = run_marp(cmd, in_path.parent, base_env, args.timeout)
            if rc == 0 and dest.is_file() and dest.stat().st_size > 0:
                results[fmt] = {"ok": True, "path": str(dest), "bytes": dest.stat().st_size}
            else:
                all_ok = False
                results[fmt] = {"ok": False, "error": f"Marp CLI exited with code {rc}", "stderr": stderr[-1000:]}
        except subprocess.TimeoutExpired:
            all_ok = False
            results[fmt] = {"ok": False, "error": f"Timed out after {args.timeout}s"}

    write_json(out_path, {"ok": all_ok, "browser_used": browser, "exports": results})
    if all_ok:
        print(f"Success! Exported {len(requested)} format(s). Report: {out_path}")
        return 0
    print(f"Export completed with errors. Report: {out_path}", file=sys.stderr)
    return 1


def cmd_render_preview(args: argparse.Namespace) -> int:
    pdf_path = Path(args.pdf).resolve()
    out_dir = Path(args.out_dir).resolve()
    out_path = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)

    pdftoppm = shutil.which("pdftoppm")
    if not pdftoppm:
        write_json(out_path, {"ok": False, "error": "pdftoppm not found. Install poppler-utils.", "images": []})
        print("Error: pdftoppm not found.", file=sys.stderr)
        return 1
    if not pdf_path.is_file():
        write_json(out_path, {"ok": False, "error": f"PDF not found: {pdf_path}", "images": []})
        print(f"Error: PDF not found: {pdf_path}", file=sys.stderr)
        return 1

    for old in out_dir.glob("slide-*.png"):
        old.unlink()

    prefix = out_dir / "slide"
    cmd = [pdftoppm, "-png", "-r", str(args.dpi)]
    if args.first_page is not None:
        cmd.extend(["-f", str(args.first_page)])
    if args.last_page is not None:
        cmd.extend(["-l", str(args.last_page)])
    cmd.extend([str(pdf_path), str(prefix)])

    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        write_json(out_path, {"ok": False, "error": proc.stderr.strip(), "images": []})
        print(f"Error rendering PDF preview: {proc.stderr}", file=sys.stderr)
        return 1

    images = [str(p) for p in sorted(out_dir.glob("slide-*.png"))]
    write_json(out_path, {"ok": True, "count": len(images), "images": images})
    print(f"Success! Rendered {len(images)} preview PNG(s). Report: {out_path}")
    return 0


def verify_pptx(zp: Path, expected_frames: int, expect_editable: bool) -> dict:
    if not zp.is_file() or zp.stat().st_size == 0:
        return {"ok": False, "error": f"Missing or empty PPTX: {zp}"}
    with zipfile.ZipFile(zp) as z:
        slides = sorted(n for n in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n))
        media = [n for n in z.namelist() if n.startswith("ppt/media/")]
        text_runs = 0
        for s in slides:
            root = ET.fromstring(z.read(s))
            text_runs += sum(1 for el in root.iter() if el.tag.endswith("}t") and (el.text or "").strip())
    ok = len(slides) == expected_frames and (text_runs > 0 if expect_editable else len(media) >= expected_frames)
    return {
        "ok": ok,
        "path": str(zp),
        "bytes": zp.stat().st_size,
        "slides": len(slides),
        "media_files": len(media),
        "editable_text_runs": text_runs,
    }


def cmd_verify_outputs(args: argparse.Namespace) -> int:
    out_dir = Path(args.out_dir).resolve()
    out_path = Path(args.output)
    expected = args.expected_frames
    formats = [f.strip().lower() for f in args.formats.split(",") if f.strip()]

    checks: dict[str, dict] = {}
    all_ok = True

    for fmt in formats:
        if fmt == "html":
            hp = out_dir / f"{args.name}.html"
            if not hp.is_file() or hp.stat().st_size == 0:
                checks[fmt] = {"ok": False, "error": f"Missing or empty HTML: {hp}"}
                all_ok = False
            else:
                html = hp.read_text(encoding="utf-8")
                sections = len(re.findall(r"<section\b", html))
                transitions = len(re.findall(r"data-transition=", html))
                svgs = len(re.findall(r"<svg\b", html))
                ok = sections == expected and transitions == 0
                if not ok:
                    all_ok = False
                checks[fmt] = {
                    "ok": ok,
                    "path": str(hp),
                    "bytes": hp.stat().st_size,
                    "sections": sections,
                    "data_transition_attrs": transitions,
                    "svg_elements": svgs,
                }
        elif fmt == "pdf":
            pp = out_dir / f"{args.name}.pdf"
            if not pp.is_file() or pp.stat().st_size == 0:
                checks[fmt] = {"ok": False, "error": f"Missing or empty PDF: {pp}"}
                all_ok = False
            else:
                header = pp.read_bytes()[:5]
                pages = None
                pdfinfo = shutil.which("pdfinfo")
                if pdfinfo:
                    proc = subprocess.run([pdfinfo, str(pp)], capture_output=True, text=True)
                    m = re.search(r"(?m)^Pages:\s*(\d+)", proc.stdout)
                    if m:
                        pages = int(m.group(1))
                ok = header == b"%PDF-" and (pages is None or pages == expected)
                if not ok:
                    all_ok = False
                checks[fmt] = {"ok": ok, "path": str(pp), "bytes": pp.stat().st_size, "pages": pages}
        elif fmt == "pptx-solid":
            res = verify_pptx(out_dir / f"{args.name}_solido.pptx", expected, expect_editable=False)
            if not res["ok"]:
                all_ok = False
            checks[fmt] = res
        elif fmt == "pptx-editable":
            res = verify_pptx(out_dir / f"{args.name}_editable.pptx", expected, expect_editable=True)
            if not res["ok"]:
                all_ok = False
            checks[fmt] = res

    write_json(out_path, {"ok": all_ok, "expected_frames": expected, "checks": checks})
    if all_ok:
        print(f"Success! Verified {len(formats)} output(s) ({expected} frames). Report: {out_path}")
        return 0
    print(f"Verification failed. Report: {out_path}", file=sys.stderr)
    return 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Marp Presentation Builder CLI")
    sub = p.add_subparsers(dest="command", required=True)

    p_env = sub.add_parser("check-env", help="Check node, npx, Chromium/Brave, LibreOffice, pdftoppm")
    p_env.add_argument("--output", required=True, help="Output JSON report path")
    p_env.set_defaults(func=cmd_check_env)

    p_val = sub.add_parser("validate-md", help="Validate Marp Markdown before export")
    p_val.add_argument("--input", required=True, help="Input Marp .md path")
    p_val.add_argument("--output", required=True, help="Output JSON report path")
    p_val.set_defaults(func=cmd_validate_md)

    p_exp = sub.add_parser("export", help="Export Marp Markdown to requested formats")
    p_exp.add_argument("--input", required=True, help="Input Marp .md path")
    p_exp.add_argument("--out-dir", required=True, help="Destination directory for exported files")
    p_exp.add_argument("--name", required=True, help="Base filename without extension")
    p_exp.add_argument("--formats", required=True, help="Comma-separated: html,pdf,pptx-solid,pptx-editable")
    p_exp.add_argument("--chrome-path", default=None, help="Optional explicit Chromium/Chrome binary path")
    p_exp.add_argument("--timeout", type=int, default=180, help="Per-format export timeout in seconds")
    p_exp.add_argument("--output", required=True, help="Output JSON report path")
    p_exp.set_defaults(func=cmd_export)

    p_ren = sub.add_parser("render-preview", help="Render PDF pages to PNGs for visual inspection")
    p_ren.add_argument("--pdf", required=True, help="Input PDF path")
    p_ren.add_argument("--out-dir", required=True, help="Scratch directory for PNGs")
    p_ren.add_argument("--dpi", type=int, default=120, help="Render DPI")
    p_ren.add_argument("--first-page", type=int, default=None, help="Optional first page")
    p_ren.add_argument("--last-page", type=int, default=None, help="Optional last page")
    p_ren.add_argument("--output", required=True, help="Output JSON report path")
    p_ren.set_defaults(func=cmd_render_preview)

    p_ver = sub.add_parser("verify-outputs", help="Verify exported HTML, PDF, and PPTX files")
    p_ver.add_argument("--out-dir", required=True, help="Directory containing exported files")
    p_ver.add_argument("--name", required=True, help="Base filename without extension")
    p_ver.add_argument("--expected-frames", type=int, required=True, help="Expected number of frames/slides")
    p_ver.add_argument("--formats", required=True, help="Comma-separated formats to verify")
    p_ver.add_argument("--output", required=True, help="Output JSON report path")
    p_ver.set_defaults(func=cmd_verify_outputs)

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
