"""Read-only skill inventory and dependency report. Use --strict for the render environment."""
import argparse
import importlib.util
import json
from pathlib import Path
import os
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def tool(name, flag):
    exe = shutil.which(name)
    if not exe:
        return ""
    p = subprocess.run([exe, flag], capture_output=True, text=True, errors="replace")
    return (p.stdout or p.stderr).splitlines()[0] if p.returncode == 0 else ""


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--strict", action="store_true", help="also fail on missing combined-render dependencies")
    args = ap.parse_args()
    errors, missing = [], []
    compact = (ROOT / "COMPACT.md").is_file()
    presentation = ("WORKFLOW.md", "styles/README.md") if compact else ("gallery/styles.html", "gallery/gallery.html")
    for name in ("SKILL.md", "AGENTS.md", "README.md", "LICENSE", "MOTION.md", "DIRECTOR.md",
                 "TECHNIQUE.md", "MY-STYLES.md", "lib/motion.js", "lib/ui_kit.js", "lib/bridge.js",
                 "scripts/oneforall.mjs", "scripts/render.py", "templates/starter.html", "core/render/video.mjs",
                 *presentation, "references/integration.md"):
        if not (ROOT/name).is_file():
            errors.append(name)
    if (ROOT/"SKILL.md").is_file() and not (ROOT/"SKILL.md").read_text(encoding="utf8").startswith("---\nname: oneforall\n"):
        errors.append("skill name")
    catalog = json.loads((ROOT/"styleboard/catalog.json").read_text(encoding="utf8"))
    folders = {p.name for p in (ROOT/"styles").iterdir() if p.is_dir() and not p.name.startswith("_")}
    if folders != {s["slug"] for s in catalog} or len(folders) != len(catalog):
        errors.append("style list and catalog disagree")
    if compact:
        print("Compact skill | text catalog and production tools | demo media and full example projects in plugin")
    examples = () if compact else ("poster.jpg", "demo")
    for slug in folders:
        for name in ("style.json", "STYLE.md", "DEMO.md", *examples):
            if not (ROOT/"styles"/slug/name).exists():
                errors.append(f"{slug}/{name}")
    looks = json.loads((ROOT/"looks/looks.json").read_text(encoding="utf8"))["looks"]
    print("oneforall |", len(folders), "styles |", len({s["cat_en"] for s in catalog}), "categories |",
          len(looks), "looks |", len(list((ROOT/"cases").glob("*/README.md"))), "case studies")
    print("Structure:", "PASS" if not errors else "FAIL: "+", ".join(errors))
    print("Python:", sys.version.split()[0], sys.executable)
    if sys.version_info < (3, 11):
        missing.append("Python 3.11+")
    for name in ("node", "ffmpeg", "ffprobe"):
        v = tool(name, "--version" if name == "node" else "-version")
        print(name, v or "missing")
        if not v or (name == "node" and int(v.lstrip("v").split(".")[0]) < 20):
            missing.append(name)
    for package in ("playwright", "numpy", "PIL", "scipy", "soundfile", "soxr"):
        if not importlib.util.find_spec(package):
            missing.append(package)
    if "playwright" not in missing:
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as p:
                browser = p.chromium.launch(executable_path=os.environ.get("PLAYWRIGHT_CHROME"),
                                            args=["--disable-background-networking"], timeout=15000)
                print("Chromium:", browser.version)
                browser.close()
        except Exception as exc:
            missing.append("Chromium")
            print(str(exc).splitlines()[0])
    print("Combined renderer:", "missing "+", ".join(missing) if missing else "ready")
    print("Local Node packages:", ", ".join(m for m in ("playwright-core","three") if
          (ROOT/"node_modules"/m/"package.json").exists()) or "none (needed for Node rendering or 3D)")
    extras = [m for m in ("fontTools", "brotli", "matplotlib", "cv2", "kokoro_onnx", "faster_whisper",
                          "edge_tts", "numba", "misaki") if not importlib.util.find_spec(m)]
    if extras:
        print("Optional modules missing:", ", ".join(extras))
    packs = json.loads((ROOT/"tools/assets.json").read_text(encoding="utf8"))["packs"]
    print("Optional pack archives absent from .release:", ", ".join(p["file"] for p in packs.values()
          if not (ROOT/".release"/p["file"]).is_file()) or "none")
    print("Check extracted assets separately. No downloads were attempted.")
    print("LIB="+str(ROOT))
    return int(bool(errors or (args.strict and missing)))


if __name__ == "__main__":
    sys.exit(main())
