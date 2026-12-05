"""Smoke check for the static site. Run: python3 tools/check.py
ponytail: assert-based, no test framework. Fails loudly on the things that
actually break a brochure site — dead asset paths, dead internal links,
heading structure, and a card slot with no placement rule.
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ["index.html", "who-we-are.html", "what-we-do.html", "artist.html", "contact.html"]
bad = []


def check(cond, msg):
    if not cond:
        bad.append(msg)


for name in PAGES:
    p = ROOT / name
    check(p.exists(), f"{name}: missing")
    if not p.exists():
        continue
    html = p.read_text()

    # every local href/src must resolve on disk
    for ref in re.findall(r'(?:href|src)="([^"#:]+?)"', html):
        check((ROOT / ref).exists(), f"{name}: dead path -> {ref}")

    check(html.count("<h1") == 1, f"{name}: expected exactly one <h1>, found {html.count('<h1')}")
    check(html.count('aria-current="page"') == 1, f"{name}: nav current-page marker wrong")
    check('class="skip"' in html, f"{name}: no skip link")
    check('className+=" js"' in html, f"{name}: missing js guard (wipe would blank the page)")
    check("</html>" in html, f"{name}: truncated")

    # images need intrinsic dimensions or the grid reflows on load
    for img in re.findall(r"<img\b[^>]*>", html):
        check("width=" in img and "height=" in img, f"{name}: <img> without width/height")
        check("alt=" in img, f"{name}: <img> without alt")

css = (ROOT / "assets/css/site.css").read_text()

# the hero photograph is referenced from CSS, not from any <img>, so the page
# loop above cannot see it: a rename would silently empty the headline
for ref in re.findall(r'url\("\.\./([^"]+)"\)', css):
    check((ROOT / "assets" / ref).exists(), f"css: dead url() -> {ref}")

# the card wall is three independent columns; the CSS drops columns 2 and 3 by
# a fixed amount, so a fourth column div would land unstaggered and a missing
# one would leave a hole where a third of the wall should be
cols = (ROOT / "index.html").read_text().count("cards__col")
check(cols == 3, f"index.html: card wall needs 3 columns, found {cols}")
check(".cards__col" in css, "css: .cards__col has no rule")

if bad:
    print("\n".join("FAIL " + b for b in bad))
    sys.exit(1)
print(f"ok — {len(PAGES)} pages, all asset paths resolve, 3 card columns")
