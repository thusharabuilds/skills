#!/usr/bin/env python3
"""Generate a child theme's theme.json, templates, parts and patterns from its parent.

  build-child.py <config.py> [--check]

A child's palette, font sizes, families and spacing replace the parent's, so every parent style and
template that names a parent slug would lose its look. This swaps those slugs for yours and puts
your design's styles on top. Everything site-specific is in the config file; start from
child-config.example.py. Re-run it after every parent update.

Never touches style.css, functions.php, AGENTS.md, DESIGN.md, or any file in HAND_BUILT.
--check writes nothing: it lists the files that would change.
"""
import copy
import json
import re
import runpy
import sys
from pathlib import Path

args = [a for a in sys.argv[1:] if a != "--check"]
CHECK = "--check" in sys.argv
if len(args) != 1:
    sys.exit(__doc__)
CONFIG = Path(args[0]).resolve()
cfg = runpy.run_path(str(CONFIG))

PARENT = (CONFIG.parent / cfg["PARENT_DIR"]).resolve()
CHILD = (CONFIG.parent / cfg["CHILD_DIR"]).resolve()
OLD, NEW = cfg["PARENT_SLUG"], cfg["CHILD_SLUG"]
HAND_BUILT = set(cfg.get("HAND_BUILT", ()))
STRIP = [re.compile(p) for p in cfg.get("STRIP", ())]
if not (PARENT / "theme.json").exists():
    sys.exit(f"No parent theme at {PARENT}: copy it there first.")

COLORS = cfg["COLORS"]
GROUNDS = {**COLORS, **cfg.get("COLORS_AS_BACKGROUND", {})}
TEXTS = {**COLORS, **cfg.get("COLORS_AS_TEXT", {})}
KINDS = {"color": COLORS, "font-size": cfg["FONT_SIZES"], "font-family": cfg["FONT_FAMILIES"],
         "spacing": cfg["SPACING"], "shadow": cfg.get("SHADOWS", {})}
END = r"(?![\w-])"  # so accent-1 doesn't match inside accent-10


def one_of(slugs):
    return "(" + "|".join(sorted(map(re.escape, slugs), key=len, reverse=True)) + ")"


def swap(pattern, table, s):
    return re.sub(pattern, lambda m: m[1] + table[m[2]] + (m[3] if m.lastindex > 2 else ""), s)


def remap(s, background=False):
    """Swap every parent preset slug in a string for ours."""
    c = one_of(COLORS)
    s = swap(r'("(?:backgroundColor|overlayColor)":")' + c + '(")', GROUNDS, s)
    s = swap("(has-)" + c + "(-background-color)", GROUNDS, s)
    s = swap('("textColor":")' + c + '(")', TEXTS, s)
    s = swap('("borderColor":")' + c + '(")', COLORS, s)
    s = swap("(has-)" + c + "(-border-color)", COLORS, s)
    s = swap("(has-)" + c + r"(-color\b)", TEXTS, s)
    for kind, table in KINDS.items():
        if not table:
            continue
        slugs = one_of(table)
        use = GROUNDS if kind == "color" and background else table
        s = swap(r"(var:preset\|%s\||--wp--preset--%s--)" % (kind, kind) + slugs + END, use, s)
    s = swap('("fontSize":")' + one_of(cfg["FONT_SIZES"]) + '(")', cfg["FONT_SIZES"], s)
    s = swap("(has-)" + one_of(cfg["FONT_SIZES"]) + "(-font-size)", cfg["FONT_SIZES"], s)
    s = swap('("fontFamily":")' + one_of(cfg["FONT_FAMILIES"]) + '(")', cfg["FONT_FAMILIES"], s)
    s = swap("(has-)" + one_of(cfg["FONT_FAMILIES"]) + "(-font-family)", cfg["FONT_FAMILIES"], s)
    return s


def changed(node, key=""):
    """The parts of the parent's styles that name a parent slug, with our slugs."""
    if isinstance(node, dict):
        out = {k: c for k, v in node.items() if (c := changed(v, k)) is not None}
        return out or None
    if isinstance(node, str):
        new = remap(node, background=key in ("background", "backgroundColor"))
        return new if new != node else None
    return None


def merge(a, b):
    out = copy.deepcopy(a)
    for k, v in b.items():
        out[k] = merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else copy.deepcopy(v)
    return out


def rename(s):
    """Parent namespace, text domain and package to the child's."""
    s = s.replace(f'"slug":"{OLD}/', f'"slug":"{NEW}/').replace(f"'{OLD}'", f"'{NEW}'")
    s = re.sub(r"^(\s*\*?\s*Slug:\s*)%s/" % re.escape(OLD), r"\g<1>%s/" % NEW, s, flags=re.M)
    return re.sub(r"(@package\s+)%s\b" % re.escape(OLD), lambda m: m[1] + NEW.title(), s, flags=re.I)


def converted(path):
    s = path.read_text(encoding="utf-8")
    for p in STRIP:
        s = p.sub("", s)
    return rename(remap(s))


def patterns_in(path, namespace=OLD):
    return re.findall(r'"slug":"%s/([a-z0-9-]+)"' % re.escape(namespace), path.read_text(encoding="utf-8"))


files = {}
parent = json.loads((PARENT / "theme.json").read_text(encoding="utf-8"))
files["theme.json"] = json.dumps({
    "$schema": "https://schemas.wp.org/trunk/theme.json",
    "version": 3,
    "settings": cfg["SETTINGS"],
    "styles": merge(changed(parent["styles"]) or {}, cfg["STYLES"]),
}, indent="\t", ensure_ascii=False) + "\n"

# Templates and parts, then every pattern they lead to, including the ones your hand-built files
# still use.
queue = [slug for rel in HAND_BUILT if (CHILD / rel).exists() for slug in patterns_in(CHILD / rel, NEW)]
for folder in ("templates", "parts"):
    for src in sorted((PARENT / folder).glob("*.html")):
        rel = f"{folder}/{src.name}"
        if rel not in HAND_BUILT:
            files[rel] = converted(src)
            queue += patterns_in(src)
while queue:
    slug = queue.pop()
    rel = f"patterns/{slug}.php"
    src = PARENT / rel
    if rel in files or rel in HAND_BUILT or not src.exists():
        continue
    files[rel] = converted(src)
    queue += patterns_in(src)

# Copies of parent patterns that nothing leads to any more. Reported, never deleted.
unused = [p.name for p in sorted((CHILD / "patterns").glob("*.php"))
          if f"patterns/{p.name}" not in files and f"patterns/{p.name}" not in HAND_BUILT
          and (PARENT / "patterns" / p.name).exists()]

different = [rel for rel, text in files.items()
             if not (CHILD / rel).exists() or (CHILD / rel).read_text(encoding="utf-8") != text]
if CHECK:
    print("\n".join("would write " + r for r in different) or "nothing would change")
else:
    for rel, text in files.items():
        (CHILD / rel).parent.mkdir(parents=True, exist_ok=True)
        (CHILD / rel).write_text(text, encoding="utf-8")
    print(f"{len(files)} files written, {len(different)} changed")
if unused:
    print("Patterns nothing uses now (delete them if you don't need them):", *unused, sep="\n  ")

# Anything still naming a parent slug that ours doesn't also define.
own = {"color": {c["slug"] for c in cfg["SETTINGS"]["color"]["palette"]},
       "font-size": {f["slug"] for f in cfg["SETTINGS"]["typography"]["fontSizes"]},
       "font-family": {f["slug"] for f in cfg["SETTINGS"]["typography"]["fontFamilies"]}}
left = [f"{rel}: {m[0]}" for rel, text in files.items() for kind in own
        for m in re.finditer(r"(?:var:preset\|%s\||--wp--preset--%s--)([a-z0-9-]+)" % (kind, kind), text)
        if m[1] not in own[kind]]
print("Slugs you don't define:", *(sorted(set(left)) or ["none"]), sep="\n  ")
