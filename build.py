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
SITES = {  # each company's own website
    "Gagan Orbit": "gaganorbit.com",
    "Zenexa": "zenexainfotech.com",
    "Scalifyr Global Ventures": "scalifyrgroup.com",
    "Space IT": "spaceit.ca",
}

LOGOS = {  # logo file in assets/logos/ (None = no logo supplied yet)
    "Gagan Orbit": ("gagan-orbit.png", "g"),
    "Zenexa": ("zenexa.svg", "z"),
    "Scalifyr Global Ventures": ("scalifyr.png", "c"),
    "Space IT": ("space-it.svg", "s"),
}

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

def logo(n, root=""):
    f, k = LOGOS[n]
    return f'<img class="logo {k}" src="{root}assets/logos/{f}" alt="{e(n)} logo">'

TIMELINE = [  # (year, title, place, text)
    ("2026", "Founded Gagan Orbit", "Ahmedabad, India", "Satellite manufacturing and space technology, built on disciplined engineering and regulatory integrity."),
    ("2025", "Co-founded Zenexa and Scalifyr", "Houston · Gandhinagar", "Healthcare technology and a venture-building group, started within months of each other."),
    ("2018", "Founded Space IT", "Waterloo, Canada", "Web applications for logistics and food businesses, and the start of a career as a founder."),
    ("2018", "Graduate Certificate, IT Network Security", "Conestoga College", "Security, networks and infrastructure, alongside work in IT operations."),
    ("2012", "Diploma, Business Administration", "Conestoga College", "Management, marketing and accounting, with hands-on ERP and CRM work."),
    ("2009", "Computer Engineering", "Gujarat Technological University", "Where the engineering foundation began."),
]
VALUES = [
    ("Clarity", "Know exactly what the business is for, and say it plainly."),
    ("Adaptability", "Change the plan quickly when the facts change."),
    ("Execution", "Strategy only counts once it ships, on time and to standard."),
    ("Value creation", "Judge every decision by the lasting value it creates."),
]
FACTS = [("12+", "years across healthcare and technology"), ("4", "companies founded or co-founded"), ("3", "countries: India, the United States, Canada"), ("2018", "year the first company was founded")]

def post_list(posts, root=""):
    if not posts:
        return (f'<div class="soon"><h3>The first article is on its way.</h3>'
                f'<p>Until then, my latest thinking is on <a href="{LINKEDIN}">LinkedIn</a>.</p></div>')
    return '<ul class="rows">' + "".join(
        f'<li><time>{d:%d %b %Y}</time><strong><a href="{root}blog/{s}.html">{e(t)}</a></strong></li>'
        for d, s, t, _ in posts) + "</ul>"

def venture_cards(root=""):
    return '<div class="cards">' + "".join(
        f'''<article class="card" id="v{i}"><div class="logobox">{logo(n, root)}</div>
<p class="tag">{e(f)}</p><h3>{e(n)}</h3><p>{e(d)}</p>
<p class="visit"><a href="https://{SITES[n]}" target="_blank" rel="noopener">Visit {SITES[n]} <span aria-hidden="true">↗</span><span class="sr"> (opens in a new tab)</span></a></p>
<dl><div><dt>Role</dt><dd>{e(r)}</dd></div><div><dt>Based in</dt><dd>{e(p)}</dd></div><div><dt>Since</dt><dd>{e(s)}</dd></div></dl></article>'''
        for i, (n, r, s, p, f, d) in enumerate(VENTURES)) + "</div>"

def timeline():
    return '<ol class="timeline">' + "".join(
        f'<li><time>{y}</time><div><h3>{e(t)}</h3><p class="where">{e(w)}</p><p>{e(x)}</p></div></li>' for y, t, w, x in TIMELINE) + "</ol>"

def values():
    return '<ul class="values">' + "".join(f"<li><h3>{e(t)}</h3><p>{e(x)}</p></li>" for t, x in VALUES) + "</ul>"

def facts():
    return '<dl class="facts">' + "".join(f"<div><dd>{e(n)}</dd><dt>{e(t)}</dt></div>" for n, t in FACTS) + "</dl>"

def rows(items):
    return '<ul class="rows">' + "".join(
        f'<li><time>{e(c)}</time><strong>{e(a)}</strong><span>{e(b)}</span></li>' for a, b, c in items) + "</ul>"

def section(title, inner, tone="", lead="", cls=""):
    lead = f'<p class="lead">{e(lead)}</p>' if lead else ""
    return f'<section class="sec {tone} {cls}"><div class="w"><h2>{e(title)}</h2>{lead}{inner}</div></section>'

def head(title, lead):
    return f'<div class="pagehead"><div class="w"><h1>{e(title)}</h1><p>{e(lead)}</p></div></div>'

def cta(root=""):
    return (f'<section class="cta"><div class="w"><h2>Let’s talk.</h2><p>For partnerships, speaking invitations and media enquiries.</p>'
            f'<a class="btn" href="{root}contact.html">Get in touch</a></div></section>')

def page(path, title, desc, body, root=""):
    links = "".join(f'<a href="{root}{h}"{" aria-current=page" if h == path else ""}>{n}</a>' for n, h in NAV[1:])
    url = f"{SITE}/{'' if path == 'index.html' else path}"
    ventures_links = "".join(f'<li><a href="{root}ventures.html#v{i}">{e(v[0])}</a></li>' for i, v in enumerate(VENTURES))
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
<meta name="theme-color" content="#06202b">
<meta name="site-version" content="{VERSION}" data-src="{root}version.json">
<link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Newsreader:opsz,wght@6..72,400;6..72,500;6..72,600&display=swap">
<link rel="stylesheet" href="{root}assets/style.css?v={VERSION}">
<script src="{root}assets/site.js?v={VERSION}" defer></script>
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"Person","name":"Ravi Patel","url":"{SITE}/","jobTitle":"Entrepreneur","sameAs":["{LINKEDIN}"]}}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="w bar"><a class="brand" href="{root}index.html"><span class="mono">RP</span>Ravi Patel</a>
<nav aria-label="Main">{links}<a class="navbtn" href="{root}contact.html">Let’s talk</a></nav></div></header>
<main id="main">{body}</main>
<footer><div class="w"><div class="fcols">
<div><p class="fbrand">Ravi Patel</p><p>Entrepreneur building companies in space technology, healthcare and software.</p></div>
<div><h4>Explore</h4><ul>{"".join(f'<li><a href="{root}{h}">{n}</a></li>' for n, h in NAV)}</ul></div>
<div><h4>Companies</h4><ul>{ventures_links}</ul></div>
<div><h4>Connect</h4><ul><li><a href="{LINKEDIN}" rel="me noopener">LinkedIn</a></li><li><a href="{root}contact.html">Contact</a></li></ul></div></div>
<p class="legal">© {datetime.date.today().year} Ravi Patel. All rights reserved.</p></div></footer>
</body>
</html>
"""
    target = OUT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(doc, encoding="utf-8")

STORY = """<ol class="stages">
<li><span class="when">Before 2007</span><span class="where">India</span><p>The journey began while I was a young student and had one big ambition in my vision.</p></li>
<li><span class="when">2011</span><span class="where">Canada</span><p>Small businesses taught the basics, and the corporate world taught discipline.</p></li>
<li><span class="when">2018</span><span class="where">Ventures</span><p>A first company came, and every venture since has taught something new.</p></li>
</ol>
<blockquote class="aim"><p>The work is ever growing, and so is the learning. The thought evolves, and the aim behind it is the same: to build a society that innovates for the betterment of Earth.</p></blockquote>"""

def build():
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(ROOT / "assets", OUT / "assets")
    posts = load_posts()

    page("index.html", "Ravi Patel | Entrepreneur",
         "Ravi Patel is an entrepreneur building companies in space technology, healthcare and software.",
         f'''<section class="hero"><div class="w hgrid"><div class="htext">
<p class="role">Entrepreneur</p>
<h1>Learning and building across <span class="k1">Space</span>, <span class="k2">Healthcare</span> and <span class="k3">Technology</span>.</h1>

<p class="lead">Founder and director of four companies in India, the United States and Canada.</p>
<div class="actions"><a class="btn" href="ventures.html">Explore my companies</a><a class="btn ghost" href="about.html">About me</a></div></div>
<figure class="portrait"><img src="assets/hero.jpg" alt="Portrait of Ravi Patel" width="640" height="853">
<figcaption><strong>Ravi Patel</strong><span>Director &amp; Founder, Gagan Orbit</span></figcaption></figure></div>
<div class="w">{facts()}</div></section>'''
         + f'''<section class="sec light story"><div class="w"><h2>The Journey</h2>{STORY}<p class="readmore"><a class="more" href="about.html">Read the full story <span aria-hidden="true">→</span></a></p></div></section>'''
         + section("Ventures", venture_cards(), "pale", "Four businesses across three countries, each built around a real operational problem.")
         + section("What I believe", values(), "dark")
         + section("Milestones", timeline(), "light", "From computer engineering to founding companies in India, the United States and Canada.")
         + section("Writing", post_list(posts[:3]), "pale") + cta())

    page("about.html", "About | Ravi Patel", "Ravi Patel’s background, experience and education.",
         head("About", "Entrepreneur and technology strategist.")
         + section("Profile", '''<div class="prose"><p>I specialize in building and scaling technology-driven businesses. I’ve led initiatives across healthcare, digital platforms and emerging technologies, turning complex challenges into scalable, user-centric solutions.</p>
<p>I combine strategic vision with hands-on execution to drive sustainable growth across products, teams and operations. My interests are technology, AI, startups, digital transformation, product innovation, scalable operations and leadership.</p></div>''', "light")
         + section("What I believe", values(), "dark")
         + section("Milestones", timeline(), "light")
         + section("Earlier experience", rows(EARLIER), "pale")
         + section("Education and certifications", rows(EDUCATION + [(a, b, c) for a, b, c in CERTS]), "light") + cta())

    page("ventures.html", "Ventures | Ravi Patel", "Companies Ravi Patel has founded or co-founded.",
         head("Ventures", "Four companies in space technology, healthcare, venture building and software.")
         + section("Founded and led", venture_cards(), "light") + cta())

    page("blog.html", "Blog | Ravi Patel", "Articles by Ravi Patel on technology, startups and space.",
         head("Writing", "On technology, entrepreneurship and building companies.") + section("Articles", post_list(posts), "light") + cta())
    for d, s, t, body in posts:
        page(f"blog/{s}.html", f"{t} | Ravi Patel", body.strip().split("\n")[0][:155],
             f'<article class="w article"><time>{d:%d %B %Y}</time><h1>{e(t)}</h1><div class="prose">{markdown(body)}</div></article>' + cta("../"), root="../")

    mail = f'<p><a href="mailto:{e(EMAIL)}">{e(EMAIL)}</a></p>' if EMAIL else ""
    page("contact.html", "Contact | Ravi Patel", "Contact Ravi Patel for partnerships, speaking and media enquiries.",
         head("Contact", "Partnerships, speaking invitations, media enquiries and collaboration.")
         + section("Reach me", f'''<div class="card contact"><h3>The best way to reach me is LinkedIn.</h3><p>I read every message and reply to the ones that fit.</p><a class="btn" href="{LINKEDIN}">Message me on LinkedIn</a>{mail}</div>''', "light"))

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
