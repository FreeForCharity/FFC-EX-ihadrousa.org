#!/usr/bin/env python3
"""Visual fixes for the static IHADRO copy, from the live side-by-side review
(2026-12-21). Runs after scripts/ihadro-static-fixes.py.

- The theme hides its loading screen only on window "load", which on the home
  page waits for ten YouTube players, so visitors saw a blank page with a clock
  for several seconds. The loading screen now hides as soon as the page's own
  HTML is ready.
- Buttons added on the copy (home cards, Donate, Contact, Subscribe) use the
  live site's orange button style (the campaign "Donate" button, bold 13px
  uppercase), one shade darker (#c94410) so white text passes contrast, and their headings use the theme's font.
- Home: the video sections and cards sit in the same 1170px column as the
  header instead of running edge to edge.
- Campaign page: the Charitable donate form is shown as it was on the live
  site, an orange DONATE button in a bordered box, now linking to the Donate
  page. Share links use the real page address (they were relative, so they
  shared nothing) and the dead Google+ link and the WordPress-only "like"
  counter are removed.
- Subscribe page: the live page had no working way to subscribe; it now says
  how (email or Facebook).

Idempotent: running it twice changes nothing the second time.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "public")
EMAIL = "info@ihadrousa.org"
PHONE = "520-220-0092"
TEL = "tel:+15202200092"
FB = "https://www.facebook.com/IHADRO"
SITE = "https://ihadrousa.org"
FONT = '"Helvetica Neue",Helvetica,Arial,sans-serif'

GLOBAL_CSS = (
    '<style id="ffc-ihadro-global">'
    f".ffc-btn{{display:inline-block;background:#c94410;color:#fff!important;font:700 13px/24px {FONT};"
    "padding:8px 25px;border-radius:3px;text-transform:uppercase;margin:8px 10px 0 0;"
    "text-decoration:none!important;border:0}"
    ".ffc-btn:hover,.ffc-btn:focus{background:#a8380c;color:#fff!important}"
    f".ffc-give,.ffc-card,.ffc-contact{{font-family:{FONT}}}"
    f".ffc-give h3,.ffc-card h3,.ffc-contact h3{{font-family:{FONT};font-weight:700;font-size:22px;"
    "color:#333;margin:0 0 12px;text-transform:none}"
    ".ffc-give,.ffc-contact{margin:20px 0;padding:30px 23px;border:1px solid #eee;border-radius:3px}"
    ".ffc-give p,.ffc-contact p{margin:0 0 6px}"
    ".ffc-home{max-width:1170px;margin:40px auto 10px;padding:0 15px}"
    ".ffc-home .ffc-card{border:1px solid #eee;padding:30px 23px;border-radius:3px}"
    "</style>"
)
PRELOADER_JS = (
    '<script id="ffc-preloader">document.addEventListener("DOMContentLoaded",function(){'
    'var p=document.querySelector(".preloader");if(p){p.style.transition="opacity .3s";'
    'p.style.opacity="0";setTimeout(function(){p.style.display="none"},300)}});</script>'
)


def give_block() -> str:
    return (
        '<div class="ffc-give"><h3>How to give</h3>'
        "<p>To make a gift to IHADRO, email or call us and we will help you give.</p>"
        f'<p><a class="ffc-btn" href="mailto:{EMAIL}?subject=Donation">Email {EMAIL}</a>'
        f'<a class="ffc-btn" href="{TEL}">Call {PHONE}</a></p></div>'
    )


def contact_block() -> str:
    return (
        '<div class="ffc-contact"><h3>Get in touch</h3>'
        f'<p>Email us at <a href="mailto:{EMAIL}">{EMAIL}</a> or call <a href="{TEL}">{PHONE}</a>.</p>'
        f'<p><a class="ffc-btn" href="mailto:{EMAIL}">Email us</a>'
        f'<a class="ffc-btn" href="{TEL}">Call {PHONE}</a>'
        f'<a class="ffc-btn" href="{FB}" rel="noopener">Facebook</a></p></div>'
    )


def subscribe_block() -> str:
    return (
        '<div class="ffc-contact"><h3>How to subscribe</h3>'
        "<p>Email us to join our updates list or the national registry of volunteers, "
        "or follow IHADRO on Facebook for the latest news.</p>"
        f'<p><a class="ffc-btn" href="mailto:{EMAIL}?subject=Subscribe">Email to subscribe</a>'
        f'<a class="ffc-btn" href="{FB}" rel="noopener">Follow us on Facebook</a></p></div>'
    )


OLD_GIVE = re.compile(r'<div class="ffc-give" style="[^"]*">.*?</div>', re.S)
OLD_CONTACT = re.compile(r'<div class="ffc-contact" style="[^"]*">.*?</div>', re.S)


def fix(path: pathlib.Path) -> bool:
    s = path.read_text(encoding="utf-8", errors="surrogateescape")
    o = s
    if "IHADRO" not in s or "<head" not in s.lower():
        return False
    rel = path.relative_to(ROOT).as_posix()
    depth = len(path.relative_to(ROOT).parts) - 1
    prefix = "../" * depth

    if 'id="ffc-ihadro-global"' not in s:
        s = s.replace("</head>", GLOBAL_CSS + "\n</head>", 1)
    if 'id="ffc-preloader"' not in s and 'class="preloader"' in s:
        s = s.replace("</body>", PRELOADER_JS + "\n</body>", 1)

    if rel == "index.html":
        s = s.replace('<div class="site-content"><h1', '<div class="site-content ffc-home"><h1', 1)
        s = re.sub(r'(<div class="ffc-card">.*?</div>)',
                   lambda m: m.group(1).replace('class="theme-btn"', 'class="ffc-btn"'), s, flags=re.S)

    if rel == "campaigns/helping-those-in-need/index.html":
        s = re.sub(
            r'<div class="campaign-summary">.*?<div class="ffc-give".*?</div>\s*</div>',
            '<div class="campaign-summary" style="border:1px solid #eee;padding:30px 23px;margin:20px 0">'
            f'<a class="ffc-btn" href="{prefix}donate/">Donate</a></div>',
            s, count=1, flags=re.S)
        page = f"{SITE}/campaigns/helping-those-in-need/"
        s = s.replace("u=/campaigns/helping-those-in-need/", f"u={page}")
        s = s.replace("url=/campaigns/helping-those-in-need/", f"url={page}")
        s = re.sub(r'\s*<a href="https://plus\.google\.com/share[^"]*"[^>]*>.*?</a>', "", s, flags=re.S)
        s = re.sub(r'\s*<a href="javascript:void\(0\);" class="fav-count jolly_like_it"[^>]*>.*?</a>', "",
                   s, flags=re.S)

    s = OLD_GIVE.sub(lambda _: give_block(), s)
    s = OLD_CONTACT.sub(lambda _: contact_block(), s)

    if rel == "subscribe/index.html" and "How to subscribe" not in s:
        s = s.replace("<p>CEO &amp; Founder</p>", "<p>CEO &amp; Founder</p>\n" + subscribe_block(), 1)

    if s != o:
        path.write_text(s, encoding="utf-8", errors="surrogateescape")
        return True
    return False


def main() -> None:
    changed = [p for p in sorted(ROOT.rglob("*.html")) if fix(p)]
    print(f"changed {len(changed)} files")
    for p in changed:
        print(" ", p.relative_to(ROOT))


if __name__ == "__main__":
    main()
