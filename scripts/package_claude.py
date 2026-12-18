"""Build the two Claude upload formats from a oneforall checkout. Python 3.11+, standard library."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ".claude-plugin/plugin.json"
MARKET = ".claude-plugin/marketplace.json"
ENTRY = "skills/oneforall/SKILL.md"
SKILL = "skills/oneforall/"
RELEASE_FILES = {MANIFEST, MARKET, ENTRY, "docs/CLAUDE_INSTALL.md", "scripts/package_claude.py"}
BLOCKED = {".git", ".venv", ".env", ".env.local", ".release", "__pycache__", "node_modules"}
FILM_GUIDES = {"AGENTS.md", "DIRECTOR.md", "MOTION.md", "TECHNIQUE.md", "MY-STYLES.md"}
NOTICE = """# Compact edition

Use styles/README.md and styleboard/catalog.json to find styles. Each style has
STYLE.md, style.json and DEMO.md. Treat links to sample footage, posters, demo
code, galleries and 3D sample assets as references to the full distribution.
Use the supplied starter and core tools for original projects. Use local media
provided by the user. For the sample library, use the full plugin or checkout.
Never fetch missing assets without permission. Read LICENSE before reusing material.
"""


def require(ok, message):
    if not ok:
        raise ValueError(message)


def safe(name):
    p = PurePosixPath(name)
    require(name and p.as_posix() == name and not p.is_absolute()
            and "\\" not in name and ":" not in name and ".." not in p.parts
            and p.parts and p.parts[0] not in {"out", "films"}
            and not BLOCKED.intersection(p.parts) and not p.name.startswith(".env.")
            and p.suffix.lower() not in {".zip", ".pyc", ".pfx", ".pem", ".key"},
            f"Unexpected package path: {name}")
    return p


def read_source(base_zip):
    if base_zip:
        # Use the downloaded repository ZIP as a file list only, never extract it.
        with ZipFile(base_zip) as z:
            files = [i.filename for i in z.infolist() if not i.is_dir()]
            require(len({n.partition("/")[0] for n in files}) == 1,
                    "Expected a single GitHub source folder.")
            names = {n.partition("/")[2] for n in files} | RELEASE_FILES
    else:
        top = subprocess.check_output(["git", "rev-parse", "--show-toplevel"], cwd=ROOT, text=True)
        require(Path(top.strip()).resolve() == ROOT, "Run inside a oneforall checkout.")
        raw = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
        names = set(raw.decode("utf-8").split("\0")) - {""}
    require(RELEASE_FILES <= names, "Add the Claude distribution files to Git before building.")
    source = {}
    for name in sorted(names):
        p = ROOT / safe(name)
        require(p.resolve().is_relative_to(ROOT) and not p.is_symlink() and p.is_file(),
                f"Missing or unsafe source: {name}")
        data = p.read_bytes()
        if b"\0" not in data[:8192] and p.suffix.lower() not in {
                ".bin", ".mp4", ".ttf", ".woff2", ".jpg", ".png", ".gif", ".jpeg", ".webp"}:
            data = data.replace(b"\r\n", b"\n")
        source[name] = data
    return source


def is_compact_file(name):
    if name in FILM_GUIDES | {"LICENSE", "REUSE.toml", "package.json", "package-lock.json",
                            "styleboard/catalog.json", "styles/README.md", "tools/assets.json",
                            "tools/fetch.sh"}:
        return True
    if re.fullmatch(r"requirements(?:-[a-z]+)?\.txt", name):
        return True
    if name.startswith(("LICENSES/", "lib/", "looks/", "references/", "templates/")):
        return True
    if name.startswith("core/"):
        return not name.startswith("core/assets/")
    if name.startswith("scripts/"):
        return name not in {"scripts/package_claude.py", "scripts/catalog.py", "scripts/gallery.py"}
    if name.startswith("cases/"):
        return name.endswith("/README.md")
    return bool(re.fullmatch(r"styles/(?!_)[a-z0-9-]+/(STYLE\.md|style\.json|DEMO\.md)", name))


def compact_files(source):
    data = {n: b for n, b in source.items() if is_compact_file(n)}
    data["SKILL.md"] = source[ENTRY].split(b"## Find the installed library")[0] + (
        b"## Start here\n\nUse the folder containing this file as LIB. Read WORKFLOW.md and COMPACT.md "
        b"beside it. Use styles/README.md for browsing. Use scripts/check.py for preflight.\n\n"
        b"## Use the library" + source[ENTRY].split(b"## Use the library", 1)[1])
    data["WORKFLOW.md"] = source["SKILL.md"]
    data["COMPACT.md"] = NOTICE.encode()
    setup = source["README.md"].split(b"## Set up rendering\n", 1)[1].split(b"## Tests\n", 1)[0]
    data["README.md"] = NOTICE.encode() + b"\n## Set up rendering\n" + setup
    data["cases/README.md"] = re.sub(
        rb"\[[^\]]+\]\([^)]*\.mp4\)", b"Full plugin", data["cases/README.md"].replace(
            b"Eight studies include a local film.", b"Example films ship separately in the full plugin."))
    return data


def plugin_files(source, compact):
    # The full library stays at the plugin root. Keep exactly one discoverable SKILL.md.
    data = {MANIFEST: source[MANIFEST]}
    for name, content in source.items():
        if name in RELEASE_FILES or name in {".gitignore", ".gitattributes", "CLAUDE.md"}:
            continue
        if name == "SKILL.md":
            name = "WORKFLOW.md"
        elif name.endswith((".md", ".sh", ".py")) and b"SKILL.md" in content:
            content = content.replace(b"SKILL.md", b"WORKFLOW.md")
        if name == "README.md":
            content = (content.split(b"## Install in Claude", 1)[0] +
                       b"## Set up rendering\n" + content.split(b"## Set up rendering\n", 1)[1])
        data[name] = content
    # Some clients expose only the installed skill directory. Supply core tools
    # and style guides there too, without making a second copy of the media.
    data.update({SKILL + name: content for name, content in compact.items()})
    data[ENTRY] = source[ENTRY]
    return data


def validate(data, plugin):
    base = SKILL if plugin else "oneforall/"
    resolved = {n[len(base):]: b for n, b in data.items() if n.startswith(base)}
    require([n for n in data if n.split("/")[-1].casefold() == "skill.md"] == [base + "SKILL.md"],
            "Expected exactly one skill entry at the correct path")
    require(sum(map(len, resolved.values())) < 30_000_000, "Skill is too large unpacked")
    require(len(set(n.casefold() for n in data)) == len(data), "Duplicate or case-conflicting paths")
    require(resolved["SKILL.md"].startswith(b"---\nname: oneforall\ndescription: "), "Bad skill metadata")
    require(len(json.loads(resolved["looks/looks.json"])["looks"]) == 7, "Look inventory mismatch")
    catalog = json.loads(resolved["styleboard/catalog.json"])
    slugs = {s["slug"] for s in catalog}
    require(len(slugs) == len(catalog) == 99, "Expected 99 distinct styles")
    require(len({s["cat_en"] for s in catalog}) == 15, "Expected 15 categories")
    for slug in slugs:
        for part in ("style.json", "STYLE.md", "DEMO.md"):
            name = f"styles/{slug}/{part}"
            require(resolved.get(name) and (not plugin or data[name] == resolved[name]), name)
        if plugin:
            require(data.get(f"styles/{slug}/poster.jpg"), f"Missing poster for {slug}")
    if plugin:
        require(json.loads(data[MANIFEST])["name"] == "oneforall", "Invalid plugin name")
        require(sum(map(len, data.values())) < 200_000_000, "Plugin exceeds unpacked build budget")
    else:
        require(len(data) == len(resolved), "Standalone skill has stray top-level files")


def write_zip(path, data, plugin):
    validate(data, plugin)
    with ZipFile(path, "w") as z:
        for name, body in sorted(data.items()):
            safe(name)
            info = ZipInfo(name, (2026, 12, 18, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | (0o755 if name.endswith(".sh") else 0o644)) << 16
            z.writestr(info, body, compress_type=ZIP_DEFLATED, compresslevel=6)
    require(path.stat().st_size < (200_000_000 if plugin else 30_000_000), "ZIP too large")
    with ZipFile(path) as z:
        require(z.namelist() == sorted(data), "Incorrect file list")
        for info in z.infolist():
            require(z.read(info) == data[info.filename], f"ZIP verification failed for {info.filename}")
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    print(f"{path.name} | {len(data)} files | {path.stat().st_size} zipped | "
          f"{sum(map(len, data.values()))} expanded | SHA256 {digest}", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=ROOT / ".release")
    ap.add_argument("--base-zip", type=Path, help="Use an existing matching GitHub source ZIP as the file list when .git is absent")
    args = ap.parse_args()
    source = read_source(args.base_zip)
    market = json.loads(source[MARKET])
    require(market["plugins"][0]["source"] == "./" and market["plugins"][0]["name"] ==
            json.loads(source[MANIFEST])["name"], "Plugin and marketplace disagree")
    compact = compact_files(source)
    output = args.out.resolve()
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output) as scratch:
        skill = Path(scratch) / "oneforall-skill.zip"
        plugin = Path(scratch) / "oneforall-plugin.zip"
        write_zip(skill, {"oneforall/" + n: b for n, b in compact.items()}, False)
        write_zip(plugin, plugin_files(source, compact), True)
        for archive in (skill, plugin):
            archive.replace(output / archive.name)
    print(f"Verified both uploads in {output}")


if __name__ == "__main__":
    main()
