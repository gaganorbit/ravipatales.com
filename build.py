#!/usr/bin/env python3
"""Builds ravipatales.com into ./public. Usage: python3 build.py (no dependencies)."""
import datetime, html, pathlib, re, shutil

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

def page(path, title, desc, body, root=""):
    links = "".join(
        f'<a href="{root}{h}"{" aria-current=page" if h == path else ""}>{n}</a>' for n, h in NAV[1:])
    url = f"{SITE}/{'' if path == 'index.html' else path}"
    clocks = "".join(f'<li>{c} <time data-tz="{z}">–</time></li>' for c, z in
                     (("Ahmedabad", "Asia/Kolkata"), ("Houston", "America/Chicago"), ("Waterloo", "America/Toronto")))
    ask = "" if path == "contact.html" else f'<a class="bigmail" href="{root}contact.html">Start a conversation <span aria-hidden="true">→</span></a>'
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
<meta name="theme-color" content="#062a33">
<link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600&display=swap">
<link rel="stylesheet" href="{root}assets/style.css">
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"Person","name":"Ravi Patel","url":"{SITE}/","jobTitle":"Entrepreneur","sameAs":["{LINKEDIN}"]}}</script>
<script src="{root}assets/site.js" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><a class="brand" href="{root}index.html">Ravi Patel</a><nav aria-label="Main">{links}</nav></header>
<main id="main">{body}</main>
<footer>{ask}
<div class="foot"><ul class="clocks" aria-label="Local time">{clocks}</ul><a href="{LINKEDIN}" rel="me noopener">LinkedIn ↗</a><span>© {datetime.date.today().year} Ravi Patel</span></div></footer>
</body>
</html>
"""
    target = OUT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(doc, encoding="utf-8")

def ventures():
    return '<ol class="index">' + "".join(
        f'<li><h3>{e(n)}</h3><p class="what">{e(d)}</p><p class="where">{e(f)}<br>{e(p)}<br>{e(r)}, {e(s[-4:])}–</p></li>'
        for n, r, s, p, f, d in VENTURES) + "</ol>"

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
    return f'<section class="band"><h2>{e(title)}</h2><div>{inner}</div></section>'

def head(title, lead):
    return f'<div class="intro"><h1>{e(title)}</h1><p>{e(lead)}</p></div>'

def build():
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(ROOT / "assets", OUT / "assets")
    posts = load_posts()
    companies = "".join(f'<li><a href="ventures.html"><strong>{e(n)}</strong><span>{e(f)}</span></a></li>' for n, r, s, p, f, d in VENTURES)
    page("index.html", "Ravi Patel | Entrepreneur",
         "Ravi Patel is an entrepreneur building companies in space technology, healthcare and software.",
         f'''<div class="hero"><div class="hero-text"><h1>Ravi Patel<span>Entrepreneur</span></h1>
<p>I build and run companies in space technology, healthcare and software, across India, the United States and Canada.</p>
<div class="actions"><a class="button" href="ventures.html">View my ventures</a><a class="link" href="about.html">About me</a></div></div>
<figure><img src="assets/hero.jpg" alt="Portrait of Ravi Patel" width="640" height="853"></figure></div>
<ul class="companies" aria-label="Companies">{companies}</ul>'''
         + section("Ventures", ventures()) + section("Writing", post_list(posts[:3])))

    page("about.html", "About | Ravi Patel", "Ravi Patel’s background, experience and education.",
         head("About", "Great businesses are built through clarity, adaptability, strong execution and relentless focus on value creation.")
         + section("Profile", '''<div class="prose"><p>I specialize in building and scaling technology-driven businesses. I’ve led initiatives across healthcare, digital platforms and emerging technologies, turning complex challenges into scalable, user-centric solutions.</p>
<p>I combine strategic vision with hands-on execution to drive sustainable growth across products, teams and operations.</p>
<p>My interests are technology, AI, startups, digital transformation, product innovation, scalable operations and leadership.</p></div>''')
         + section("Now", rows([(n, r, f"{s[-4:]} –") for n, r, s, *_ in VENTURES]))
         + section("Before", rows([(a, b, c) for a, b, c in EARLIER])) + section("Education", rows(EDUCATION))
         + section("Certifications", rows(CERTS)))

    page("ventures.html", "Ventures | Ravi Patel", "Companies Ravi Patel has founded or co-founded.",
         head("Ventures", "Four companies in space technology, healthcare, venture building and software.") + section("Companies", ventures()))

    page("blog.html", "Blog | Ravi Patel", "Articles by Ravi Patel on technology, startups and space.",
         head("Writing", "Notes on technology, entrepreneurship and building companies.") + section("Articles", post_list(posts)))
    for d, s, t, body in posts:
        page(f"blog/{s}.html", f"{t} | Ravi Patel", body.strip().split("\n")[0][:155],
             f'<article class="article"><time>{d:%d %B %Y}</time><h1>{e(t)}</h1><div class="prose">{markdown(body)}</div></article>', root="../")

    mail = f'<p><a class="link" href="mailto:{e(EMAIL)}">{e(EMAIL)}</a></p>' if EMAIL else ""
    page("contact.html", "Contact | Ravi Patel", "Contact Ravi Patel for partnerships, speaking and media enquiries.",
         head("Contact", "For partnerships, speaking invitations, media enquiries and collaboration.")
         + section("Reach me", f'<a class="bigmail" href="{LINKEDIN}">Message me on LinkedIn <span aria-hidden="true">↗</span></a>{mail}'))

    page("404.html", "Page not found | Ravi Patel", "Page not found.",
         head("Page not found", "The page you’re looking for has moved or doesn’t exist."), root="/")
    urls = [("" if h == "index.html" else h) for _, h in NAV] + [f"blog/{s}.html" for _, s, *_ in posts]
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(f"<url><loc>{SITE}/{u}</loc></url>" for u in urls) + "</urlset>")
    (OUT / "CNAME").write_text("ravipatales.com\n")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    print(f"Built {len(urls)} pages into {OUT}")

if __name__ == "__main__":
    build()
