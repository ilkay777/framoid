#!/usr/bin/env python3
"""Build the public site framoid.com and publish Reflections (Pantheon).

Usage:
  python3 tools/publish.py build [OUT]                   # check everything and build the whole site into OUT (default _site)
  python3 tools/publish.py add PATH/TO/reflection.json   # add or replace one Reflection
  python3 tools/publish.py remove SLUG                   # take one Reflection off the site
  python3 tools/publish.py inbox                         # move every inbox/*.json into r/ (used by GitHub Actions)

The site has three parts, built together and deployed as one:
  /            front/   the front page, as finished static files (404.html is the "not found" page)
  /about/      about/   the About app, as finished static files (optional)
  /pantheon/   Pantheon, built here from template/, explore/, app/, balance.json and r/<slug>/reflection.json

Each Reflection lives in r/<slug>/reflection.json; the slug is its "number", lower-cased ("7", "sample").
Pages and the list (pantheon/reflections.json) are built, never committed.
"""
import html, json, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "template" / "index.html"
R = ROOT / "r"
SITE, BASE = "https://framoid.com", "/pantheon"  # BASE: the same as window.FRAMOID_BASE in tools/balance.js
GODS = ["rodim", "aromi", "mir", "ora", "idrom", "doria"]


def slug_of(data):
    s = re.sub(r"[^a-z0-9-]+", "-", str(data.get("number", "")).strip().lower()).strip("-")
    if not s:
        sys.exit("reflection.json has no 'number'")
    return s


def title_of(data):
    n = str(data.get("number", "")).strip()
    t = (data.get("subject") or {}).get("title", "").strip()
    head = "Pantheon Reflection" if n.lower() == "sample" else f"Pantheon Reflection {n}"
    return f"{head}: {t}" if t else head


def check(data, name):
    """Refuse anything that is not a Reflection, so a bad paste cannot break the site."""
    problems = []
    if not isinstance(data, dict):
        sys.exit(f"{name}: not a JSON object")
    if not str(data.get("number", "")).strip():
        problems.append("no number")
    if not (data.get("subject") or {}).get("title"):
        problems.append("no subject.title")
    pairs = data.get("pairs") or {}
    for g in GODS:
        if not any(isinstance(p, dict) and isinstance(p.get(g), dict) and p[g].get("answer") for p in pairs.values()):
            problems.append(f"no Reading for {g}")
    if not (data.get("field") or {}).get("paragraphs"):
        problems.append("no field.paragraphs")
    if problems:
        sys.exit(f"{name}: not a Reflection ({', '.join(problems)})")


def head(title, description, path):
    """The page's title, its description and the tags that link previews read."""
    e = lambda t: html.escape(" ".join(str(t).split()), quote=True)
    url = f"{SITE}{BASE}{path}"
    return "\n".join([f"<title>{e(title)}</title>", f'<meta name="description" content="{e(description)}">', preview(title, description, url)])


def preview(title, description, url):
    e = lambda t: html.escape(" ".join(str(t).split()), quote=True)
    tags = [("og:site_name", "Pantheon"), ("og:type", "website"), ("og:title", title), ("og:description", description), ("og:url", url),
            ("og:image", f"{SITE}{BASE}/preview.png"), ("og:image:width", "1200"), ("og:image:height", "630")]
    return "\n".join([f'<meta property="{k}" content="{e(v)}">' for k, v in tags]
                     + ['<meta name="twitter:card" content="summary_large_image">', f'<link rel="canonical" href="{e(url)}">'])


def page(title, description, path):
    tpl, mark = TEMPLATE.read_text(encoding="utf-8"), "<title>Pantheon Reflection</title>"
    if tpl.count(mark) != 1:
        sys.exit(f"template/index.html must have one {mark} to replace")
    return tpl.replace(mark, head(title, description, path))


def stances(data):
    out = {}
    for pair in (data.get("pairs") or {}).values():
        for g in GODS:
            if isinstance(pair, dict) and isinstance(pair.get(g), dict) and pair[g].get("stance"):
                out[g] = pair[g]["stance"]
    return out


def reflections():
    """Every Reflection, checked. Files can be edited in place on GitHub or committed by the Studio."""
    out = {}
    for folder in sorted(p for p in R.iterdir() if (p / "reflection.json").exists()):
        name = f"r/{folder.name}/reflection.json"
        try:
            data = json.loads((folder / "reflection.json").read_text(encoding="utf-8"))
        except ValueError as e:
            sys.exit(f"{name}: not valid JSON ({e})")
        check(data, name)
        if slug_of(data) != folder.name:
            sys.exit(f"{name}: its number gives the slug '{slug_of(data)}', not '{folder.name}'")
        out[folder.name] = data
    if not out:
        sys.exit("no Reflections in r/")
    return out


def manifest(all_):
    items = []
    for slug, d in all_.items():
        s = d.get("subject") or {}
        items.append({"slug": slug, "number": str(d.get("number", "")), "date": d.get("date", ""),
                      "title": s.get("title", ""), "statement": s.get("statement", ""), "stances": stances(d)})
    items.sort(key=lambda i: (i["date"], int(i["number"]) if i["number"].isdigit() else -1), reverse=True)
    return items


def static_part(name, out, reserved=()):
    """Copy a finished static part (front/ or about/). It must have a page and load no scripts from other sites, because
    all parts share one address and so the browser storage that holds Pantheon readers' sign-in."""
    src = ROOT / name
    if not (src / "index.html").exists():
        sys.exit(f"{name}/index.html is missing")
    for r in reserved:
        if (src / r).exists():
            sys.exit(f"{name}/{r} would replace another part of the site")
    for f in src.rglob("*"):
        if f.suffix.lower() in (".html", ".js", ".mjs", ".svg"):
            t = f.read_text(encoding="utf-8")
            if re.search(r"""<script[^>]*\ssrc\s*=\s*["']?\s*(https?:)?//|\b(import|from|importScripts)\b\s*\(?\s*["'`](https?:)?//""", t, re.I):
                sys.exit(f"{f.relative_to(ROOT)}: loads a script from another site")
    shutil.copytree(src, out, dirs_exist_ok=True)


def build(out):
    all_ = reflections()
    try:
        weights = json.loads((ROOT / "balance.json").read_text(encoding="utf-8"))["weights"]
        assert isinstance(weights, dict)
    except Exception as e:
        sys.exit(f"balance.json: not a balance ({e!r})")
    if out.exists() and any(out.iterdir()) and not (out / "pantheon" / "reflections.json").exists():
        sys.exit(f"{out} is not an earlier build; not replacing it")
    # Build beside it and swap at the end, so a failed check leaves nothing half-built.
    final, out = out, out.with_name(out.name + ".tmp")
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    static_part("front", out, reserved=("about", "pantheon"))
    if (ROOT / "about").exists():
        static_part("about", out / "about")

    shutil.copyfile(ROOT / "CNAME", out / "CNAME")

    app = out / BASE.strip("/")
    shutil.copytree(ROOT / "app", app)  # icons, preview image, web app manifest
    shutil.copyfile(ROOT / "balance.json", app / "balance.json")
    items = manifest(all_)
    (app / "reflections.json").write_text(json.dumps({"reflections": items}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    about = "One Subject at a time, considered by six paired gods and held together by Framoid."
    (app / "index.html").write_text(page("Pantheon", about, "/"), encoding="utf-8")
    explore = (ROOT / "explore" / "index.html").read_text(encoding="utf-8")
    if explore.count("<!-- preview -->") != 1:
        sys.exit("explore/index.html must have one <!-- preview --> to replace")
    (app / "explore").mkdir()
    (app / "explore" / "index.html").write_text(explore.replace("<!-- preview -->", preview("Explore · Pantheon", about, f"{SITE}{BASE}/explore/")), encoding="utf-8")
    for slug, data in all_.items():
        folder = app / "r" / slug
        folder.mkdir(parents=True)
        shutil.copyfile(R / slug / "reflection.json", folder / "reflection.json")
        (folder / "index.html").write_text(page(title_of(data), data["subject"].get("statement") or about, f"/r/{slug}/"), encoding="utf-8")
    shutil.rmtree(final, ignore_errors=True)
    out.rename(final)
    print(f"built {final}: front page, {'About, ' if (ROOT / 'about').exists() else ''}Pantheon with {len(items)} Reflection(s)")


def add(src):
    data = json.loads(src.read_text(encoding="utf-8"))
    check(data, src.name)
    folder = R / slug_of(data)
    folder.mkdir(exist_ok=True)
    if src.resolve() != (folder / "reflection.json").resolve():
        shutil.copyfile(src, folder / "reflection.json")
    print(f"added r/{folder.name}/ from {src.name}")


def main():
    cmd, args = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if cmd == "build" and len(args) <= 1:
        build(Path(args[0]) if args else ROOT / "_site")
    elif cmd == "add" and len(args) == 1:
        add(Path(args[0]))
    elif cmd == "remove" and len(args) == 1:
        folder = R / args[0]
        if not re.fullmatch(r"[a-z0-9-]+", args[0]) or not folder.exists():
            sys.exit(f"r/{args[0]} not found")
        shutil.rmtree(folder)
        print(f"removed r/{args[0]}/")
    elif cmd == "inbox" and not args:
        for src in sorted((ROOT / "inbox").glob("*.json")):
            add(src)
            src.unlink()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
