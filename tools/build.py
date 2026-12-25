"""Generates every page of spectrumarch.org. Run: python3 tools/build.py"""
import os, re
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://www.spectrumarch.org"
# Google tag IDs for Ad Grants conversion tracking. Public values (they appear
# in page source). Leave empty to load no tracking at all.
GA_ID = os.environ.get("GA_MEASUREMENT_ID", "G-MR3WG3T594")   # GA4 property: spectrumarch.org
ADS_ID = os.environ.get("GOOGLE_ADS_ID", "AW-18508824359")   # Google Ads (Ad Grants) account tag
ADS_LEAD = os.environ.get("GOOGLE_ADS_LEAD", "AW-18508824359/Wl01CNDAxpodEKf-2PlE")  # "Submit lead form" conversion
TRACKING = bool(GA_ID or ADS_ID)
WL_JS = '  <script src="/assets/js/waitlist.js?v=20261205b" defer></script>\n'
EMAIL = "info@spectrumarch.org"
PHONE = "518-912-3561"
TEL = "+15189123561"
EIN = "42-3421753"

NAV = [("index.html","Home"),
       ("Support Brokerage", [("support-brokerage.html","What a Support Broker does"),
                              ("choosing-a-support-broker.html","Choosing a Support Broker"),
                              ("first-months-with-a-support-broker.html","Your first months with a broker"),
                              ("who-does-what-in-self-direction.html","Broker, Care Manager, or FI?"),
                              ("support-broker-faq.html","Support Broker FAQ"),
                              ("support-broker-capital-region.html","Areas we serve"),
                              ("capital-region-disability-resources.html","Capital Region resources"),
                              ("for-care-managers.html","For Care Managers"),
                              ("for-school-transition-teams.html","For school transition teams"),
                              ("become-a-support-broker.html","Become a Support Broker")]),
       ("Self-Direction", [("self-direction-guide.html","Step-by-step guide"),
                           ("opwdd-eligibility-requirements.html","OPWDD eligibility and diagnoses"),
                           ("self-direction-budget.html","Self-Direction budget and PRA"),
                           ("fiscal-intermediary.html","Fiscal Intermediaries"),
                           ("hiring-self-directed-staff.html","Hiring your own staff"),
                           ("individual-directed-goods-and-services.html","IDGS: goods and services"),
                           ("self-direction-budget-changes.html","Budget changes and renewal"),
                           ("self-direction-for-autistic-adults.html","Self-Direction for autistic adults"),
                           ("cas-assessment.html","The CAS assessment"),
                           ("opwdd-glossary.html","OPWDD glossary")]),
       ("blog.html","Blog"),("about.html","About"),("contact.html","Contact"),("waitlist.html","Join the Waitlist")]

ICON = {
 "home": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/></svg>',
 "people": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="8" r="3"/><circle cx="17" cy="9" r="2.5"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6"/><path d="M15 14.5c2.8 0 5 2.2 5 5"/></svg>',
 "path": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 20V11a8 8 0 0 1 16 0v9"/><path d="M9 20v-8a3 3 0 0 1 6 0v8"/></svg>',
 "book": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 21V5"/></svg>',
 "heart": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/></svg>',
 "chat": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 5h16v11H9l-5 4z"/></svg>',
}


CLEAN_LINK = re.compile(r'((?:https://www\.spectrumarch\.org)?/)([A-Za-z0-9_/-]*?)(index)?\.html(?=["#?<\s])')
def clean_urls(html):
    """Rewrite internal links like /about.html -> /about, /index.html -> /, /blog.html -> /blog."""
    def fix(m):
        base, path, idx = m.group(1), m.group(2), m.group(3)
        if idx is not None:          # /index.html or /x/index.html
            return base + path.rstrip("/")
        return base + path
    return CLEAN_LINK.sub(fix, html)

def page(fname, title, desc, body, head_extra="", noindex=False, full_title=None, og_image=None):
    cur = ' aria-current="page"'
    cta = ' class="nav-cta"'
    items = []
    for h, t in NAV:
        if isinstance(t, list):
            act = ' class="active"' if any(u == fname for u, _ in t) else ""
            sub = "\n".join(f'              <li><a href="/{u}"{cur if u==fname else ""}>{lbl}</a></li>' for u, lbl in t)
            items.append(f'''        <li class="has-sub"><details><summary{act}>{h}</summary>
            <ul class="sub">
{sub}
            </ul></details></li>''')
        else:
            items.append(f'        <li><a href="/{"" if h=="index.html" else h}"{cur if h==fname else ""}{cta if h=="waitlist.html" else ""}>{t}</a></li>')
    nav = "\n".join(items)
    canon = SITE + "/" + ("" if fname=="index.html" else fname)
    if full_title is None:
        full_title = "Spectrum Arch, Inc. — Building the Arch to Independence" if fname=="index.html" else f"{title} | Spectrum Arch, Inc."
    # Google shows roughly 60 characters of a title and 160 of a description.
    # Drop the brand suffix from long titles and trim long descriptions at a word.
    for suffix in (" | Spectrum Arch, Inc.", " | Spectrum Arch"):
        if len(full_title) > 65 and full_title.endswith(suffix):
            full_title = full_title[:-len(suffix)]
    if len(desc) > 160:
        desc = desc[:157].rsplit(" ", 1)[0].rstrip(",.;:") + "…"
    if noindex:
        seo = '  <meta name="robots" content="noindex">\n'
    else:
        seo = f'  <link rel="canonical" href="{canon}">\n'
    og_url = "" if noindex else f'  <meta property="og:url" content="{canon}">\n'
    # Pages with no structured data of their own get a WebPage + breadcrumb block.
    if not noindex and "application/ld+json" not in head_extra and fname != "index.html":
        _t = {"contact.html": "ContactPage", "about.html": "AboutPage"}.get(fname, "WebPage")
        head_extra = ld({"@context": "https://schema.org", "@type": _t, "name": full_title, "description": desc,
                         "url": canon, "inLanguage": "en-US",
                         "isPartOf": {"@type": "WebSite", "name": "Spectrum Arch, Inc.", "url": SITE + "/"},
                         "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [
                             {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                             {"@type": "ListItem", "position": 2, "name": title, "item": canon}]}}) + head_extra
    analytics_tag = (f'  <script src="/assets/js/analytics.js" data-ga="{GA_ID}" data-ads="{ADS_ID}" data-ads-lead="{ADS_LEAD}" defer></script>' if TRACKING else "")
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{full_title}</title>
  <meta name="description" content="{desc}">
{seo}  <meta property="og:title" content="{full_title}">
  <meta property="og:description" content="{desc}">
{og_url}  <meta property="og:type" content="website">
  <meta property="og:image" content="{og_image or 'https://www.spectrumarch.org/assets/icons/icon-512.png'}">
  <meta property="og:site_name" content="Spectrum Arch, Inc.">
  <meta name="twitter:card" content="{'summary_large_image' if og_image else 'summary'}">
  <meta name="theme-color" content="#2f6f8f">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="icon" href="/favicon.ico" sizes="48x48">
  <link rel="icon" href="/assets/icons/icon-192.png" type="image/png" sizes="192x192">
  <link rel="apple-touch-icon" href="/assets/icons/icon-180.png">
  <link rel="stylesheet" href="/assets/css/site.css">
  <script src="/assets/js/site.js" defer></script>
{analytics_tag}
{head_extra}</head>
<body>
  <a class="skip-link" href="#main">Skip to main content</a>

  <header class="site-header">
    <div class="container">
      <a class="brand" href="/"><img src="/assets/img/logo.svg" alt="" width="40" height="40">Spectrum Arch, Inc.</a>
      <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">Menu</button>
      <nav id="site-nav" class="site-nav" aria-label="Main">
        <ul>
{nav}
        </ul>
      </nav>
    </div>
  </header>

  <main id="main">
{body}
  </main>

  <footer class="site-footer">
    <div class="container">
      <div>
        <h2>Spectrum Arch, Inc.</h2>
        <p>Building the Arch to Independence. Support Brokerage for people with developmental disabilities and their families who self-direct their OPWDD services, in Saratoga County and the Capital Region.</p>
      </div>
      <div>
        <h2>Explore</h2>
        <ul>
          <li><a href="/support-brokerage.html">Support Brokerage</a></li>
          <li><a href="/waitlist.html">Join the waitlist</a></li>
          <li><a href="/support-broker-faq.html">Support Broker FAQ</a></li>
          <li><a href="/support-broker-capital-region.html">Areas we serve</a></li>
          <li><a href="/services.html">Residential (on hold)</a></li>
          <li><a href="/resources.html">Resources</a></li>
          <li><a href="/get-involved.html">Get involved</a></li>
          <li><a href="/blog.html">Blog</a></li>
          <li><a href="/privacy.html">Privacy</a></li>
          <li><a href="/accessibility.html">Accessibility</a></li>
        </ul>
      </div>
      <div>
        <h2>Contact</h2>
        <ul>
          <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
          <li><a href="tel:{TEL}">{PHONE}</a></li>
          <li>29 Westbury Court<br>Clifton Park, NY 12065</li>
        </ul>
      </div>
      <p class="legal">&copy; <span id="year">2026</span> Spectrum Arch, Inc. Spectrum Arch is a 501(c)(3) nonprofit organization (EIN {EIN}). Donations are tax-deductible to the extent allowed by law. This website shares general information and is not medical or legal advice.</p>
    </div>
  </footer>
</body>
</html>
'''
    html = clean_urls(html)
    out_path = "blog/index.html" if fname == "blog.html" else fname   # /blog serves the blog index
    os.makedirs(os.path.dirname(os.path.join(OUT, out_path)), exist_ok=True)
    with open(os.path.join(OUT, out_path), "w") as f:
        f.write(html)

def card(icon, h, p):
    return f'''        <div class="card">
          <div class="icon">{ICON[icon]}</div>
          <h3>{h}</h3>
          <p>{p}</p>
        </div>'''

ICON["shield"]='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l8 3v6c0 4.5-3.4 8.2-8 9-4.6-.8-8-4.5-8-9V6z"/></svg>'
ICON["pulse"]='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12h4l3-7 4 14 3-7h4"/></svg>'
ICON["check"]='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 11l3 3 8-8"/><path d="M20 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/></svg>'

STATUS = '''        <div class="callout">
          <h3>Residential homes: on hold</h3>
          <p>Opening community homes remains a long-term goal for Spectrum Arch, but that work is on hold for now. Our current focus is Support Brokerage. We will post updates here if that changes.</p>
        </div>'''

ORG_LD = '  <script type="application/ld+json">\n  {\n    "@context": "https://schema.org",\n    "@type": "NGO",\n    "name": "Spectrum Arch, Inc.",\n    "alternateName": "Spectrum Arch",\n    "slogan": "Building the Arch to Independence",\n    "url": "https://www.spectrumarch.org/",\n    "logo": "https://www.spectrumarch.org/assets/icons/icon-512.png",\n    "description": "Support Brokerage for people with developmental disabilities and their families who self-direct their OPWDD services in Saratoga County and the Capital Region of New York.",\n    "nonprofitStatus": "Nonprofit501c3",\n    "taxID": "42-3421753",\n    "foundingDate": "2026-06-15",\n    "email": "info@spectrumarch.org",\n    "telephone": "+1-518-912-3561",\n    "address": {\n      "@type": "PostalAddress",\n      "streetAddress": "29 Westbury Court",\n      "addressLocality": "Clifton Park",\n      "addressRegion": "NY",\n      "postalCode": "12065",\n      "addressCountry": "US"\n    },\n    "areaServed": ["Saratoga County, NY", "Albany County, NY", "Schenectady County, NY", "Rensselaer County, NY", "Capital Region, NY"],\n    "founder": { "@type": "Person", "name": "Asad M. Butt" }\n  }\n  </script>\n'

# =====================================================================
# Support Brokerage section
# =====================================================================
import json

# One place to change once OPWDD approval for Support Brokerage is in hand.
SB_STATUS = '''        <div class="callout">
          <h3>Where we are</h3>
          <p>Spectrum Arch works with OPWDD-authorized Support Brokers who serve families through our organization across Saratoga County and the Capital Region. <a href="/waitlist.html">Join our list</a> and we'll contact you to talk through where you are and match you with a broker. We also publish <a href="/self-direction-guide.html">free guides</a> for New York families and offer free consultations as part of our community help.</p>
        </div>'''

SB_LINKS = '''        <div class="grid grid-3">
          <a class="card card-link" href="/support-brokerage.html"><h3>Support Brokerage</h3><p>What a Support Broker does and how we help.</p></a>
          <a class="card card-link" href="/self-direction-guide.html"><h3>Self-Direction guide</h3><p>Every step, from OPWDD eligibility to hiring staff.</p></a>
          <a class="card card-link" href="/support-broker-faq.html"><h3>Questions and answers</h3><p>Cost, timing, choosing a broker, and more.</p></a>
        </div>'''

def ld(obj):
    return '  <script type="application/ld+json">\n' + json.dumps(obj, indent=2) + '\n  </script>\n'

def crumbs(*items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + "/" + u}
                                for i, (n, u) in enumerate(items)]}

COUNTIES = [
    ("Saratoga County", "Saratoga Springs, Clifton Park, Halfmoon, Malta, Ballston Spa, Wilton, Mechanicville, and Waterford"),
    ("Albany County", "Albany, Colonie, Latham, Guilderland, Bethlehem, Delmar, Cohoes, and Watervliet"),
    ("Schenectady County", "Schenectady, Niskayuna, Glenville, Scotia, and Rotterdam"),
    ("Rensselaer County", "Troy, Rensselaer, East Greenbush, North Greenbush, and Brunswick"),
    ("Warren County", "Glens Falls, Queensbury, and Lake George"),
    ("Washington County", "Hudson Falls, Fort Edward, Greenwich, and Granville"),
    ("Columbia County", "Hudson, Chatham, Kinderhook, and Valatie"),
    ("Greene County", "Catskill, Coxsackie, and Cairo"),
]

CATEGORIES = {
    "school":         ("School & Early Years", "Early Intervention, preschool special education, IEPs, 504 plans, evaluations, and your rights at school."),
    "opwdd":          ("OPWDD & Services", "Eligibility, waivers, care management, day programs, respite, family support, and housing in New York."),
    "self-direction": ("Self-Direction", "Planning, budgets, staff, Fiscal Intermediaries, and working with a Support Broker."),
    "money":          ("Money & Benefits", "SSI, Medicaid, ABLE accounts, work incentives, and protecting benefits."),
    "planning":       ("Planning & Legal", "Turning 18 and 21, decision-making, trusts, and planning for the future."),
    "health":         ("Health & Safety", "Crisis support, emergency planning, wandering prevention, and staying safe."),
    "family":         ("Family & Daily Life", "Transportation, travel, assistive technology, caregiver support, and everyday life."),
}

import glob, re, datetime, html as htmlmod

BLOG_DIR = os.path.join(OUT, "content", "blog")
os.makedirs(os.path.join(OUT, "blog"), exist_ok=True)

def read_post(path):
    raw = open(path, encoding="utf-8").read()
    m = re.match(r"\s*<!--(.*?)-->\s*(.*)", raw, re.S)
    meta = {}
    for line in m.group(1).strip().splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip()
    meta["body"] = m.group(2).strip()
    meta["slug"] = os.path.splitext(os.path.basename(path))[0]
    meta["tags"] = [t.strip() for t in meta.get("tags", "").split(",") if t.strip()]
    return meta

TODAY = os.environ.get("BUILD_DATE") or datetime.date.today().isoformat()  # BUILD_DATE lets you preview scheduled posts
POSTS = sorted((p for p in map(read_post, glob.glob(os.path.join(BLOG_DIR, "*.html")))
                if p.get("status") == "published" and p["date"] <= TODAY), key=lambda p: p["date"], reverse=True)

# ---------------- Home ----------------
page("index.html", "Home",
 "Spectrum Arch is a Clifton Park nonprofit offering Support Brokerage for OPWDD Self-Direction in Saratoga, Albany, Schenectady, Rensselaer and the Capital Region. Join our waitlist.",
f'''    <section class="hero">
      <div class="container">
        <div>
          <span class="eyebrow">Building the Arch to Independence</span>
          <h1>Support Brokerage for families who self-direct in the Capital Region</h1>
          <p class="lead">OPWDD Self-Direction lets people with developmental disabilities choose their own supports, staff, and schedule. A Support Broker helps you plan it, budget it, and keep it running. Spectrum Arch, a local nonprofit, connects Capital Region families with OPWDD-authorized Support Brokers who do exactly that.</p>
          <div class="btn-row">
            <a class="btn btn-primary" href="/waitlist.html">Join the waitlist</a>
            <a class="btn btn-ghost" href="/support-brokerage.html">How Support Brokerage works</a>
          </div>
        </div>
        <img class="hero-art" src="/assets/img/logo.svg" alt="">
      </div>
    </section>

    <section class="section alt">
      <div class="container grid grid-2">
        <div>
          <h2>Self-Direction gives families real choices. It also comes with a lot of paperwork.</h2>
          <p>With Self-Direction you can hire people you trust, build a week around the person instead of a program's schedule, and spend an approved budget on what actually helps. To get there, someone has to build a Circle of Support, turn goals into a budget, get it approved, hire staff through a Fiscal Intermediary, and keep it all on track year after year.</p>
          <p>That is the Support Broker's job. People who self-direct with Budget Authority work with one.</p>
        </div>
        <div class="card">
          <h3>A Support Broker helps you:</h3>
          <ul class="check-list">
            <li>Understand your Self-Direction options in plain language</li>
            <li>Bring together your Circle of Support</li>
            <li>Turn Life Plan goals into a self-direction budget</li>
            <li>Find, hire, and keep good staff</li>
            <li>Adjust the plan as needs change, and stay ready for annual renewals</li>
          </ul>
          <p><a href="/support-brokerage.html">More about what a Support Broker does</a></p>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container grid grid-2">
{SB_STATUS}
        <div>
          <h2>Why reach out now?</h2>
          <p>Getting Self-Direction started takes time: eligibility, waiver enrollment, a Care Manager, and a budget. If you contact us now, we can talk through where you are in that process and match you with a broker when you're ready for one.</p>
          <p>Joining is free and doesn't commit you to anything.</p>
          <div class="btn-row"><a class="btn btn-primary" href="/waitlist.html">Join the waitlist</a></div>
        </div>
      </div>
    </section>

    <section class="section alt">
      <div class="container">
        <h2>Start here</h2>
{SB_LINKS}
        <p class="mt-2">Serving families in <a href="/support-broker-capital-region.html">Saratoga, Albany, Schenectady, Rensselaer, and the surrounding counties</a>. Help is available in English, Urdu, Hindi, Punjabi, and Pashto.</p>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <h2>Explore by topic</h2>
        <p>Plain-language guides for New York families of children and adults with disabilities.</p>
        <div class="topic-grid">
{chr(10).join(f'          <a class="topic-tile cat-{c}" href="/blog/topics/{c}.html"><strong>{n}</strong><span>{d}</span></a>' for c, (n, d) in CATEGORIES.items() if any(p.get('category') == c for p in POSTS))}
        </div>
      </div>
    </section>

    <section class="section alt">
      <div class="container grid grid-2">
        <div>
          <h2>From our blog</h2>
          <ul class="list-plain">
            <li><a href="/blog/turning-21-autism-new-york.html">Turning 21 with autism in New York: what ends, what doesn't, and what to do first</a></li>
            <li><a href="/blog/self-direction-or-agency-services.html">Self-Direction or agency services? Questions to help your family decide</a></li>
            <li><a href="/blog/what-a-fiscal-intermediary-does.html">What a Fiscal Intermediary does in OPWDD Self-Direction</a></li>
          </ul>
          <p><a href="/blog.html">All posts</a></p>
        </div>
        <div class="card">
          <h3>For Care Managers</h3>
          <p>Supporting a family that wants to self-direct? You can add them to our waitlist with their permission, and we will contact them directly.</p>
          <p><a href="/waitlist.html#care-managers">Refer a family</a></p>
        </div>
      </div>
    </section>
''', head_extra=ORG_LD, full_title="Support Broker in Saratoga & Albany, NY | Spectrum Arch, Inc.")

# ---------------- About ----------------
page("about.html", "About us",
 "About Spectrum Arch, Inc.: our mission, vision, board of directors, and organizational status.",
f'''    <section class="page-head">
      <div class="container">
        <h1>Building the Arch to Independence</h1>
        <p class="lead">Spectrum Arch, Inc. is a New York nonprofit based in Clifton Park. We support people with autism and developmental disabilities and their families, starting with Support Brokerage for families who self-direct their OPWDD services.</p>
      </div>
    </section>

    <section class="section alt">
      <div class="container grid grid-2">
        <div class="card">
          <h2>Our mission</h2>
          <p>Spectrum Arch provides safe, person-centered, community-integrated residential services that enable adults with autism spectrum disorder and developmental disabilities to live with dignity, independence, and purpose.</p>
        </div>
        <div class="card">
          <h2>Our vision</h2>
          <p>To become the Capital District's leading provider of high-quality, innovative residential services that reflect best practices in autism support and developmental disabilities services.</p>
        </div>
      </div>
    </section>

    <section class="section" id="today">
      <div class="container narrow">
        <h2>How we work toward our mission today</h2>
        <p>New York has not opened applications for new residential homes in about two years, and no one can say when it will. So the board decided not to wait. The goal behind our mission is the same: adults with autism and developmental disabilities living with dignity, independence, and purpose in their own communities. Today we pursue it through <a href="/support-brokerage.html">Support Brokerage</a>, which helps people who self-direct their OPWDD services build a life around their own goals, often while living at home or in housing they choose.</p>
        <p>Right now, Spectrum Arch:</p>
        <ul>
          <li><strong>Publishes free, plain-language guides</strong> for New York families on OPWDD eligibility, Self-Direction, budgets, hiring staff, school transitions, benefits, and planning for the future. See the <a href="/self-direction-guide.html">Self-Direction guide</a> and our <a href="/blog.html">blog</a>.</li>
          <li><strong>Offers free consultations to families</strong> as part of our community help: we talk through where a family is in the process and point them to the right next step, such as OPWDD's Front Door, a Care Coordination Organization, or county services.</li>
          <li><strong>Connects families with OPWDD-authorized Support Brokers</strong> who work with Spectrum Arch, and keeps a list of Capital Region families who want one so we can match them as brokers have availability.</li>
        </ul>
        <p>Residential services remain a long-term goal. You can read about the <a href="/services.html">model we hope to offer</a> when the state reopens applications.</p>
      </div>
    </section>

    <section class="section" id="founder">
      <div class="container founder">
        <img src="/assets/img/asad-butt.jpg" alt="Asad M. Butt, President and Founder of Spectrum Arch" width="220" height="219" loading="lazy">
        <div>
          <h2>Our founder</h2>
          <p><strong>Asad M. Butt</strong> founded Spectrum Arch and serves as its President. He is based in Clifton Park and is an advocate for families raising children on the autism spectrum: mentoring caregivers, taking part in community awareness events, and working with organizations that help families find housing and services.</p>
          <p>He is Chairman of the Board of the Global Relief and Support Corporation, a New York State licensed real estate salesperson in the Capital Region, and holds an MBA in Supply Chain Management and a certification in negotiation from eCornell. He speaks English, Urdu, Hindi, Punjabi, and Pashto.</p>
          <p>He founded Spectrum Arch to address a gap many Capital District families face: when school services end at 21, there are far too few residential options, and many adults stay at home with aging parents and no plan for the future.</p>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container narrow">
        <figure class="photo">
          <img src="/assets/img/national-pta-convention.jpg" srcset="/assets/img/national-pta-convention-800.jpg 800w, /assets/img/national-pta-convention.jpg 1600w" sizes="(max-width: 800px) 100vw, 760px" width="1600" height="624" loading="lazy" alt="Asad M. Butt standing between two PTA members at the National PTA convention">
          <figcaption>Asad M. Butt, Spectrum Arch's President, at the National PTA convention, where he went to learn more about the options available to children with special needs and their families.</figcaption>
        </figure>
      </div>
    </section>

    <section class="section alt">
      <div class="container">
        <h2>Board of directors</h2>
        <p>Spectrum Arch is governed by a volunteer board of three directors, two of them independent. Directors are not paid for board service, and the board has adopted a conflict of interest policy.</p>
        <div class="grid grid-3">
          <div class="card board-card">
            <img src="/assets/img/asad-butt-headshot.jpg" alt="Asad M. Butt" width="120" height="120" loading="lazy">
            <h3>Asad M. Butt</h3>
            <p class="board-role">President and Founder</p>
            <p>An advocate for Capital Region families raising children on the autism spectrum. Asad also chairs the board of the Global Relief and Support Corporation and has served as a director of other organizations. <a href="#founder">More about Asad</a></p>
          </div>
          <div class="card board-card">
            <img src="/assets/img/tyrone-crooks.jpg" alt="Tyrone Crooks" width="120" height="120" loading="lazy">
            <h3>Tyrone Crooks</h3>
            <p class="board-role">Director (Independent)</p>
            <p>An entrepreneur with deep expertise in financial management. Tyrone has built successful companies and serves with several charitable nonprofits, and brings that experience to the board's oversight of Spectrum Arch's finances and governance.</p>
          </div>
          <div class="card board-card">
            <img src="/assets/img/khalid-rehman.jpg" alt="Khalid (Kay) Rehman" width="120" height="120" loading="lazy">
            <h3>Khalid (Kay) Rehman</h3>
            <p class="board-role">Director (Independent)</p>
            <p>A London-based entrepreneur in the hospitality industry. Kay has a track record of building successful businesses and is involved with several charitable nonprofits, bringing a focus on service, operations, and the experience of the people being served.</p>
          </div>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container grid grid-2">
        <div>
          <h2>Our organization</h2>
          <ul class="list-plain">
            <li><strong>Legal status:</strong> 501(c)(3) tax-exempt nonprofit corporation</li>
            <li><strong>EIN:</strong> {EIN}</li>
            <li><strong>Incorporated:</strong> New York State, June 15, 2026</li>
            <li><strong>IRS 501(c)(3) determination:</strong> July 2, 2026</li>
            <li><strong>Service area:</strong> Saratoga County, expanding across the Capital District</li>
          </ul>
        </div>
        <div>
          <h2>Governance and readiness</h2>
          <ul class="check-list">
            <li>IRS-approved 501(c)(3) tax-exempt status</li>
            <li>New York State nonprofit incorporation</li>
            <li>Board of directors with independent members</li>
            <li>Corporate bylaws adopted</li>
            <li>Conflict of interest policy adopted</li>
            <li>Comprehensive business plan completed</li>
            <li>Compliance framework designed</li>
          </ul>
        </div>
      </div>
    </section>

    <section class="section alt">
      <div class="container">
        <h2>Our goals</h2>
        <div class="grid grid-2">
{card("path","Offer Support Brokerage","Our first priority. Help families who self-direct their OPWDD services plan, budget, and hire staff, across Saratoga County and the Capital Region.")}
{card("check","Become a Fiscal Intermediary","In the future, seek OPWDD approval as a Fiscal Intermediary, so families can self-direct with one trusted local partner handling payroll and budget tracking.")}
{card("home","Residential homes (on hold)","Community homes for adults with autism remain a long-term goal. That work is on hold while we focus on Support Brokerage.")}
{card("book","Educate and connect families","Publish clear, practical guides on adult services in New York, and connect families with the right local resources.")}
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <h2>Where we are</h2>
        <ol class="timeline">
          <li><strong>June 2026</strong> &mdash; Incorporated in New York State; board of directors established</li>
          <li><strong>July 2026</strong> &mdash; IRS 501(c)(3) determination received</li>
          <li><strong>Now</strong> &mdash; Working with OPWDD-authorized Support Brokers and matching families from our list</li>
          <li><strong>Next</strong> &mdash; Begin serving families on the waitlist once authorized</li>
        </ol>
      </div>
    </section>
''')

# ---------------- Services ----------------
page("services.html", "Residential services (on hold)",
 "Spectrum Arch Individual Residential Alternative (IRA) homes: 24/7 residential support, health and wellness, community integration, and person-centered planning for adults 21+.",
f'''    <section class="page-head">
      <div class="container">
        <h1>Residential homes: a long-term goal</h1>
        <p class="lead">Spectrum Arch was founded with the goal of opening Individual Residential Alternative (IRA) homes: community homes where adults with autism live together with trained staff support. That work is on hold for now while we focus on <a href="/support-brokerage.html">Support Brokerage</a>. This page describes the model we hope to offer in the future.</p>
      </div>
    </section>

    <section class="section alt">
      <div class="container">
        <h2>Who it would serve</h2>
        <div class="grid grid-3">
          <div class="card"><h3>Adults 21 and older</h3><p>People with autism spectrum disorder and related developmental disabilities who are eligible for OPWDD services.</p></div>
          <div class="card"><h3>5&ndash;8 residents per home</h3><p>Small homes, so every resident gets personal attention and a real sense of home.</p></div>
          <div class="card"><h3>24/7, all year</h3><p>Trained Direct Support Professionals on site at all times, including overnight.</p></div>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <h2>The model we plan to offer</h2>
        <div class="grid grid-2">
          <div class="card">
            <div class="icon">{ICON["home"]}</div>
            <h3>1. Residential support services</h3>
            <ul class="check-list">
              <li>Care and supervision 24 hours a day</li>
              <li>Help with daily living: cooking, household tasks, personal care, and money skills</li>
              <li>Positive behavioral support</li>
            </ul>
          </div>
          <div class="card">
            <div class="icon">{ICON["pulse"]}</div>
            <h3>2. Health and wellness support</h3>
            <ul class="check-list">
              <li>Coordination with doctors, specialists, and clinicians</li>
              <li>Medication management</li>
              <li>Preventive care and healthy routines</li>
            </ul>
          </div>
          <div class="card">
            <div class="icon">{ICON["people"]}</div>
            <h3>3. Community integration and employment</h3>
            <ul class="check-list">
              <li>Regular participation in community life</li>
              <li>Supported employment for residents who want to work</li>
              <li>Friendships, recreation, and local connections</li>
            </ul>
          </div>
          <div class="card">
            <div class="icon">{ICON["check"]}</div>
            <h3>4. Person-centered planning</h3>
            <ul class="check-list">
              <li>An individualized service plan for each resident</li>
              <li>Ongoing communication with families</li>
              <li>Quarterly reviews of goals and progress</li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container grid grid-2">
        <div>
          <h2>Why it matters</h2>
          <p>When young adults with autism turn 21, school services end. In the Capital District, residential openings are scarce and waits for OPWDD residential services commonly run 18 to 36 months, so many adults stay at home with aging parents.</p>
        </div>
{STATUS}
      </div>
    </section>
''')

# ---------------- Resources ----------------
def res(name, url, desc):
    return f'''        <div class="resource-item">
          <h3><a href="{url}" rel="noopener" target="_blank">{name}</a></h3>
          <p>{desc}</p>
        </div>'''

page("resources.html", "Resources",
 "Trusted resources for families of adults with autism and developmental disabilities in New York State.",
f'''    <section class="page-head">
      <div class="container">
        <h1>Trusted places to start</h1>
        <p class="lead">Planning for adult services takes time. These well-established organizations and public programs can help. Spectrum Arch is not affiliated with them. Links open in a new tab.</p>
        <p>Live in Albany, Saratoga, Schenectady, Rensselaer, or nearby? See our <a href="/capital-region-disability-resources.html">Capital Region resource guide</a> and the <a href="/opwdd-glossary.html">OPWDD glossary</a>.</p>
      </div>
    </section>

    <section class="section alt">
      <div class="container">
        <div class="callout callout-spaced">
          <p><strong>In an emergency, call 911.</strong> For a mental-health crisis, call or text <strong>988</strong> (Suicide &amp; Crisis Lifeline).</p>
        </div>

        <div class="resource-group">
          <h2>New York State services</h2>
{res("NYS Office for People With Developmental Disabilities (OPWDD)","https://opwdd.ny.gov","The state agency for services and supports for people with developmental disabilities, including residential services. Start here to check eligibility (the &ldquo;front door&rdquo;).")}
        </div>

        <div class="resource-group">
          <h2>Capital Region</h2>
{res("Center for Autism and Related Disabilities (CARD) at the University at Albany","https://www.albany.edu/autism","Training, consultation, and information for families and professionals in the region.")}
        </div>

        <div class="resource-group">
          <h2>National information and advocacy</h2>
{res("Autism Society of America","https://autismsociety.org","Information, a national helpline, and a network of local affiliates.")}
{res("Autistic Self Advocacy Network","https://autisticadvocacy.org","An organization run by and for autistic people, with plain-language guides on rights and self-advocacy.")}
{res("Center for Parent Information and Resources","https://www.parentcenterhub.org","Helps families find their state's Parent Training and Information Center, including help planning the transition from school to adult life.")}
        </div>
      </div>
    </section>
''')

# ---------------- Get involved ----------------
page("get-involved.html", "Get involved",
 "Support Spectrum Arch, Inc., a 501(c)(3) nonprofit helping Capital Region families self-direct their OPWDD services through Support Brokerage and free guides.",
f'''    <section class="page-head">
      <div class="container">
        <h1>Help us build the arch</h1>
        <p class="lead">Families who self-direct their OPWDD services shouldn't have to figure it out alone. Your time, skills, and gifts help us publish free guides, offer free consultations to families, and prepare to serve the families on our waitlist.</p>
      </div>
    </section>

    <section class="section alt">
      <div class="container grid grid-3">
{card("heart","Donate","Spectrum Arch, Inc. is a 501(c)(3) nonprofit (EIN " + EIN + "). Donations are tax-deductible to the extent allowed by law. Contact us to find out how to give.")}
{card("people","Support Brokers","Are you an OPWDD-authorized Support Broker, or working toward authorization, and want to serve Capital Region families? We would like to hear from you.")}
{card("path","Partner with us","Care Managers, Fiscal Intermediaries, schools, and community groups: help us connect self-directing families with the support they need.")}
      </div>
    </section>

    <section class="section">
      <div class="container">
        <h2>Ready to help?</h2>
        <p>Email or call us and tell us how you'd like to get involved. We'll reply with next steps.</p>
        <div class="btn-row">
          <a class="btn btn-primary" href="mailto:{EMAIL}?subject=Getting%20involved%20with%20Spectrum%20Arch">Email us</a>
          <a class="btn btn-ghost" href="tel:{TEL}">Call {PHONE}</a>
        </div>
      </div>
    </section>
''')

# ---------------- Contact ----------------
page("contact.html", "Contact",
 "Contact Spectrum Arch, Inc. in Clifton Park, NY about Support Brokerage, the waitlist, referrals, and partnerships.",
f'''    <section class="page-head">
      <div class="container">
        <h1>Get in touch</h1>
        <p class="lead">Families, Care Managers, Support Brokers, and partners are all welcome to reach out. Looking for Support Brokerage? <a href="/waitlist.html">Join the waitlist</a>.</p>
      </div>
    </section>

    <section class="section alt">
      <div class="container grid grid-3">
        <div class="card">
          <div class="icon">{ICON["chat"]}</div>
          <h3>Email</h3>
          <p><a href="mailto:{EMAIL}">{EMAIL}</a></p>
        </div>
        <div class="card">
          <div class="icon">{ICON["chat"]}</div>
          <h3>Phone</h3>
          <p><a href="tel:{TEL}">{PHONE}</a></p>
        </div>
        <div class="card">
          <div class="icon">{ICON["home"]}</div>
          <h3>Mailing address</h3>
          <p>Spectrum Arch, Inc.<br>29 Westbury Court<br>Clifton Park, NY 12065</p>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container grid grid-2">
        <div class="callout">
          <h3>Need a Support Broker?</h3>
          <p>Spectrum Arch works with OPWDD-authorized Support Brokers. <a href="/waitlist.html">Add your family to our list</a> and we'll contact you to talk through next steps.</p>
        </div>
        <div class="callout">
          <h3>Please protect your privacy</h3>
          <p>Don't email medical records, Medicaid numbers, or other ID numbers. A short description of what you need is enough to start, and we'll arrange a secure way to share details if needed.</p>
        </div>
      </div>
    </section>
''')


# ---------------- Waitlist ----------------
_WL_COUNTIES = ["Saratoga", "Albany", "Schenectady", "Rensselaer", "Warren", "Washington", "Fulton", "Montgomery", "Schoharie", "Columbia", "Greene"]
COUNTY_OPTS = "\n".join(f'              <option>{c} County</option>' for c in _WL_COUNTIES) + "\n              <option>Another New York county</option>\n              <option>Other / not sure</option>"
WAITLIST_FORM = f'''        <form id="waitlist-form" class="form" novalidate>
          <fieldset>
            <legend>About you</legend>
            <label for="wl-name">Your name <span class="req">(required)</span></label>
            <input id="wl-name" name="name" type="text" autocomplete="name" required>

            <label for="wl-email">Email <span class="req">(required)</span></label>
            <input id="wl-email" name="email" type="email" autocomplete="email" required>

            <label for="wl-phone">Phone</label>
            <input id="wl-phone" name="phone" type="tel" autocomplete="tel">

            <label for="wl-role">You are</label>
            <select id="wl-role" name="role">
              <option>A parent or family member</option>
              <option>The person who would receive services</option>
              <option>A Care Manager or other professional</option>
              <option>Other</option>
            </select>

            <label for="wl-county">County <span class="req">(required)</span></label>
            <select id="wl-county" name="county" required>
              <option value="">Choose one</option>
{COUNTY_OPTS}
            </select>
          </fieldset>

          <fieldset>
            <legend>Where things stand</legend>
            <label for="wl-age">Age of the person who would self-direct</label>
            <select id="wl-age" name="age">
              <option>Not sure / prefer not to say</option>
              <option>Under 18</option><option>18 to 21</option><option>22 to 30</option><option>31 or older</option>
            </select>

            <label for="wl-eligible">OPWDD eligibility</label>
            <select id="wl-eligible" name="eligibility">
              <option>Not sure</option>
              <option>Found eligible</option>
              <option>Applied, waiting for a decision</option>
              <option>Haven't applied yet</option>
            </select>

            <label for="wl-sd">Self-Direction</label>
            <select id="wl-sd" name="selfdirection">
              <option>Just learning about it</option>
              <option>Planning to request it</option>
              <option>Requested or approved, need a broker</option>
              <option>Already self-directing, looking for a new broker</option>
            </select>

            <label for="wl-when">When would you need a Support Broker?</label>
            <select id="wl-when" name="timing">
              <option>As soon as possible</option>
              <option>In the next 3 to 6 months</option>
              <option>Just planning ahead</option>
            </select>

            <label for="wl-contact">Best way to reach you</label>
            <select id="wl-contact" name="contactpref">
              <option>Email</option><option>Phone call</option><option>Text</option>
            </select>

            <label for="wl-lang">Preferred language</label>
            <select id="wl-lang" name="language">
              <option>English</option><option>Urdu</option><option>Hindi</option><option>Punjabi</option><option>Pashto</option><option>Other</option>
            </select>

            <label for="wl-notes">Anything else you'd like us to know?</label>
            <textarea id="wl-notes" name="notes" rows="4" maxlength="800"></textarea>
            <p class="hint">Please don't include medical records, diagnoses, or ID numbers. A short note is plenty.</p>
          </fieldset>

          <label class="checkbox"><input id="wl-consent" name="consent" type="checkbox" required> I agree that Spectrum Arch may contact me about Support Brokerage. I understand joining the list does not guarantee services.</label>

          <p id="wl-error" class="form-error" role="alert" hidden></p>
          <button class="btn btn-primary" type="submit">Join the waitlist</button>
          <p class="hint">Your answers go only to Spectrum Arch, through a Google Form. We use them to contact you about Support Brokerage.</p>
          <div id="wl-done" class="callout" hidden tabindex="-1">
            <h3>Thank you, you're on the waitlist.</h3>
            <p>We'll be in touch soon. If you have questions in the meantime, email <a href="mailto:{EMAIL}">{EMAIL}</a> or call <a href="tel:{TEL}">{PHONE}</a>.</p>
          </div>
        </form>
'''
page("waitlist.html", "Join the Support Brokerage waitlist",
 "Join Spectrum Arch's Support Brokerage waitlist for OPWDD Self-Direction in Saratoga, Albany, Schenectady, Rensselaer and the Capital Region. Free, no commitment.",
f'''    <section class="page-head">
      <div class="container narrow">
        <h1>Join the Support Brokerage waitlist</h1>
        <p class="lead">Tell us a little about your family. We'll contact you to talk through where you are in Self-Direction and match you with one of the OPWDD-authorized Support Brokers who work with Spectrum Arch. It's free, and joining doesn't commit you to anything.</p>
      </div>
    </section>

    <section class="section alt">
      <div class="container narrow">
{WAITLIST_FORM}      </div>
    </section>

    <section class="section" id="care-managers">
      <div class="container narrow">
        <h2>Care Managers: refer a family</h2>
        <p>With the family's permission, you can use the form above: choose "A Care Manager or other professional" and put the family's preferred contact details in the note. Or email us at <a href="mailto:{EMAIL}?subject=Support%20Brokerage%20referral">{EMAIL}</a>.</p>
        <h2>What happens next</h2>
        <ol class="steps">
          <li><h3>We confirm we got it</h3><p>We reply to let you know you're on the list.</p></li>
          <li><h3>We talk it through</h3><p>We call or email to learn where you are in the Self-Direction process and what you need. This conversation is free.</p></li>
          <li><h3>We match you with a broker</h3><p>When you're ready for a Support Broker, we introduce you to an OPWDD-authorized broker who works with Spectrum Arch, based on your county, needs, and language. If our brokers are fully booked, you stay on the list and we contact families in order.</p></li>
        </ol>
      </div>
    </section>
''', head_extra=WL_JS, full_title="Join the Support Brokerage Waitlist | Spectrum Arch")

# ---------------- 404 ----------------
page("404.html", "Page not found", "The page you were looking for could not be found.",
'''    <section class="section">
      <div class="container">
        <h1>We couldn't find that page</h1>
        <p class="lead">The link may be old or mistyped.</p>
        <div class="btn-row"><a class="btn btn-primary" href="/">Go to the home page</a></div>
      </div>
    </section>
''', noindex=True)

# ---------------- Support Brokerage (pillar) ----------------
page("support-brokerage.html", "Support Broker Services in Albany & the Capital Region, NY",
 "Support Broker services for OPWDD Self-Direction in Albany, Saratoga, Schenectady, Troy, and the Capital Region of New York. Learn how a Support Broker helps you plan, budget, and hire staff.",
f'''    <section class="page-head">
      <div class="container">
        <h1>Support Broker services in New York's Capital Region</h1>
        <p class="lead">Self-Direction puts people with developmental disabilities and their families in charge of their own supports. A Support Broker is your guide through it: planning, budgeting, hiring, and keeping everything running smoothly.</p>
        <div class="btn-row">
          <a class="btn btn-primary" href="/waitlist.html">Join the waitlist</a>
          <a class="btn btn-ghost" href="/self-direction-guide.html">Read the Self-Direction guide</a>
        </div>
      </div>
    </section>

    <section class="section alt">
      <div class="container grid grid-2">
        <div>
          <h2>What is a Support Broker?</h2>
          <p>In New York, people who are eligible for OPWDD services can choose <strong>Self-Direction</strong>. Instead of fitting into an agency's schedule, you decide which supports you need, who provides them, and when.</p>
          <p>A <strong>Support Broker</strong> helps you make that happen. Your broker works for you: helping you understand your options, turn your goals into a self-direction plan and budget, and put the people and services in place to carry it out.</p>
          <p>People who self-direct with <strong>Budget Authority</strong> work with a Support Broker to develop and manage their Self-Direction Budget. Support Brokers complete OPWDD training and must be authorized by OPWDD. Your Care Manager can tell you what applies to your situation.</p>
        </div>
{SB_STATUS}
      </div>
    </section>

    <section class="section">
      <div class="container">
        <h2>How a Support Broker helps</h2>
        <div class="grid grid-2">
{card("path","Learning your options","We explain how Self-Direction works in plain language, including employer authority and budget authority, so you can choose what fits your family.")}
{card("people","Building your Circle of Support","We help you bring together the people who know and care about you, and plan around your goals and routines.")}
{card("book","Creating your budget","We help turn your Life Plan goals into a self-direction budget, called your Personal Resource Account, and prepare it for approval.")}
{card("check","Hiring and managing staff","We help you recruit, interview, and hire staff, and set up payroll and paperwork with your Fiscal Intermediary.")}
{card("home","Finding services and supports","Community classes, respite, transportation, and other supports that match the plan you built.")}
{card("heart","Staying on track","Budget changes, staff turnover, annual renewals, and new goals: we help you adjust as life changes.")}
        </div>
        <p class="mt-2">See the <a href="/blog/support-broker-duties-responsibilities.html">full list of Support Broker duties</a> from OPWDD's Support Broker Agreement and checklist.</p>
      </div>
    </section>

    <section class="section alt">
      <div class="container grid grid-2">
        <div>
          <h2>Who Self-Direction is for</h2>
          <ul class="check-list">
            <li>People found eligible for OPWDD services and enrolled in the OPWDD Home and Community-Based Services (HCBS) Waiver</li>
            <li>Adults who want more control over their day, their staff, and their goals</li>
            <li>Young adults leaving school services at 21 who want a flexible, community-based plan</li>
            <li>Families who already know someone they trust to provide support and want to hire them directly</li>
          </ul>
        </div>
        <div>
          <h2>Why Spectrum Arch</h2>
          <ul class="check-list">
            <li><strong>Local.</strong> Based in Clifton Park and focused on Saratoga County and the Capital Region.</li>
            <li><strong>Autism-focused.</strong> Our work centers on adults with autism and developmental disabilities.</li>
            <li><strong>Looking ahead.</strong> We plan to seek OPWDD approval as a Fiscal Intermediary, so self-directing families can work with one local partner.</li>
            <li><strong>Person-centered.</strong> Your goals drive the plan, not an agency's schedule.</li>
          </ul>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <h2>Learn more</h2>
{SB_LINKS}
        <p class="mt-2">Serving families across <a href="/support-broker-capital-region.html">Saratoga, Albany, Schenectady, Rensselaer and seven more Capital Region counties</a>.</p>
      </div>
    </section>
''', head_extra=ld({
    "@context": "https://schema.org", "@type": "Service",
    "name": "Support Brokerage for OPWDD Self-Direction",
    "serviceType": "Support Brokerage",
    "description": "Support Broker services for people who self-direct their OPWDD services in New York's Capital Region.",
    "provider": {"@type": "NGO", "name": "Spectrum Arch, Inc.", "url": SITE + "/"},
    "areaServed": [{"@type": "AdministrativeArea", "name": c + ", NY"} for c, _ in COUNTIES],
    "url": SITE + "/support-brokerage.html"}) + ld(crumbs(("Home", ""), ("Support Brokerage", "support-brokerage.html"))),
 full_title="Support Broker in Albany & the Capital Region, NY | Spectrum Arch")

# ---------------- Self-Direction guide ----------------
STEPS = [
 ("Confirm OPWDD eligibility", "Apply through the OPWDD Front Door to be found eligible for OPWDD services. This usually needs records showing a developmental disability that began before age 22."),
 ("Enroll in Medicaid and the HCBS Waiver", "Self-Direction is available to people enrolled in Medicaid and the OPWDD Home and Community-Based Services (HCBS) Waiver."),
 ("Choose a Care Manager", "Pick a Care Coordination Organization (CCO). Your Care Manager writes your Life Plan and is your main contact with OPWDD."),
 ("Tell your Care Manager you want to self-direct", "Your Care Manager will help you request Self-Direction and connect you with OPWDD's Self-Direction information and training."),
 ("Choose a Support Broker and a Fiscal Intermediary", "If you self-direct with Budget Authority, your Support Broker helps you plan and build your budget. Your Fiscal Intermediary (FI) handles payroll, pays approved expenses, and tracks your budget."),
 ("Build your Circle of Support and your plan", "With your broker, bring together people who know you well, set goals, and decide which supports and staff you need."),
 ("Develop and submit your budget", "Your broker helps you turn the plan into a self-direction budget (your Personal Resource Account) and submit it for approval."),
 ("Hire staff and start services", "Once your budget is approved, you hire staff through your FI and your services begin. Your broker helps you adjust as needs change."),
]
steps_html = "\n".join(f'          <li><h3>{h}</h3><p>{p}</p></li>' for h, p in STEPS)
GLOSSARY = [
 ("OPWDD", "The New York State Office for People With Developmental Disabilities, which oversees services for people with developmental disabilities."),
 ("Front Door", "OPWDD's process for applying for eligibility and learning about service options."),
 ("HCBS Waiver", "Home and Community-Based Services Waiver: the Medicaid program that pays for most OPWDD community services, including Self-Direction."),
 ("Care Manager / CCO", "Your Care Manager works for a Care Coordination Organization and writes and updates your Life Plan."),
 ("Life Plan", "Your person-centered plan describing your goals and the services that support them."),
 ("Personal Resource Account (PRA)", "The self-direction budget available to you, based on your assessed needs."),
 ("Fiscal Intermediary (FI)", "The organization that processes payroll for your self-hired staff and pays for approved goods and services."),
 ("Employer authority", "You recruit, hire, train, schedule, and supervise your own staff."),
 ("Budget authority", "You decide how your approved budget is spent on supports and services."),
 ("Circle of Support", "Family, friends, and others who help you plan and make decisions."),
]
gloss_html = "\n".join(f'            <dt>{t}</dt><dd>{d}</dd>' for t, d in GLOSSARY)

page("self-direction-guide.html", "OPWDD Self-Direction in New York: Step-by-Step Guide",
 "A plain-language, step-by-step guide to OPWDD Self-Direction in New York: eligibility, the HCBS Waiver, Care Managers, Support Brokers, Fiscal Intermediaries, budgets, and hiring staff.",
f'''    <section class="page-head">
      <div class="container">
        <h1>OPWDD Self-Direction in New York: a step-by-step guide</h1>
        <p class="lead">Self-Direction can feel complicated at first. Here is the whole path in eight steps, plus the terms you will hear along the way.</p>
      </div>
    </section>

    <section class="section alt">
      <div class="container">
        <h2>The eight steps</h2>
        <ol class="steps">
{steps_html}
        </ol>
        <p class="mt-2">Timing varies. Eligibility, waiver enrollment, and budget approval each take time, so it helps to start early, ideally well before school services end at 21.</p>
      </div>
    </section>

    <section class="section">
      <div class="container grid grid-2">
        <div>
          <h2>Terms you will hear</h2>
          <dl class="glossary">
{gloss_html}
          </dl>
        </div>
        <div>
          <div class="card">
            <h3>Official information</h3>
            <p>Program rules change. For the latest details, see OPWDD's <a href="https://opwdd.ny.gov/providers/self-direction-providers" rel="noopener" target="_blank">Self-Direction information</a> and <a href="https://opwdd.ny.gov/support-broker-authorization-faq" rel="noopener" target="_blank">Support Broker FAQ</a>, or ask your Care Manager.</p>
          </div>
        </div>
      </div>
    </section>

    <section class="section alt">
      <div class="container">
        <p>Next: read what a <a href="/support-brokerage.html">Support Broker does</a>, or see <a href="/support-broker-faq.html">common questions</a> about cost and timing.</p>
      </div>
    </section>
''', head_extra=ld({
    "@context": "https://schema.org", "@type": "HowTo",
    "name": "How to start OPWDD Self-Direction in New York",
    "step": [{"@type": "HowToStep", "position": i + 1, "name": h, "text": p} for i, (h, p) in enumerate(STEPS)]})
  + ld(crumbs(("Home", ""), ("Support Brokerage", "support-brokerage.html"), ("Self-Direction guide", "self-direction-guide.html"))),
 full_title="OPWDD Self-Direction Guide for New York | Spectrum Arch")

# ---------------- FAQ ----------------
FAQ = [
 ("what-does-a-support-broker-do", "What does a Support Broker do?",
  "A Support Broker helps people who self-direct their OPWDD services with Budget Authority. That includes explaining your options, building your Circle of Support, turning your goals into a self-direction budget, helping you hire and manage staff with your Fiscal Intermediary, and adjusting your plan as your needs change."),
 ("support-broker-vs-care-manager", "How is a Support Broker different from a Care Manager?",
  "Your Care Manager, from a Care Coordination Organization, writes your Life Plan and coordinates all of your services. Your Support Broker focuses on Self-Direction: designing your self-direction budget and helping you run it day to day. The two work together."),
 ("how-much-does-it-cost", "Do families pay for Support Brokerage?",
  "Support Brokerage is an OPWDD waiver service funded through Medicaid, so families do not usually pay out of pocket. Brokerage during the start-up phase is funded separately and does not count against your Personal Resource Account. After that, ongoing brokerage is paid from your Self-Direction Budget, and you and your Circle of Support decide how much of the budget to use for it. Your Care Manager can confirm the details for your situation."),
 ("who-is-eligible", "Who can self-direct?",
  "People who are eligible for OPWDD services and enrolled in Medicaid and the OPWDD HCBS Waiver can choose Self-Direction. A parent, guardian, or other trusted person can help direct services when needed."),
 ("how-do-i-get-started", "How do I get started with Self-Direction?",
  "Start with your Care Manager. Tell them you want to self-direct, and they will help you request it and connect you with OPWDD's Self-Direction information. Our step-by-step guide walks through the whole process."),
 ("how-long-does-it-take", "How long does it take?",
  "It varies. Eligibility, waiver enrollment, and budget approval can each take weeks to months. Starting early, especially before school services end at age 21, makes a big difference."),
 ("can-i-hire-family", "Can I hire someone I already know as staff?",
  "Often, yes. With Employer Authority you recruit and hire your own staff, and many people hire someone they already know, including some relatives. There are limits: a parent or legal guardian of an adult generally cannot be paid to provide services, except in extraordinary circumstances approved by OPWDD, and a Live-in Caregiver cannot be related to the person by blood or marriage. Your Support Broker or Care Manager can explain what applies to you."),
 ("can-i-change-broker", "Can I change Support Brokers?",
  "Yes. You choose your Support Broker, and you can change if the fit is not right. Your Care Manager can help with the switch."),
 ("which-areas", "Which areas does Spectrum Arch serve?",
  "We are based in Clifton Park and plan to meet families in person across Saratoga, Albany, Schenectady, Rensselaer, Warren, Washington, Fulton, Montgomery, Schoharie, Columbia, and Greene counties. Families elsewhere in New York are welcome to contact us."),
 ("are-you-accepting-clients", "Is Spectrum Arch accepting Support Brokerage clients now?",
  "Yes. Spectrum Arch works with OPWDD-authorized Support Brokers who serve families through our organization. Families and Care Managers can join our list or contact us, and we'll talk through where you are and match you with a broker as availability allows."),
]
faq_html = "\n".join(f'''          <details class="faq" id="{i}">
            <summary>{q}</summary>
            <p>{a}</p>
          </details>''' for i, q, a in FAQ)

page("support-broker-faq.html", "Support Broker & Self-Direction FAQ",
 "Answers to common questions about Support Brokers and OPWDD Self-Direction in New York: what a broker does, cost, eligibility, timing, hiring staff, and changing brokers.",
f'''    <section class="page-head">
      <div class="container">
        <h1>Support Broker and Self-Direction FAQ</h1>
        <p class="lead">Straight answers to the questions families ask most. Select a question to see the answer.</p>
      </div>
    </section>

    <section class="section alt">
      <div class="container">
        <div class="faq-list">
{faq_html}
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div>
          <h2>Still have a question?</h2>
          <p>Get in touch and we will do our best to help, even if the answer is another organization.</p>
          <div class="btn-row"><a class="btn btn-primary" href="/contact.html">Contact us</a></div>
        </div>
      </div>
    </section>
''', head_extra=ld({
    "@context": "https://schema.org", "@type": "FAQPage",
    "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for _, q, a in FAQ]})
  + ld(crumbs(("Home", ""), ("Support Brokerage", "support-brokerage.html"), ("FAQ", "support-broker-faq.html"))),
 full_title="Support Broker & Self-Direction FAQ (NY) | Spectrum Arch")

# ---------------- Areas served ----------------
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from counties import NY_COUNTIES, REGION_NAMES, PRIMARY, TOWNS

_order = ["Saratoga", "Albany", "Schenectady", "Rensselaer", "Warren", "Washington", "Fulton", "Montgomery", "Schoharie", "Columbia", "Greene"]
county_html = "\n".join(f"""          <div class="card">
            <h3>{c} County</h3>
            <p>Including {TOWNS[c]}.</p>
          </div>""" for c in _order)
_region_rows = []
for r in sorted(REGION_NAMES):
    name = REGION_NAMES[r].split(": ", 1)[1]
    offices = ", ".join(dict.fromkeys(o for _, _, rr, o in NY_COUNTIES if rr == r))
    n = sum(1 for _, _, rr, _ in NY_COUNTIES if rr == r)
    _region_rows.append(f"<tr><td>Region {r}</td><td>{name}</td><td>{n}</td><td>{offices}</td></tr>")
region_rows = "\n            ".join(_region_rows)

page("support-broker-capital-region.html", "Areas we serve",
 "Where Spectrum Arch plans to provide Support Brokerage for OPWDD Self-Direction: Saratoga, Albany, Schenectady, Rensselaer and seven more Capital Region counties, and what families elsewhere in New York can do.",
f'''    <section class="page-head">
      <div class="container">
        <h1>Areas we serve</h1>
        <p class="lead">Spectrum Arch is based in Clifton Park, in Saratoga County. We plan to meet families in person across eleven Capital Region counties, and we're glad to talk with any New York family about Self-Direction.</p>
      </div>
    </section>

    <section class="section alt">
      <div class="container">
        <h2>Our in-person service area</h2>
        <p>These are the counties we can reach comfortably from Clifton Park for home visits, planning meetings, and the in-person meetings OPWDD expects. All of them are in OPWDD's Region 3.</p>
        <div class="grid grid-2">
{county_html}
        </div>
        <p class="mt-2">Don't see your town? <a href="/contact.html">Contact us</a>. If we can't help, we'll point you to someone who can.</p>
      </div>
    </section>

    <section class="section">
      <div class="container narrow">
        <h2>Can a Support Broker work outside their county?</h2>
        <p>Yes. OPWDD authorizes Support Brokers to work anywhere in New York State, not county by county. When brokers apply, they choose the regions and counties they're willing to serve, and that authorization is renewed every year.</p>
        <p>What limits distance is the meetings. OPWDD requires the Support Broker and the person to meet in person, unless a virtual meeting has been approved ahead of time and written into the person's Life Plan. A good broker also visits, gets to know the household, and knows local staff, programs, and respite options. That's hard to do from three hours away, which is why we focus on the Capital Region.</p>

        <h2>Live somewhere else in New York?</h2>
        <p>Every part of the state is covered by one of OPWDD's five regions, each with its own regional office and Front Door, the starting point for eligibility and services:</p>
        <div class="table-wrap">
          <table>
            <thead><tr><th>Region</th><th>Area</th><th>Counties</th><th>Regional offices</th></tr></thead>
            <tbody>
            {region_rows}
            </tbody>
          </table>
        </div>
        <p>To reach the Front Door in your area, use <a href="https://opwdd.ny.gov/contact-us" rel="noopener" target="_blank">OPWDD's contact page</a>. In the Capital District, the Front Door number is <a href="tel:+15183880398">518-388-0398</a>.</p>
        <p>You're still welcome to <a href="/contact.html">contact us</a>. We're happy to talk with families anywhere in New York and will tell you honestly whether we can serve you, or help you think about finding a Support Broker closer to home. Our <a href="/choosing-a-support-broker.html">guide to choosing a Support Broker</a> lists the questions to ask.</p>
      </div>
    </section>

    <section class="section alt">
      <div class="container narrow">
        <h2>Where we are now</h2>
        <p>Spectrum Arch works with OPWDD-authorized Support Brokers who serve families in the counties above. <a href="/waitlist.html">Join our list</a> and we'll contact you to talk through next steps and match you with a broker.</p>
      </div>
    </section>
''', head_extra=ld(crumbs(("Home", ""), ("Support Brokerage", "support-brokerage.html"), ("Areas we serve", "support-broker-capital-region.html"))),
 full_title="Areas We Serve: Support Brokers in Saratoga, Albany & the Capital Region | Spectrum Arch")

# =====================================================================
# Policies
# =====================================================================
if TRACKING:
    PRIVACY_ANALYTICS = """        <p>Very little. This website shows no advertising. We use Google Analytics and Google Ads conversion tracking to understand how people find us and whether our Google Ad Grants ads help families reach us. These Google tools set cookies and record things like the pages you visit, the general area you browse from, and the type of device you use. They also note when someone joins the waitlist or clicks our email address or phone number. When you join the waitlist, the Google Ads tag also sends Google a scrambled (hashed) copy of the email address you entered, so Google can tell whether our ads led to sign-ups. It does not send your name, phone number, or any of your other answers.</p>
        <p>You can block these cookies in your browser settings, or install Google's <a href="https://tools.google.com/dlpage/gaoptout">Analytics opt-out add-on</a>. The rest of the site works the same without them.</p>"""
else:
    PRIVACY_ANALYTICS = """        <p>Very little. This website has no advertising, no analytics or tracking scripts, and it does not set cookies.</p>"""

page("privacy.html", "Privacy policy",
 ("How spectrumarch.org handles information: what Google Analytics records, what the waitlist form does, and what we do with emails and calls you send us." if TRACKING else "How spectrumarch.org handles information: no cookies, no tracking, no forms. What we do with emails and phone calls you send us."),
f'''    <section class="page-head">
      <div class="container">
        <h1>Privacy policy</h1>
        <p class="lead">Last updated December 5, 2026.</p>
      </div>
    </section>

    <section class="section alt">
      <div class="container">
        <h2>What this website collects</h2>
{PRIVACY_ANALYTICS}
        <p>When you join the waitlist, the answers you type are sent to a Google Form that only Spectrum Arch can see. Google stores them for us under its own privacy policy. We use them only to contact you about Support Brokerage, and you can ask us to delete them at any time by emailing {EMAIL}.</p>
        <p>Like almost every website, our hosting provider, Microsoft Azure, keeps standard technical logs (such as IP address, browser type, and the pages requested) to keep the site running and secure. We do not use these logs to identify visitors.</p>

        <h2>When you contact us</h2>
        <p>If you email or call us, we use what you share only to respond to you and, if you ask, to add you to our waitlist. We do not sell, rent, or trade your information.</p>
        <p>Please do not send medical records, Medicaid numbers, or other ID numbers by email. If we need sensitive details, we will arrange a secure way to share them.</p>

        <h2>Links to other websites</h2>
        <p>We link to other organizations, such as OPWDD, for your convenience. Their privacy practices are their own.</p>

        <h2>Children</h2>
        <p>This website is intended for adults. We do not knowingly collect information from children.</p>

        <h2>Questions</h2>
        <p>Contact us at <a href="mailto:{EMAIL}">{EMAIL}</a> or <a href="tel:{TEL}">{PHONE}</a>, or write to Spectrum Arch, Inc., 29 Westbury Court, Clifton Park, NY 12065.</p>
      </div>
    </section>
''')

page("accessibility.html", "Accessibility",
 "Spectrum Arch's commitment to an accessible, low-sensory website, and how to tell us about a barrier.",
f'''    <section class="page-head">
      <div class="container">
        <h1>Accessibility statement</h1>
        <p class="lead">Our website should work for everyone, including the people we exist to serve.</p>
      </div>
    </section>

    <section class="section alt">
      <div class="container">
        <h2>What we do</h2>
        <ul class="check-list">
          <li>We aim to meet the Web Content Accessibility Guidelines (WCAG) 2.1, level AA.</li>
          <li>Pages work with a keyboard alone, and a "Skip to main content" link appears on the first Tab press.</li>
          <li>Text has strong contrast, and the site follows your device's light or dark mode.</li>
          <li>No flashing, auto-playing video, or pop-ups. If your device is set to reduce motion, we turn animation off.</li>
          <li>Plain language wherever we can, with terms explained the first time they appear.</li>
        </ul>

        <h2>Found a barrier?</h2>
        <p>Tell us what page you were on and what happened. Email <a href="mailto:{EMAIL}">{EMAIL}</a> or call <a href="tel:{TEL}">{PHONE}</a>. We will reply and work to fix it.</p>
      </div>
    </section>
''')

# =====================================================================
# Blog
# Each post is a file in content/blog/<slug>.html:
#   <!--
#   title: ...
#   description: ...        (one or two sentences, shown in search results)
#   date: YYYY-MM-DD
#   author: ...
#   author_title: ...
#   tags: Tag one, Tag two
#   status: published       (anything else = draft, not built)
#   -->
#   <p>Body HTML...</p>
# =====================================================================



PUBLISHED_SLUGS = {p["slug"] for p in POSTS}
FAQ_RE = re.compile(r'<details class="faq"><summary>(.*?)</summary><p>(.*?)</p></details>', re.S)
def faq_ld(body):
    """FAQPage structured data for posts that contain <details class="faq"> questions."""
    qs = FAQ_RE.findall(body)
    if not qs:
        return ""
    strip = lambda s: htmlmod.unescape(re.sub(r"<[^>]+>", "", s)).strip()
    return ld({"@context": "https://schema.org", "@type": "FAQPage",
               "mainEntity": [{"@type": "Question", "name": strip(q),
                               "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in qs]})

def unlink_future_posts(html):
    """Links to scheduled (not yet published) posts become plain text until the post goes live."""
    def fix(m):
        return m.group(0) if m.group(1) in PUBLISHED_SLUGS else m.group(2)
    return re.sub(r'<a href="/blog/([a-z0-9-]+)(?:\.html)?">(.*?)</a>', fix, html)

def nice_date(d):
    dt = datetime.date.fromisoformat(d)
    return f"{dt.strftime('%B')} {dt.day}, {dt.year}"

def words(p):
    return len(re.sub(r"<[^>]+>", " ", re.sub(r"<style\b.*?</style>", " ", p["body"], flags=re.S)).split())

def author_box(p):
    if p["author"] != "Asad M. Butt":
        return ""
    return '''        <aside class="author-box" aria-label="About the author">
          <img src="/assets/img/asad-butt.jpg" alt="" width="72" height="72" loading="lazy">
          <div>
            <p class="author-name">Asad M. Butt</p>
            <p>President and founder of Spectrum Arch, and an advocate for Capital Region families raising children on the autism spectrum. <a href="/about.html#founder">More about Asad</a></p>
          </div>
        </aside>
'''


# Blog categories: slug -> (name, one-line description). Colors live in site.css (.cat-<slug>).
def cat_of(p): return p.get("category", "family")
def cat_badge(p, link=True):
    c = cat_of(p); name = CATEGORIES[c][0]
    return (f'<a class="cat-badge cat-{c}" href="/blog/topics/{c}.html">{name}</a>' if link
            else f'<span class="cat-badge cat-{c}">{name}</span>')
def post_card(p, featured=False):
    minutes = max(1, round(words(p) / 220))
    cls = "post-card featured" if featured else "post-card"
    return f'''          <article class="{cls} cat-{cat_of(p)}">
            <div class="post-card-top">{cat_badge(p)}<span class="post-meta"><time datetime="{p["date"]}">{nice_date(p["date"])}</time> &middot; {minutes} min read</span></div>
            <h2><a href="/blog/{p["slug"]}.html">{p["title"]}</a></h2>
            <p>{p["description"]}</p>
          </article>'''
def topic_chips(active=None):
    chips = [f'<a class="chip{" active" if active is None else ""}" href="/blog.html">All topics</a>']
    for c, (name, _) in CATEGORIES.items():
        n = sum(1 for p in POSTS if cat_of(p) == c)
        if n:
            chips.append(f'<a class="chip cat-{c}{" active" if active == c else ""}" href="/blog/topics/{c}.html">{name} <span>{n}</span></a>')
    return '<nav class="chips" aria-label="Blog topics">' + "".join(chips) + '</nav>'

for i, p in enumerate(POSTS):
    older = POSTS[i + 1] if i + 1 < len(POSTS) else None
    newer = POSTS[i - 1] if i > 0 else None
    pager = ""
    if newer or older:
        pager = '        <nav class="post-pager" aria-label="More posts">\n'
        if older:
            pager += f'          <a href="/blog/{older["slug"]}.html"><span>Older</span>{older["title"]}</a>\n'
        if newer:
            pager += f'          <a class="newer" href="/blog/{newer["slug"]}.html"><span>Newer</span>{newer["title"]}</a>\n'
        pager += '        </nav>\n'
    minutes = max(1, round(words(p) / 220))
    tags = "".join(f'<span class="tag">{t}</span>' for t in p["tags"])
    same = [q for q in POSTS if cat_of(q) == cat_of(p) and q["slug"] != p["slug"]][:3]
    related = ""
    if same:
        related = (f'        <section class="related-posts" aria-label="More in {CATEGORIES[cat_of(p)][0]}">\n'
                   f'          <h2>More in {CATEGORIES[cat_of(p)][0]}</h2>\n          <div class="post-grid">\n'
                   + "\n".join(post_card(q) for q in same) + '\n          </div>\n        </section>\n')
    page(f"blog/{p['slug']}.html", p["title"], p["description"],
f'''    <article class="section post">
      <div class="container narrow">
        <p class="post-kicker"><a href="/blog.html">Blog</a> <span aria-hidden="true">/</span> {cat_badge(p)}</p>
        <h1>{p["title"]}</h1>
        <p class="post-meta">By {p["author"]}, {p["author_title"]} &middot; <time datetime="{p["date"]}">{nice_date(p["date"])}</time> &middot; {minutes} min read</p>
        <div class="tags">{tags}</div>
        <div class="post-body">
{unlink_future_posts(p["body"])}
        </div>
{author_box(p)}        <div class="callout post-cta">
          <p><strong>Questions about your family's situation?</strong> <a href="/contact.html">Get in touch</a>. We are happy to talk it through, even if the right answer is another organization.</p>
        </div>
{related}{pager}      </div>
    </article>
''', head_extra=ld({
        "@context": "https://schema.org", "@type": "BlogPosting",
        "headline": p["title"], "description": p["description"],
        "datePublished": p["date"], "dateModified": p.get("updated", p["date"]),
        "author": {"@type": "Person", "name": p["author"], "jobTitle": p["author_title"]},
        "publisher": {"@type": "NGO", "name": "Spectrum Arch, Inc.", "logo": {"@type": "ImageObject", "url": SITE + "/assets/icons/icon-512.png"}},
        "mainEntityOfPage": SITE + f"/blog/{p['slug']}.html",
        **({"image": SITE + p["image"]} if p.get("image") else {}),
        "keywords": ", ".join(p["tags"])})
      + faq_ld(p["body"])
      + ld(crumbs(("Home", ""), ("Blog", "blog.html"), (CATEGORIES[cat_of(p)][0], f"blog/topics/{cat_of(p)}.html"), (p["title"], f"blog/{p['slug']}.html"))),
     full_title=f'{p["title"]} | Spectrum Arch', og_image=(SITE + p["image"]) if p.get("image") else None)

featured = POSTS[0] if POSTS else None
rest = POSTS[1:]
page("blog.html", "Blog",
 "Plain-language guides for New York families of children and adults with disabilities: Early Intervention, IEPs, OPWDD services, Self-Direction, SSI and Medicaid, ABLE accounts, safety, and planning ahead.",
f'''    <section class="blog-hero">
      <div class="container">
        <h1>Guides for families</h1>
        <p class="lead">Plain-language answers for New York families of children and adults with disabilities: school, services, benefits, safety, and planning ahead. Checked against official sources.</p>
        {topic_chips()}
      </div>
    </section>

    <section class="section">
      <div class="container">
        <h2 class="visually-hidden">Latest posts</h2>
        <div class="post-grid">
{post_card(featured, True) if featured else ""}
{chr(10).join(post_card(p) for p in rest)}
        </div>
      </div>
    </section>
''', head_extra=ld(crumbs(("Home", ""), ("Blog", "blog.html"))), full_title="Blog: Guides for Special Needs Families in New York | Spectrum Arch")

TOPIC_PAGES = []
for c, (name, blurb) in CATEGORIES.items():
    posts = [p for p in POSTS if cat_of(p) == c]
    if not posts:
        continue
    TOPIC_PAGES.append(f"blog/topics/{c}.html")
    page(f"blog/topics/{c}.html", name,
     f"{name}: {blurb} Plain-language guides for New York families from Spectrum Arch.",
f'''    <section class="blog-hero cat-{c}">
      <div class="container">
        <p class="post-kicker"><a href="/blog.html">Blog</a> <span aria-hidden="true">/</span> Topic</p>
        <h1>{name}</h1>
        <p class="lead">{blurb}</p>
        {topic_chips(c)}
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="post-grid">
{chr(10).join(post_card(p) for p in posts)}
        </div>
      </div>
    </section>
''', head_extra=ld(crumbs(("Home", ""), ("Blog", "blog.html"), (name, f"blog/topics/{c}.html"))),
     full_title=f"{name} | Spectrum Arch Blog")

# =====================================================================
# Guide pages (Support Brokerage and Self-Direction reference pages)
# Each is content/pages/<slug>.html with a header block:
#   title, description, lead, group (Support Brokerage | Self-Direction),
#   updated (YYYY-MM-DD), optional full_title
# =====================================================================
GUIDE_DIR = os.path.join(OUT, "content", "pages")
GUIDE_SLUGS = []
def read_meta(path):
    raw = open(path, encoding="utf-8").read()
    m = re.match(r"\s*<!--(.*?)-->\s*(.*)", raw, re.S)
    meta = {}
    for line in m.group(1).strip().splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip()
    meta["body"] = m.group(2).strip()
    meta["slug"] = os.path.splitext(os.path.basename(path))[0]
    return meta

for gp in sorted(glob.glob(os.path.join(GUIDE_DIR, "*.html"))):
    g = read_meta(gp)
    fname = g["slug"] + ".html"
    GUIDE_SLUGS.append(fname)
    group = dict((h, t) for h, t in NAV if isinstance(t, list)).get(g["group"], [])
    related = "\n".join(f'            <li><a href="/{u}">{lbl}</a></li>' for u, lbl in group if u != fname)
    page(fname, g["title"], g["description"],
f'''    <section class="page-head">
      <div class="container narrow">
        <p class="eyebrow">{g["group"]}</p>
        <h1>{g["title"]}</h1>
        <p class="lead">{g["lead"]}</p>
        <p class="post-meta">Last reviewed {nice_date(g["updated"])}</p>
      </div>
    </section>

    <section class="section alt">
      <div class="container narrow post-body">
{unlink_future_posts(g["body"])}
      </div>
    </section>

    <section class="section">
      <div class="container narrow">
        <div class="callout">
          <h2>Looking for a Support Broker in the Capital Region?</h2>
          <p>Spectrum Arch connects families across Saratoga, Albany, Schenectady, Rensselaer and the surrounding counties with OPWDD-authorized Support Brokers. <a href="/waitlist.html">Join our list</a> and we'll contact you to talk through next steps.</p>
        </div>
        <h2 class="mt-2">More in {g["group"]}</h2>
        <ul class="related">
{related}
        </ul>
      </div>
    </section>
''', head_extra=ld({"@context": "https://schema.org", "@type": "Article", "headline": g["title"], "description": g["description"],
                    "dateModified": g["updated"], "author": {"@type": "Organization", "name": "Spectrum Arch, Inc."},
                    "publisher": {"@type": "NGO", "name": "Spectrum Arch, Inc."}, "mainEntityOfPage": SITE + "/" + fname})
      + ld(crumbs(("Home", ""), (g["group"], "support-brokerage.html" if g["group"] == "Support Brokerage" else "self-direction-guide.html"), (g["title"], fname))),
     full_title=g.get("full_title") or f'{g["title"]} | Spectrum Arch')


AREA_PAGES = []

# =====================================================================
# Ad Grants landing pages (noindex; not in nav or sitemap)
# =====================================================================

page("find-a-support-broker.html", "Find an OPWDD Support Broker",
 "Spectrum Arch connects families in Saratoga, Albany, Schenectady, Rensselaer and the Capital Region with OPWDD-authorized Support Brokers. Join our list and we'll call you.",
f'''    <section class="page-head">
      <div class="container narrow">
        <span class="eyebrow">Capital Region nonprofit &middot; 501(c)(3)</span>
        <h1>Find an OPWDD Support Broker in the Capital Region</h1>
        <p class="lead">Spectrum Arch connects families in Saratoga, Albany, Schenectady, Rensselaer and seven more counties with OPWDD-authorized Support Brokers who work with our nonprofit. Tell us about your family, and we'll call you to talk it through.</p>
        <div class="btn-row">
          <a class="btn btn-primary" href="#join">Join our list</a>
          <a class="btn btn-ghost" href="tel:{TEL}">Call {PHONE}</a>
        </div>
      </div>
    </section>

    <section class="section alt">
      <div class="container grid grid-3">
        <div class="card"><h2 class="h3">OPWDD-authorized brokers</h2><p>Every broker we match you with is authorized by OPWDD and works with Spectrum Arch.</p></div>
        <div class="card"><h2 class="h3">Local to you</h2><p>We serve <a href="/support-broker-capital-region.html">11 Capital Region counties</a>, close enough to meet in person, as OPWDD expects.</p></div>
        <div class="card"><h2 class="h3">Free to talk</h2><p>The first conversation is free. Support Brokerage itself is an OPWDD waiver service, so families don't usually pay out of pocket.</p></div>
      </div>
    </section>

    <section class="section">
      <div class="container narrow">
        <h2>What a Support Broker does</h2>
        <p>If you self-direct your OPWDD services with Budget Authority, you work with a Support Broker. Your broker:</p>
        <ul class="check-list">
          <li>Explains your Self-Direction options in plain language</li>
          <li>Brings together your Circle of Support: the people who know you best</li>
          <li>Turns the goals in your Life Plan into a budget and gets it submitted for approval</li>
          <li>Helps you find and hire staff through your Fiscal Intermediary</li>
          <li>Adjusts the plan as needs change and keeps you ready for annual renewals</li>
        </ul>
        <p>More detail: <a href="/support-brokerage.html">how Support Brokerage works</a>.</p>

        <h2>How it works with Spectrum Arch</h2>
        <ol class="steps">
          <li><h3>Join our list</h3><p>It takes about two minutes. We don't ask for diagnoses or medical details.</p></li>
          <li><h3>We talk it through</h3><p>A free call or email about where you are: eligibility, waiver enrollment, your Care Manager, and what you need.</p></li>
          <li><h3>We match you with a broker</h3><p>We introduce you to an OPWDD-authorized broker who works with Spectrum Arch, based on your county, needs, and language.</p></li>
          <li><h3>Your broker gets started</h3><p>Your broker helps build your Circle of Support, plan, and first budget. Brokerage during this start-up phase is funded separately and doesn't come out of your budget.</p></li>
        </ol>

        <h2>Is this right for your family?</h2>
        <ul class="check-list">
          <li>The person has been found eligible for OPWDD services, or you've applied</li>
          <li>You're enrolled in the HCBS Waiver, or working on it</li>
          <li>You want to self-direct, or you already do and want a new broker</li>
          <li>You live in Saratoga, Albany, Schenectady, Rensselaer, Warren, Washington, Fulton, Montgomery, Schoharie, Columbia, or Greene County</li>
        </ul>
        <p>Not sure where you stand? That's what the free conversation is for. Families elsewhere in New York are welcome to ask too.</p>
      </div>
    </section>

    <section class="section alt" id="join">
      <div class="container narrow">
        <h2>Join our list</h2>
        <p>Tell us a little about your family. We'll contact you to talk through next steps and match you with a broker when you're ready. If our brokers are fully booked, we contact families in the order they joined.</p>
{WAITLIST_FORM}      </div>
    </section>

    <section class="section">
      <div class="container narrow">
        <h2>Questions families ask</h2>
        <div class="faq-list">
          <details class="faq"><summary>Do families pay for Support Brokerage?</summary><p>Usually not out of pocket. Support Brokerage is an OPWDD waiver service funded through Medicaid. Start-up brokerage is funded separately; after that, brokerage is paid from your Self-Direction budget. See <a href="/support-broker-faq.html">the full FAQ</a>.</p></details>
          <details class="faq"><summary>Do we need OPWDD eligibility first?</summary><p>Self-Direction starts after the person is found eligible for OPWDD services and enrolled in the HCBS Waiver. If you're still applying, join anyway and we'll talk through the steps. Our <a href="/opwdd-eligibility-requirements.html">eligibility guide</a> explains what OPWDD looks at.</p></details>
          <details class="faq"><summary>Can we change brokers later?</summary><p>Yes. You choose your Support Broker, and you can change if the fit isn't right.</p></details>
          <details class="faq"><summary>Who is Spectrum Arch?</summary><p>A 501(c)(3) nonprofit in Clifton Park (EIN {EIN}), led by a volunteer board. <a href="/about.html">Meet our board and read our story</a>.</p></details>
        </div>
      </div>
    </section>
''', head_extra=WL_JS, noindex=True,
 full_title="Find an OPWDD Support Broker in Saratoga, Albany & the Capital Region | Spectrum Arch")

page("self-direction-help.html", "OPWDD Self-Direction help",
 "Plain-language help with OPWDD Self-Direction for New York families: the steps, the terms, and free help from a Capital Region nonprofit.",
f'''    <section class="page-head">
      <div class="container narrow">
        <span class="eyebrow">Free help from a Capital Region nonprofit</span>
        <h1>OPWDD Self-Direction help for New York families</h1>
        <p class="lead">Self-Direction lets a person with a developmental disability choose their own supports, staff, and schedule. Here is how it works in plain language, and how Spectrum Arch can help, at no cost to talk.</p>
        <div class="btn-row">
          <a class="btn btn-primary" href="#join">Get free help</a>
          <a class="btn btn-ghost" href="/self-direction-guide.html">Read the full guide</a>
        </div>
      </div>
    </section>

    <section class="section alt">
      <div class="container">
        <h2>Where are you right now?</h2>
        <div class="grid grid-2">
          <a class="card card-link" href="/opwdd-eligibility-requirements.html"><h3>Not yet eligible for OPWDD</h3><p>Start with eligibility: what OPWDD looks at, what records you need, and how to apply through the Front Door.</p></a>
          <a class="card card-link" href="/self-direction-guide.html"><h3>Eligible and learning about Self-Direction</h3><p>The whole path in eight steps, plus the terms you'll hear along the way.</p></a>
          <a class="card card-link" href="#join"><h3>Ready to self-direct and need a Support Broker</h3><p>Join our list, and we'll match you with an OPWDD-authorized broker who works with Spectrum Arch.</p></a>
          <div class="card"><h3>Already self-directing</h3><p>Questions about <a href="/self-direction-budget.html">your budget</a>, <a href="/hiring-self-directed-staff.html">hiring staff</a>, or <a href="/self-direction-budget-changes.html">changing your budget</a> during the year.</p></div>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container narrow">
        <h2>The path, step by step</h2>
        <ol class="steps">
          <li><h3>Confirm OPWDD eligibility</h3><p>Apply through OPWDD's Front Door. This usually needs records showing a developmental disability that began before age 22.</p></li>
          <li><h3>Enroll in Medicaid and the HCBS Waiver</h3><p>Self-Direction is available to people enrolled in Medicaid and OPWDD's Home and Community-Based Services Waiver.</p></li>
          <li><h3>Choose a Care Manager</h3><p>Your Care Manager, from a Care Coordination Organization, writes your Life Plan and helps you request Self-Direction.</p></li>
          <li><h3>Choose a Support Broker and a Fiscal Intermediary</h3><p>Your broker helps you plan and build the budget. Your <a href="/fiscal-intermediary.html">Fiscal Intermediary</a> handles payroll and pays approved expenses.</p></li>
          <li><h3>Plan and build your budget</h3><p>With your Circle of Support, set goals and turn them into a <a href="/self-direction-budget.html">self-direction budget</a> to submit for approval.</p></li>
          <li><h3>Hire staff and start services</h3><p>Once the budget is approved, you <a href="/hiring-self-directed-staff.html">hire staff</a> through your FI, and your broker helps you adjust as needs change.</p></li>
        </ol>
        <p>Timing varies, and each step takes time, so it helps to start early, ideally well before school services end at 21.</p>
      </div>
    </section>

    <section class="section alt" id="join">
      <div class="container narrow">
        <h2>Get free help from Spectrum Arch</h2>
        <p>Tell us where you are. We'll call or email to talk it through at no cost, and if you need a Support Broker, we'll match you with an OPWDD-authorized broker who works with us.</p>
{WAITLIST_FORM}      </div>
    </section>

    <section class="section">
      <div class="container narrow">
        <h2>Questions families ask</h2>
        <div class="faq-list">
          <details class="faq"><summary>Do we need a Support Broker?</summary><p>If you self-direct with Budget Authority, yes: your broker helps build and manage the budget. Read <a href="/choosing-a-support-broker.html">how to choose one</a>.</p></details>
          <details class="faq"><summary>What is a Personal Resource Account?</summary><p>The self-direction budget available to you, based on your assessed needs. Your broker helps you plan how to use it. See <a href="/self-direction-budget.html">how the budget works</a>.</p></details>
          <details class="faq"><summary>Who does what in Self-Direction?</summary><p>The person and family, Care Manager, Support Broker, and Fiscal Intermediary each have a different job. Here's <a href="/who-does-what-in-self-direction.html">who does what</a>.</p></details>
          <details class="faq"><summary>Who is Spectrum Arch?</summary><p>A 501(c)(3) nonprofit in Clifton Park (EIN {EIN}) that publishes free guides, offers free consultations to families, and connects families with OPWDD-authorized Support Brokers. <a href="/about.html">About us</a>.</p></details>
        </div>
      </div>
    </section>
''', head_extra=WL_JS, noindex=True,
 full_title="OPWDD Self-Direction Help for New York Families | Spectrum Arch")

# =====================================================================
# Sitemap (every indexable page, newest content date)
# =====================================================================
STATIC_PAGES = ["", "waitlist.html", "about.html", "services.html", "support-brokerage.html", "self-direction-guide.html",
                "support-broker-faq.html", "support-broker-capital-region.html", "blog.html",
                "resources.html", "get-involved.html", "contact.html", "privacy.html", "accessibility.html"]
SITE_UPDATED = "2026-11-10"

# Content-Security-Policy: strict by default; opened only to Google's tag
# domains when tracking IDs are set.
_cfg = json.load(open("staticwebapp.config.json"))
if TRACKING:
    G = "https://*.googletagmanager.com"
    GA = "https://*.google-analytics.com https://*.analytics.google.com"
    GADS = "https://*.g.doubleclick.net https://*.google.com https://www.googleadservices.com"
    csp = (f"default-src 'self'; script-src 'self' {G} https://www.googleadservices.com; style-src 'self'; "
           f"img-src 'self' data: {G} {GA} {GADS}; font-src 'self'; connect-src 'self' {G} {GA} {GADS}; "
           f"frame-src https://td.doubleclick.net {G}; object-src 'none'; base-uri 'self'; "
           "form-action 'self' mailto:; frame-ancestors 'none'; upgrade-insecure-requests")
else:
    csp = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; "
           "connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self' mailto:; "
           "frame-ancestors 'none'; upgrade-insecure-requests")
if _cfg["globalHeaders"]["Content-Security-Policy"] != csp:
    _cfg["globalHeaders"]["Content-Security-Policy"] = csp
    with open("staticwebapp.config.json", "w") as f:
        json.dump(_cfg, f, indent=2)
        f.write("\n")
entries = [(u, SITE_UPDATED) for u in STATIC_PAGES + GUIDE_SLUGS + TOPIC_PAGES + AREA_PAGES] + [(f"blog/{p['slug']}.html", p.get("updated", p["date"])) for p in POSTS]
def clean_path(u):
    return clean_urls('/' + u + '"')[1:-1]
urls = "\n".join(f"  <url><loc>{SITE}/{clean_path(u)}</loc><lastmod>{d}</lastmod></url>" for u, d in entries)
with open(os.path.join(OUT, "sitemap.xml"), "w") as f:
    f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
print(f"Built {len(STATIC_PAGES)} pages, {len(GUIDE_SLUGS)} guide pages and {len(POSTS)} blog posts.")
