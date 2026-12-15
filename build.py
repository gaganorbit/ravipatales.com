#!/usr/bin/env python3
"""Builds ravipatales.com into ./public. Usage: python3 build.py (no dependencies)."""
import datetime, hashlib, html, json, pathlib, re, shutil

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "public"
SITE = "https://ravipatales.com"
LINKEDIN = "https://www.linkedin.com/in/ravipatales/"
EMAIL = ""  # set a public address here to show it on the Contact page
PHOTO = "portrait.jpg"  # put your photo in assets/ with this name

VENTURES = [
    ("Gagan Orbit", "Director & Founder", "Feb 2026", "Ahmedabad, India", "Space technology",
     "A satellite manufacturing and space technology company committed to strengthening India’s private space ecosystem. Precision in Every Orbit."),
    ("Zenexa", "Director & Founding Partner", "Jul 2025", "Houston, Texas", "Healthcare technology",
     "IT-enabled solutions for revenue cycle management, medical record retrieval and healthcare operations."),
    ("Scalifyr Global Ventures", "Director & Founding Partner", "Nov 2025", "Gandhinagar, India", "Venture building",
     "A venture-building group that creates and scales businesses, including the B2B marketing firm Growifyr."),
    ("Space IT", "Director & Founder", "Sep 2018", "Waterloo, Canada", "Software",
     "Intelligent web applications for logistics and food businesses, grown from a small web development venture."),
]
LINES = {
    "Gagan Orbit": "Satellites, engineered in India.",
    "Zenexa": "Healthcare operations, made simpler.",
    "Scalifyr Global Ventures": "New companies, built to last.",
    "Space IT": "Software for logistics and food.",
}
LOGOS = {  # logo file in assets/logos/ (None = no logo supplied yet, the name is set in type instead)
    "Gagan Orbit": ("gagan-orbit.svg", "g"),
    "Zenexa": ("zenexa.svg", "z"),
    "Scalifyr Global Ventures": (None, ""),
    "Space IT": ("space-it.svg", "s"),
}

def logo(n, root=""):
    f, k = LOGOS[n]
    if f:
        return f'<img class="logo {k}" src="{root}assets/logos/{f}" alt="{e(n)} logo">'
    return ""

def mark(n):
    html_ = logo(n)
    return f'<div class="mark">{html_}</div>' if html_ else ""

EARLIER = [
    ("Assistant Store Manager", "Leon’s Furniture", "2020 – 2022"),
    ("Sales Associate", "Leon’s Furniture", "2019 – 2020"),
    ("Incident Management Center Representative", "Descartes Systems Group", "2018 – 2019"),
    ("Data Entry", "Economical Insurance", "2016 – 2017"),
    ("Client Manager", "Trux Solutions Inc.", "2014 – 2016"),
]
EDUCATION = [
    ("Graduate Certificate, IT Network Security", "Conestoga College", "2018"),
    ("Diploma, Business Administration and Management", "Conestoga College", "2012 – 2014"),
    ("Advanced Diploma, Computer Engineering Technology", "Conestoga College", "2011 – 2012"),
    ("Bachelor’s Degree, Computer Engineering", "Gujarat Technological University", "2009 – 2011"),
]
CERTS = [("LinkedIn Sales Navigator: Essentials", "LinkedIn", "2026"), ("Leadership", "Conestoga College", "2014")]
NAV = [("Home", "index.html"), ("About", "about.html"), ("Ventures", "ventures.html"), ("Blog", "blog.html"), ("Contact", "contact.html")]

e = html.escape

def fingerprint():
    """Changes whenever anything that makes up the site changes; open tabs use it to offer a Refresh."""
    digest = hashlib.sha256()
    for f in sorted([ROOT / "build.py", *(ROOT / "assets").iterdir(), *(ROOT / "posts").glob("*.md")]):
        if f.is_file() and not f.name.startswith((".", "_")):
            digest.update(f.name.encode() + f.read_bytes())
    return digest.hexdigest()[:10]

VERSION = fingerprint()

def page(path, title, desc, body, root=""):
    links = "".join(
        f'<a href="{root}{h}"{" aria-current=page" if h == path else ""}>{n}</a>' for n, h in NAV[1:])
    url = f"{SITE}/{'' if path == 'index.html' else path}"
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta property="og:image" content="{SITE}/assets/{PHOTO}">
<meta name="theme-color" content="#fbfbfd">
<link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
<meta name="site-version" content="{VERSION}" data-src="{root}version.json">
<link rel="stylesheet" href="{root}assets/style.css?v={VERSION}">
<script src="{root}assets/site.js?v={VERSION}" defer></script>
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"Person","name":"Ravi Patel","url":"{SITE}/","jobTitle":"Entrepreneur","sameAs":["{LINKEDIN}"]}}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div><a class="brand" href="{root}index.html">Ravi Patel</a><nav aria-label="Main">{links}</nav></div></header>
<main id="main">{body}</main>
<footer><div><span>© {datetime.date.today().year} Ravi Patel</span><a href="{LINKEDIN}" rel="me noopener">LinkedIn</a></div></footer>
</body>
</html>
"""
    target = OUT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(doc, encoding="utf-8")

def ventures(root=""):
    return '<div class="tiles">' + "".join(
        f'<article class="tile t{i}">{mark(n)}<p class="kicker">{e(f)}</p><h3>{e(n)}</h3><p class="line">{e(LINES[n])}</p>'
        f'<p class="more"><a href="{root}ventures.html#v{i}">Learn more<span class="sr"> about {e(n)}</span> ›</a></p>'
        f'<p class="place">{e(p)} · since {e(s[-4:])}</p></article>'
        for i, (n, r, s, p, f, d) in enumerate(VENTURES)) + "</div>"

def chapters():
    return "".join(
        f'<section class="chapter reveal" id="v{i}">{mark(n)}<p class="kicker">{e(f)}</p><h2>{e(n)}</h2><p class="line">{e(LINES[n])}</p>'
        f'<p class="body">{e(d)}</p><dl><div><dt>Role</dt><dd>{e(r)}</dd></div><div><dt>Based in</dt><dd>{e(p)}</dd></div><div><dt>Since</dt><dd>{e(s)}</dd></div></dl></section>'
        for i, (n, r, s, p, f, d) in enumerate(VENTURES))

def rows(items):
    return '<ul class="rows">' + "".join(
        f'<li><time>{e(c)}</time><strong>{e(a)}</strong><span>{e(b)}</span></li>' for a, b, c in items) + "</ul>"

def inline(t):
    t = e(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    return re.sub(r"\[(.+?)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', t)

def markdown(text):
    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        if block.startswith("## "):
            out.append(f"<h2>{inline(block[3:])}</h2>")
        elif block.startswith("- "):
            out.append("<ul>" + "".join(f"<li>{inline(l[2:])}</li>" for l in block.splitlines()) + "</ul>")
        else:
            out.append(f"<p>{inline(block)}</p>")
    return "\n".join(out)

def load_posts():
    """posts/YYYY-MM-DD-slug.md: first line '# Title'. Files starting with '_' are drafts."""
    posts = []
    for f in sorted((ROOT / "posts").glob("*.md"), reverse=True):
        m = re.match(r"(\d{4}-\d\d-\d\d)-(.+)", f.stem)
        if f.name.startswith("_") or not m:
            continue
        first, _, rest = f.read_text(encoding="utf-8").partition("\n")
        posts.append((datetime.date.fromisoformat(m[1]), m[2], first.lstrip("# ").strip(), rest))
    return posts

def post_list(posts, root=""):
    if not posts:
        return f'<p class="note">Nothing published here yet. My current thinking is on <a href="{LINKEDIN}">LinkedIn</a>.</p>'
    return '<ul class="rows">' + "".join(
        f'<li><time>{d:%d %b %Y}</time><strong><a href="{root}blog/{s}.html">{e(t)}</a></strong></li>'
        for d, s, t, _ in posts) + "</ul>"

def section(title, inner):
    return f'<section class="band reveal"><h2>{e(title)}</h2>{inner}</section>'

def head(title, lead):
    return f'<div class="intro"><h1>{e(title)}</h1><p>{e(lead)}</p></div>'

def closing(root=""):
    return f'<section class="closing reveal"><h2>Let’s talk.</h2><p>Partnerships, speaking and media.</p><a class="pill" href="{root}contact.html">Get in touch</a></section>'

def build():
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(ROOT / "assets", OUT / "assets")
    posts = load_posts()
    page("index.html", "Ravi Patel | Entrepreneur",
         "Ravi Patel is an entrepreneur building companies in space technology, healthcare and software.",
         '''<div class="hero"><h1>Ravi Patel.</h1><p class="role">Entrepreneur.</p>
<figure><img src="assets/hero.jpg" alt="Portrait of Ravi Patel" width="640" height="853"></figure></div>
<p class="statement reveal">I build companies where the work is hard and the details matter. <span>Satellites in India. Healthcare operations from Houston. Software from Waterloo.</span></p>'''
         + f'<div class="reveal">{ventures()}</div>'
         + (section("Writing", post_list(posts[:3])) if posts else "") + closing())

    page("about.html", "About | Ravi Patel", "Ravi Patel’s background, experience and education.",
         head("About.", "Entrepreneur and technology strategist.")
         + '''<p class="statement reveal">Great businesses are built through clarity and strong execution. <span>I have spent more than twelve years across healthcare and technology putting that into practice.</span></p>
<div class="prose reveal"><p>I build and scale technology-driven businesses, turning complex challenges into scalable, user-centric solutions across healthcare, digital platforms and emerging technologies.</p>
<p>I pair strategic vision with hands-on execution, to grow products, teams and operations sustainably.</p></div>'''
         + section("Today", rows([(n, r, f"Since {s[-4:]}") for n, r, s, *_ in VENTURES]))
         + section("Before", rows(EARLIER)) + section("Education", rows(EDUCATION))
         + section("Certifications", rows(CERTS)) + closing())

    page("ventures.html", "Ventures | Ravi Patel", "Companies Ravi Patel has founded or co-founded.",
         head("Ventures.", "Four companies. One standard of work.") + chapters() + closing())

    page("blog.html", "Blog | Ravi Patel", "Articles by Ravi Patel on technology, startups and space.",
         head("Writing.", "On technology, entrepreneurship and building companies.") + f'<section class="band">{post_list(posts)}</section>')
    for d, s, t, body in posts:
        page(f"blog/{s}.html", f"{t} | Ravi Patel", body.strip().split("\n")[0][:155],
             f'<article class="article"><time>{d:%d %B %Y}</time><h1>{e(t)}</h1><div class="prose">{markdown(body)}</div></article>', root="../")

    mail = f'<p><a class="link" href="mailto:{e(EMAIL)}">{e(EMAIL)}</a></p>' if EMAIL else ""
    page("contact.html", "Contact | Ravi Patel", "Contact Ravi Patel for partnerships, speaking and media enquiries.",
         head("Let’s talk.", "Partnerships, speaking invitations, media and collaboration.")
         + f'<div class="reach"><a class="pill" href="{LINKEDIN}">Message me on LinkedIn</a>{mail}</div>')

    page("404.html", "Page not found | Ravi Patel", "Page not found.",
         head("Page not found", "The page you’re looking for has moved or doesn’t exist."), root="/")
    urls = [("" if h == "index.html" else h) for _, h in NAV] + [f"blog/{s}.html" for _, s, *_ in posts]
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(f"<url><loc>{SITE}/{u}</loc></url>" for u in urls) + "</urlset>")
    (OUT / "version.json").write_text(json.dumps({"v": VERSION}) + "\n")
    (OUT / "CNAME").write_text("ravipatales.com\n")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    print(f"Built {len(urls)} pages into {OUT}")

if __name__ == "__main__":
    build()
