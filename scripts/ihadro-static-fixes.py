#!/usr/bin/env python3
"""Make the static IHADRO copy work without the WordPress server behind it.

Script and form review of the live ihadrousa.org (2026-12-20):
- Contact form (Contact Form 7) posts to WordPress, which a static host cannot
  receive. Replaced with the email and phone the site already shows.
- The campaign "Donate" button starts a Charitable donation (Stripe add-on,
  licence expired 2018, no donations on record). Replaced with how to give
  (email / phone), and the empty Donate page gets the same block.
- The header "Donate Now!" button had no link on the live site. It now goes to
  the Donate page.
- Visual Composer was inactive on the live site, so its raw [vc_*] shortcodes
  showed as text. They are stripped.
- Scripts that only talk to WordPress or do nothing here are removed:
  Charitable, Contact Form 7 (+ swv bundle), wp-hooks/i18n bundle, Events
  Calendar user-agent bundle and settings, Visual Composer runtime, Google Maps
  API with an empty key plus the theme's map-script (no map on any page),
  comment-reply, emoji loader, and the inline settings for these.
- Kept: jQuery, the theme's slider, lightbox and animation scripts, the FFC
  footer and cookie scripts, JSON-LD and speculation rules.

Idempotent: running it twice changes nothing the second time.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "public")
SITE = "https://ihadrousa.org/"
EMAIL = "info@ihadrousa.org"
PHONE = "520-220-0092"

SCRIPT = re.compile(r"<script\b([^>]*)>(.*?)</script[^>]*>\s*", re.S | re.I)
DROP_SRC = (
    "plugins/charitable/",
    "plugins/contact-form-7",
    "hummingbird-assets/2e13b119f5adfd3da3848f7ffd881259",  # swv (CF7)
    "hummingbird-assets/e6213245b34af504f3c0ded8c6bb4fcb",  # wp-hooks, wp-i18n
    "hummingbird-assets/f1c5833e382e3a19352075e9f04e3b37",  # tec-user-agent
    "hummingbird-assets/wphb-0a77bda1b88f5c3c056b115936fa9713",  # Visual Composer
    "plugins/visualcomposer/",
    "maps.google.com/maps/api/js",
    "themes/charityclub/js/map-script",
    "js/comment-reply",
    "wp-emoji",
)
DROP_INLINE = (
    "CHARITABLE_SESSION",
    "tribe_l10n_datatables",
    "wp.i18n.setLocaleData",
    "var wpcf7",
    "jQuery.uiBackCompat",
    "var ajaxurl",
    "_wpemojiSettings",
    "core/emoji/",
    "wpcf7",
    "vcv",
    "tribe-",
)

GIVE_BLOCK = (
    '<div class="ffc-give" style="margin:20px 0;padding:20px;border:1px solid #ddd;border-radius:4px">'
    "<h3>How to give</h3>"
    "<p>To make a gift to IHADRO, email "
    f'<a href="mailto:{EMAIL}">{EMAIL}</a> or call '
    f'<a href="tel:+1{PHONE.replace("-", "")}">{PHONE}</a> and we will help you give.</p>'
    "</div>"
)
CONTACT_BLOCK = (
    '<div class="ffc-contact" style="margin:20px 0">'
    "<p>Email us at "
    f'<a href="mailto:{EMAIL}">{EMAIL}</a> or call '
    f'<a href="tel:+1{PHONE.replace("-", "")}">{PHONE}</a>.</p>'
    "</div>"
)


# The home page and gallery were built from theme plugins (Slider Revolution,
# theme_support_charityclub) that were inactive on the live site, so the live
# pages showed raw shortcodes. Rebuilt here from the same records in the
# WordPress database (slider slides, gallery posts), read 2026-12-20.
SLIDES = [
    ("2018/09/Hurricane-Harvey-Satellie-Graphic.jpg", "Hurricane Harvey 2017",
     "Mr. Phoung, Mario and family, World Changers Houston, and the IHADRO response.",
     ["o4htFUnCPIg", "BWTudhheX7E", "0VraGuVwah4"]),
    ("2018/09/Houston-Flooding.jpg", "What happens after the floods",
     "Learn about our work in Baton Rouge, 2016.",
     ["Eg7JQPFZJhw", "_WoRslb26oA", "YjJvCe6buX4"]),
    ("2017/03/Depositphotos_6345794_original.jpg", "Come to me all who are thirsty",
     "East Porterville, 2015.",
     ["VgOwhoQHjZc", "0ig4j-dpAxM", "366Hro0RzDY", "f5WSx_XsTRk"]),
]
GALLERY = [
    ("2018/09/Harvey-Work-Site2.jpg", "Hurricane Harvey Worksite 2"),
    ("2018/09/Harvey-Work-Site3.jpg", "Hurricane Harvey Worksite 3"),
    ("2018/09/Harvey-Work-Site4.jpg", "Hurricane Harvey Worksite 4"),
    ("2018/09/Hurricane-Harvey-Personal-Belongings.jpg", "Hurricane Harvey Personal Belongings"),
    ("2018/09/Harvey-Work-Site1.jpg", "Hurricane Harvey Worksite"),
    ("2018/09/Harvey-Food.jpg", "Hurricane Harvey Food Pantry"),
    ("2018/09/Hurricane-Harvey-Equipment.jpg", "Hurricane Harvey Equipment"),
    ("2018/09/Harvey-World-Changers-Crew.jpg", "Hurricane Harvey World Changers Crew"),
    ("2018/09/Harvey-Phoung-Help.jpg", "Hurricane Harvey"),
    ("2017/05/IMG_8670.jpg", "IHADRO Equipment"),
    ("2017/05/Emptying-the-Pallets.jpg", "Going Door to Door"),
    ("2017/05/Loading-3840-bottles-of-Water-Brian-Bussey-and-Timothy-Lee.jpg", "3840 More Water Bottles"),
    ("2017/05/Loading-9600-Bottles-of-water.jpg", "9600 Bottles in the Truck"),
    ("2017/05/Breaking-Down-the-Pallets.jpg", "Breaking Down the Pallets of Water"),
    ("2017/05/It-began-at-This-House.jpg", "First Delivery"),
    ("2017/05/Baton-Rouge-Work-Site-2.jpg", "Work Site #2"),
    ("2017/05/Baton-Rouge-Demo.jpg", "Cleaning Out the Home"),
    ("2017/03/23.jpg", "Setting up work site"),
    ("2017/05/One-of-my-favorite-Pictures.jpg", "Porterville, CA: Water Distribution"),
    ("2017/03/36.jpg", "Work Site: Mold"),
    ("2017/03/5.jpg", "Kitchen Demo"),
    ("2017/03/33.jpg", "Debris Removal"),
]
CSS = (
    "<style id=\"ffc-ihadro\">"
    ".ffc-hero{background-size:cover;background-position:center;color:#fff;padding:60px 20px;margin:0 0 30px;border-radius:4px;position:relative}"
    ".ffc-hero:before{content:'';position:absolute;inset:0;background:rgba(0,0,0,.55);border-radius:4px}"
    ".ffc-hero>*{position:relative}.ffc-hero h2{color:#fff;font-size:34px;margin:0 0 10px;text-transform:uppercase}"
    ".ffc-videos{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin-top:20px}"
    ".ffc-videos iframe{width:100%;aspect-ratio:16/9;border:0}"
    ".ffc-card{border:1px solid #ddd;padding:20px;border-radius:4px;margin:0 0 30px}"
    ".ffc-gallery{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px}"
    ".ffc-gallery figure{margin:0}.ffc-gallery img{width:100%!important;height:200px!important;object-fit:cover;display:block}"
    ".ffc-gallery figcaption{font-size:14px;padding:6px 0}"
    "</style>"
)


DESCRIPTIONS = {
    "index.html": "IHADRO, the International Humanitarian Aid &amp; Disaster Relief Organization, brings "
    "emergency relief, clean water and recovery help to communities hit by disaster.",
    "contact/index.html": "Contact IHADRO by email at info@ihadrousa.org or by phone at 520-220-0092.",
    "donate/index.html": "Give to IHADRO to fund disaster relief, clean water and recovery work.",
    "gallery/index.html": "Photos of IHADRO disaster relief work after Hurricane Harvey, the Baton Rouge "
    "floods and the East Porterville water crisis.",
}


def home_html(up: str) -> str:
    # site-content lets ffc-wrap-policy-pages.mjs find the content region, so the
    # policy pages are wrapped in IHADRO's own header and footer.
    parts = [
        CSS,
        '<div class="site-content"><h1 class="sr-only" style="position:absolute;width:1px;height:1px;'
        'overflow:hidden;clip:rect(0,0,0,0)">International Humanitarian Aid &amp; Disaster Relief '
        "Organization (IHADRO)</h1>",
    ]
    for img, title, text, vids in SLIDES:
        frames = "".join(
            f'<iframe loading="lazy" src="https://www.youtube-nocookie.com/embed/{v}" '
            f'title="{title} video {i + 1}" allow="encrypted-media; picture-in-picture" allowfullscreen></iframe>'
            for i, v in enumerate(vids)
        )
        parts.append(
            f'<section class="ffc-hero" style="background-image:url(\'{up}{img}\')">'
            f"<h2>{title}</h2><p>{text}</p><div class=\"ffc-videos\">{frames}</div></section>"
        )
    parts.append(
        '<div class="ffc-card"><h3>Helping Those in Need</h3>'
        "<p>Your gift allows IHADRO to feed hungry children, bring emergency relief to those "
        "devastated by disaster, and provide medical care and clean water to communities facing "
        "disease and drought.</p>"
        '<p><a class="theme-btn" href="campaigns/helping-those-in-need/">Read about Helping Those in Need</a> '
        '<a class="theme-btn" href="donate/">Donate</a></p></div>'
    )
    parts.append(
        '<div class="ffc-card"><h3>Subscribe</h3><p>Stay up-to-date with all of the latest news, '
        'information, and ways to partner with us.</p><p><a class="theme-btn" href="subscribe/">Subscribe</a> '
        '<a class="theme-btn" href="https://www.facebook.com/IHADRO" rel="noopener">Follow us on Facebook</a></p></div>'
    )
    parts.append("</div>")
    return "".join(parts)


def gallery_html(up: str) -> str:
    items = "".join(
        f'<figure><a class="lightbox-image" href="{up}{img}"><img loading="lazy" src="{up}{img}" alt="{t}"></a>'
        f"<figcaption>{t}</figcaption></figure>"
        for img, t in GALLERY
    )
    return CSS + f'<div class="ffc-gallery">{items}</div>'


def keep_script(m: re.Match) -> str:
    attrs, body = m.group(1), m.group(2)
    src = re.search(r'src="([^"]*)"', attrs)
    if src:
        return "" if any(k in src.group(1) for k in DROP_SRC) else m.group(0)
    return "" if any(k in body for k in DROP_INLINE) else m.group(0)


def fix(path: pathlib.Path) -> bool:
    s = path.read_text(encoding="utf-8", errors="surrogateescape")
    o = s
    s = SCRIPT.sub(keep_script, s)
    # Accessibility fixes in the theme header and footer (Lighthouse)
    s = s.replace("<a><span>info@ihadrousa.org</span></a>", f'<a href="mailto:{EMAIL}"><span>{EMAIL}</span></a>')
    s = s.replace('<button type="button" class="navbar-toggle" data-toggle="collapse"',
                  '<button type="button" aria-label="Menu" class="navbar-toggle" data-toggle="collapse"')
    s = re.sub(r'(<img src="[^"]*logo-w-title14\.png") alt=""', r'\1 alt="IHADRO home"', s)
    s = s.replace(", maximum-scale=1.0, user-scalable=0", "")
    # Theme placeholder link with no target ("Secret Link") in the footer copyright
    s = re.sub(r"\s*<a rel=\"nofollow\">Secret Link</a>", "", s)
    # Events Calendar iCal feed link: a WordPress endpoint, 404 on a static host
    s = re.sub(r'<link rel="alternate" type="text/calendar"[^>]*>\s*', "", s)
    # Contact Form 7 -> plain contact details
    s = re.sub(r'<div class="wpcf7[^"]*"[^>]*>.*?</form>\s*</div>', CONTACT_BLOCK, s, flags=re.S)
    # Charitable donate button -> how to give
    s = re.sub(r'<form class="campaign-donation".*?</form>', GIVE_BLOCK, s, flags=re.S)
    rel = path.relative_to(ROOT).as_posix()
    if rel == "index.html":
        s = re.sub(r"<p>\[rev_slider.*?\[custom-facebook-feed\]</p>", lambda _: home_html("wp-content/uploads/"), s, flags=re.S)
    if rel == "gallery/index.html":
        s = s.replace("<p>[bunch_gallery_masonery]</p>", gallery_html("../wp-content/uploads/"))
    # Raw Visual Composer shortcodes (entity-encoded quotes on the live site)
    s = re.sub(r"\[/?vc_[a-z_]+(?:\s[^\]]*)?\]", "", s)
    s = s.replace("<p></p>", "")
    # Header "Donate Now!" had no href: point it at the Donate page
    depth = len(path.relative_to(ROOT).parts) - 1
    donate = ("../" * depth) + "donate/"
    s = s.replace('<a class="theme-btn donate-btn">', f'<a class="theme-btn donate-btn" href="{donate}">')
    # Empty Donate page: add the giving block once
    if path.relative_to(ROOT).as_posix() == "donate/index.html" and "ffc-give" not in s:
        s = s.replace("<!-- blog post item -->", "<!-- blog post item -->\n" + GIVE_BLOCK, 1)
    # Head tags the post-deploy smoke check expects (security, sharing, manifest).
    # The CSP is deliberately loose so no embed or script on the copy breaks.
    if "ffc-head-meta" not in s and "<head" in s.lower() and "IHADRO" in s:
        i = s.lower().find("<head")
        j = s.find(">", i) + 1
        prefix = "../" * depth
        tags = (
            "\n<!-- ffc-head-meta -->"
            '<meta http-equiv="Content-Security-Policy" content="upgrade-insecure-requests; object-src \'none\'">'
            '<meta name="referrer" content="strict-origin-when-cross-origin">'
            f'<link rel="manifest" href="{prefix}manifest.webmanifest">'
        )
        if 'property="og:title"' not in s:
            title = re.search(r"<title>([^<]*)</title>", s)
            page = path.relative_to(ROOT).as_posix().removesuffix("index.html")
            t = title.group(1).strip() if title else "IHADRO"
            tags += (
                f'<meta property="og:title" content="{t}">'
                '<meta property="og:type" content="website">'
                f'<link rel="canonical" href="{SITE}{page}">'
                f'<meta property="og:url" content="{SITE}{page}">'
                f'<meta property="og:image" content="{SITE}og-card.png">'
                '<meta name="twitter:card" content="summary_large_image">'
            )
        s = s[:j] + tags + s[j:]
    # Pages the live site left without a meta description (Lighthouse SEO)
    if '<meta name="description"' not in s and rel in DESCRIPTIONS:
        s = s.replace("</title>", "</title>\n<meta name=\"description\" content=\"" + DESCRIPTIONS[rel] + "\" />", 1)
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
