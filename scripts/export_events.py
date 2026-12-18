"""Write the shared sound timeline from a locally served composition."""
import argparse
import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    parser.add_argument("--out", default="events.json")
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    args = parser.parse_args()
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("PLAYWRIGHT_CHROME"))
        page = browser.new_page(viewport={"width": args.width, "height": args.height})
        page.goto(args.url)
        page.evaluate("window.__oneforallReady || window.__ready")
        data = page.evaluate("async () => ({dur:window.DUR, ev:await window.__events()})")
        browser.close()
    if not isinstance(data["ev"], list):
        parser.error("EV or __events() must provide an event array")
    out = Path(args.out)
    out.parent.mkdir(exist_ok=True, parents=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(len(data["ev"]), "events,", data["dur"], "seconds →", out)


if __name__ == "__main__":
    main()
