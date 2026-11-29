#!/usr/bin/env python3
"""Builds the Upriver Landing website into the repository root.

Edit src/data/menu.json (dishes, prices) or src/data/site.json (hours,
announcement, careers, links), then run:  python3 src/build.py
Every page is plain HTML so Google can read the full menu and content.
"""
import html
import json
import os
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "src", "data")
SITE = json.load(open(os.path.join(DATA, "site.json"), encoding="utf-8"))
MENU = json.load(open(os.path.join(DATA, "menu.json"), encoding="utf-8"))
TODAY = date.today().isoformat()
D = SITE["domain"]


CUR = ' aria-current="page"'
PRESSED_T = ' aria-pressed="true"'
PRESSED_F = ' aria-pressed="false"'


def e(s):
    return html.escape(str(s), quote=True)


def price(p):
    return "$" + p if p[0].isdigit() else p


# ---------------------------------------------------------------- pages ---
# slug -> (title, description, nav label). Slugs match the live site's URLs
# so Google keeps the rankings each page has earned.
PAGES = {
    "index": ("Upriver Landing | Farm-to-Table Restaurant in Chilliwack, BC",
              "Upscale casual farm-to-table dining in historic Patten House, downtown Chilliwack. Handmade pasta, BC seafood, dry-aged steaks. Lunch, dinner and weekend brunch.",
              "Home"),
    "menus": ("Lunch, Dinner & Brunch Menu | Upriver Landing Chilliwack",
              "Seasonal lunch, dinner, bar and weekend brunch menus: hand-rolled pasta, burrata, steaks, mussels and BC salmon. Gluten-free, vegetarian and vegan options.",
              "Menu"),
    "reservations": ("Book a Table | Upriver Landing, Downtown Chilliwack",
                     "Reserve online in seconds. Open Tue–Fri 11am–9pm and Sat–Sun 10am–9pm at 9254 Nowell St, downtown Chilliwack, next to District 1881.",
                     "Reservations"),
    "group-events": ("Private Dining for Up to 32 | Upriver Landing Chilliwack",
                     "Semi-private dining for up to 32 guests in historic Patten House. Custom farm-to-table menus for company dinners, birthdays and holiday parties.",
                     "Group Events"),
    "gift-cards": ("Gift Cards | Upriver Landing Restaurant, Chilliwack",
                   "Give a farm-to-table meal in downtown Chilliwack. Upriver Landing e-gift cards for lunch, dinner and weekend brunch, delivered instantly by email.",
                   "Gift Cards"),
    "about": ("Our Story at Historic Patten House | Upriver Landing",
              "Upriver Landing, formerly Upriver Social House, brings Fraser Valley farms, ranches and BC waters to the table in downtown Chilliwack's historic Patten House.",
              "Our Story"),
    "vendors": ("Our Fraser Valley Farms & Suppliers | Upriver Landing",
                "Meet the Fraser Valley farms behind our menu, including Sweet Earth Farms, Myca Farms and Baker Breeze Farms, and the dishes their harvest goes into.",
                "Our Sources"),
    "gallery": ("Photos | Upriver Landing Restaurant, Chilliwack",
                "Inside historic Patten House: our dining room, fireplace room, patio, handmade pasta, seasonal plates and craft cocktails.",
                "Gallery"),
    "order-online": ("Order Online for Delivery | Upriver Landing Chilliwack",
                     "Order Upriver Landing for delivery or pickup in Chilliwack through Uber Eats or DoorDash.",
                     "Order Online"),
    "careers": ("Careers | Upriver Landing Restaurant, Chilliwack",
                "Join the team at Upriver Landing in downtown Chilliwack. Current openings in kitchen and front of house, full-time and part-time.",
                "Careers"),
    "contact": ("Hours & Location | Upriver Landing, Downtown Chilliwack",
                "9254 Nowell St in historic Patten House, behind District 1881. Open Tue–Fri 11am–9pm, weekends 10am–9pm. Call 778-704-2390.",
                "Contact"),
}
NAV_MAIN = ["menus", "reservations", "group-events", "gift-cards", "about", "contact"]
NAV_ALL = ["menus", "reservations", "group-events", "gift-cards", "about", "vendors",
           "gallery", "order-online", "careers", "contact"]


def href(slug):
    return "./" if slug == "index" else slug


def canonical(slug):
    return D + "/" if slug == "index" else f"{D}/{slug}"


def restaurant_ld():
    s = SITE
    days = {"Tuesday – Friday": ["Tuesday", "Wednesday", "Thursday", "Friday"],
            "Saturday – Sunday": ["Saturday", "Sunday"]}
    hours = []
    for label, val in s["hours"]:
        if label in days and "–" in val:
            o, c = [x.strip() for x in val.split("–")]
            to24 = lambda t: (lambda h, m, ap: f"{(int(h) % 12) + (12 if ap == 'PM' else 0):02d}:{m}")(*t.replace(":", " ").split())
            hours.append({"@type": "OpeningHoursSpecification", "dayOfWeek": days[label],
                          "opens": to24(o), "closes": to24(c)})
    special = [{"@type": "OpeningHoursSpecification", "validFrom": d, "validThrough": d,
                "opens": "11:00", "closes": "21:00"} for d in s["special_open_days"]]
    return {
        "@context": "https://schema.org",
        "@type": "Restaurant",
        "@id": D + "/#restaurant",
        "name": s["name"],
        "alternateName": "Upriver Social House",
        "url": D + "/",
        "image": [D + "/assets/images/og-image.jpg", D + "/assets/images/about/about-exterior.webp"],
        "logo": D + "/assets/images/logo.png",
        "telephone": "+1-778-704-2390",
        "email": s["email"],
        "address": {"@type": "PostalAddress", "streetAddress": "9254 Nowell St",
                    "addressLocality": s["city"], "addressRegion": s["region"],
                    "postalCode": s["postal"], "addressCountry": "CA"},
        "servesCuisine": ["Pacific Northwest", "Farm-to-table", "Handmade pasta"],
        "priceRange": "$$",
        "hasMenu": D + "/menus",
        "acceptsReservations": D + "/reservations",
        "openingHoursSpecification": hours + special,
        "sameAs": list(s["social"].values()),
    }


def head(slug, extra_ld=None):
    title, desc, _ = PAGES[slug]
    ld = [restaurant_ld()]
    if extra_ld:
        ld += extra_ld
    ga = ""
    if SITE.get("ga4_id"):
        gid = e(SITE["ga4_id"])
        ga = (f'<script async src="https://www.googletagmanager.com/gtag/js?id={gid}"></script>\n'
              f'<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}'
              f'gtag("js",new Date());gtag("config","{gid}");</script>')
    ld_html = "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
    return f"""<!DOCTYPE html>
<html lang="en-CA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canonical(slug)}">
<script>/* keep preview copies (github.io, netlify.app) out of Google */
if(!/(^|\\.)upriverlanding\\.com$/.test(location.hostname)){{var m=document.createElement('meta');m.name='robots';m.content='noindex';document.head.appendChild(m);}}</script>
<meta property="og:type" content="restaurant.restaurant">
<meta property="og:site_name" content="Upriver Landing">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canonical(slug)}">
<meta property="og:image" content="{D}/assets/images/og-image.jpg">
<meta property="og:locale" content="en_CA">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@upriverlanding">
<meta name="theme-color" content="#2a211b">
<link rel="icon" type="image/png" href="assets/images/favicon.png">
<link rel="apple-touch-icon" href="assets/images/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500&family=Lato:wght@400;700&display=swap">
<link rel="stylesheet" href="css/site.css">
{ga}
{ld_html}
</head>
"""


def header(slug):
    s = SITE
    ann = ""
    if s.get("announcement"):
        ann = (f'<div class="announce"><a href="{e(s.get("announcement_link") or "contact")}">'
               f'{e(s["announcement"])}</a></div>')
    nav = "".join(
        f'<li><a href="{href(p)}"{CUR if p == slug else ""}>{e(PAGES[p][2])}</a></li>'
        for p in NAV_MAIN)
    more = "".join(
        f'<li><a href="{href(p)}"{CUR if p == slug else ""}>{e(PAGES[p][2])}</a></li>'
        for p in NAV_ALL)
    return f"""<body class="page-{slug}">
<a class="skip" href="#main">Skip to content</a>
{ann}
<header class="site-header">
  <div class="wrap header-row">
    <a class="brand" href="./" aria-label="Upriver Landing home">
      <img src="assets/images/logo-small.png" alt="Upriver Landing logo" width="48" height="48">
      <span>Upriver Landing</span>
    </a>
    <nav class="nav-desktop" aria-label="Main"><ul>{nav}</ul></nav>
    <a class="btn btn-primary btn-header" href="{e(s['toast_reservations'])}" target="_blank" rel="noopener" data-track="reservation_click">Book a table</a>
    <button class="nav-toggle" aria-expanded="false" aria-controls="mobile-nav" aria-label="Open menu"><span></span><span></span><span></span></button>
  </div>
  <nav id="mobile-nav" class="nav-mobile" aria-label="Mobile" hidden><ul>{more}</ul></nav>
</header>
<main id="main">
"""


def footer():
    s = SITE
    hours = "".join(f"<li><span>{e(d)}</span><span>{e(h)}</span></li>" for d, h in s["hours"])
    links = "".join(f'<li><a href="{href(p)}">{e(PAGES[p][2])}</a></li>' for p in NAV_ALL)
    social = "".join(f'<li><a href="{e(u)}" target="_blank" rel="noopener">{e(n)}</a></li>' for n, u in s["social"].items())
    return f"""</main>
<footer class="site-footer">
  <div class="wrap footer-grid">
    <div>
      <img src="assets/images/logo-small.png" alt="" width="88" height="88" loading="lazy">
      <p class="footer-tag">Farm · River · Community</p>
    </div>
    <div>
      <h2>Visit</h2>
      <p>{e(s['street'])}<br>{e(s['city'])}, {e(s['region'])} {e(s['postal'])}<br>In historic Patten House</p>
      <p><a href="tel:{s['phone_tel']}" data-track="phone_click">{e(s['phone_display'])}</a><br>
      <a href="mailto:{e(s['email'])}" data-track="email_click">{e(s['email'])}</a></p>
      <p><a href="{e(s['maps_url'])}" target="_blank" rel="noopener" data-track="directions_click">Get directions</a></p>
    </div>
    <div>
      <h2>Hours</h2>
      <ul class="hours-list">{hours}</ul>
      <p class="small">{e(s['hours_note'])}</p>
    </div>
    <div>
      <h2>Explore</h2>
      <ul class="footer-links">{links}</ul>
      <h2>Follow</h2>
      <ul class="footer-links">{social}</ul>
    </div>
  </div>
  <p class="wrap copyright">© {date.today().year} Upriver Landing · Formerly Upriver Social House</p>
</footer>
<div class="action-bar" role="navigation" aria-label="Quick actions">
  <a href="{e(s['toast_reservations'])}" target="_blank" rel="noopener" data-track="reservation_click">Book</a>
  <a href="tel:{s['phone_tel']}" data-track="phone_click">Call</a>
  <a href="{e(s['maps_url'])}" target="_blank" rel="noopener" data-track="directions_click">Directions</a>
</div>
<script src="js/site.js" defer></script>
</body>
</html>
"""


def page_hero(eyebrow, title, sub="", img="hero/hero-2.webp", buttons=""):
    return f"""<section class="page-hero" style="background-image:url('assets/images/{img}')">
  <div class="wrap">
    <p class="eyebrow">{eyebrow}</p>
    <h1>{title}</h1>
    {f'<p class="lead">{sub}</p>' if sub else ''}
    {buttons}
  </div>
</section>
"""


def book_btn(label="Book a table", cls="btn btn-primary"):
    return (f'<a class="{cls}" href="{e(SITE["toast_reservations"])}" target="_blank" rel="noopener" '
            f'data-track="reservation_click">{label}</a>')


def hours_card():
    rows = "".join(f"<tr><th scope=\"row\">{e(d)}</th><td>{e(h)}</td></tr>" for d, h in SITE["hours"])
    return f"""<div class="card hours-card">
  <h2>Opening hours</h2>
  <table class="hours-table">{rows}</table>
  <p class="small">{e(SITE['hours_note'])}</p>
</div>"""


# ------------------------------------------------------------- content ---
def home():
    s = SITE
    slides = "".join(f'<div class="slide{" active" if i == 0 else ""}" style="background-image:url(\'assets/images/hero/{n}\')"></div>'
                     for i, n in enumerate(["hero-1.webp", "hero-6.webp", "hero-4.webp", "hero-2.webp", "hero-3.webp"]))
    dishes = [
        ("gallery-10.webp", "Hand-rolled pasta", "Rolled every morning: try the short rib pappardelle or truffle tagliatelle.", "menus?cat=15#dinner-pasta-noodles"),
        ("gallery-02.webp", "La Burrata", "Four burrata plates, from beet & burrata to burrata e prosciutto.", "menus?cat=15#dinner-la-burrata"),
        ("gallery-03.webp", "From the grill", "AAA Alberta striploin, 18-hour braised short rib and Fraser Valley duck.", "menus?cat=15#dinner-mains"),
        ("gallery-01.webp", "The Valley Smash Burger", "Double smash patty, aged cheddar, charred onion, brioche.", "menus?cat=14#lunch-handhelds-lunch-mains"),
    ]
    dish_html = "".join(f"""<a class="dish" href="{u}"><img src="assets/images/gallery/{i}" alt="{e(t)}" loading="lazy" width="500" height="625"><span class="dish-body"><strong>{e(t)}</strong><span>{e(d)}</span></span></a>""" for i, t, d, u in dishes)
    return page_shell("index", f"""
<section class="hero" aria-label="Welcome">
  <div class="slides" aria-hidden="true">{slides}</div>
  <div class="hero-shade"></div>
  <div class="wrap hero-inner">
    <img class="hero-logo" src="assets/images/logo.webp" alt="Upriver Landing, 9254 Nowell Street, Chilliwack BC" width="160" height="160">
    <p class="eyebrow light">Farm · River · Community</p>
    <h1>Farm-to-table dining in historic Patten House, downtown Chilliwack</h1>
    <p class="lead light">Hand-rolled pasta, BC seafood and Fraser Valley produce. Lunch and dinner Tuesday to Sunday, brunch on weekends.</p>
    <div class="actions">{book_btn()}<a class="btn btn-ghost" href="menus">View the menu</a></div>
  </div>
</section>

<section class="facts">
  <div class="wrap facts-row">
    <div><strong>Open Tue – Sun</strong><span>Lunch, dinner &amp; weekend brunch</span></div>
    <div><strong>Pasta made daily</strong><span>Rolled by hand every morning</span></div>
    <div><strong>Private room for 32</strong><span>By the stone fireplace</span></div>
    <div><strong>Steps from District 1881</strong><span>9254 Nowell Street</span></div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head"><p class="eyebrow">From our kitchen</p><h2>Signature dishes</h2></div>
    <div class="dish-grid">{dish_html}</div>
    <p class="center"><a class="btn btn-outline" href="menus">See the full menu</a></p>
  </div>
</section>

<section class="section split">
  <div class="wrap split-row">
    <img src="assets/images/about/about-exterior.webp" alt="The historic Patten House on Nowell Street, home of Upriver Landing" loading="lazy" width="900" height="1350">
    <div>
      <p class="eyebrow">Our story</p>
      <h2>Heading upriver, toward the source</h2>
      <p>Upriver Landing sits in Patten House, a heritage home more than a century old on the corner of Nowell Street and Princess Avenue. Our name is about moving closer to where good food begins: the farms, rivers and producers of the Fraser Valley.</p>
      <p>We cure our own salmon, roll pasta by hand every morning and plan the menu around what arrives that day. We call it upscale casual: serious about food, relaxed about everything else.</p>
      <p><a class="link-arrow" href="about">Read our story</a></p>
    </div>
  </div>
</section>

<section class="section tint">
  <div class="wrap">
    <div class="section-head"><p class="eyebrow">Grown nearby</p><h2>Our Fraser Valley farms</h2>
    <p class="lead">The vegetables, mushrooms and berries on your plate come from small farms a short drive away.</p></div>
    <div class="farm-row">
      <a class="farm" href="vendors#sweet-earth-farms"><strong>Sweet Earth Farms</strong><span>Ryder Lake · root vegetables &amp; seasonal crops</span></a>
      <a class="farm" href="vendors#myca-farms"><strong>Myca Farms</strong><span>Fraser Valley · gourmet mushrooms</span></a>
      <a class="farm" href="vendors#baker-breeze-farms"><strong>Baker Breeze Farms</strong><span>Fraser Valley · organic fruit &amp; strawberries</span></a>
    </div>
  </div>
</section>

<section class="section split">
  <div class="wrap split-row reverse">
    <img src="assets/images/events/events-room.webp" alt="The semi-private dining room with its stone fireplace" loading="lazy" width="1200" height="900">
    <div>
      <p class="eyebrow">Private dining</p>
      <h2>Celebrations for up to 32 guests</h2>
      <p>Our semi-private room by the stone fireplace hosts company dinners, birthdays, rehearsal dinners and holiday parties, with custom menus from our kitchen.</p>
      <ul class="ticks"><li>Seats up to 32</li><li>Custom party and holiday menus</li><li>Now booking holiday parties</li></ul>
      <p><a class="btn btn-primary" href="group-events">Plan your event</a></p>
    </div>
  </div>
</section>

<section class="band" style="background-image:url('assets/images/bands/reserve-bg.webp')">
  <div class="wrap band-row">
    <div>
      <p class="eyebrow light">Reservations</p>
      <h2>Save your table</h2>
      <p class="light">Book online in a few taps, or call us at <a href="tel:{s['phone_tel']}" data-track="phone_click">{e(s['phone_display'])}</a>.</p>
      <div class="actions">{book_btn()}<a class="btn btn-ghost" href="gift-cards">Buy a gift card</a></div>
    </div>
    {hours_card()}
  </div>
</section>
""")


def menus():
    m = MENU["menus"]
    tabs = "".join(
        f'<button role="tab" id="tab-{x["id"]}" aria-controls="panel-{x["id"]}" data-menu="{x["id"]}" data-cat="{x["cat"]}">'
        f'{e(x["name"])}<small>{e(x["hours"])}</small></button>' for x in m)
    panels = []
    for x in m:
        chips, secs = [], []
        for sec in x["sections"]:
            sid = f'{x["id"]}-' + "".join(c if c.isalnum() else "-" for c in sec["name"].lower()).strip("-")
            while "--" in sid:
                sid = sid.replace("--", "-")
            chips.append(f'<a href="#{sid}">{e(sec["name"])}</a>')
            items = "".join(
                f'<li class="item"><div class="item-top"><h4>{e(it["name"])}</h4>'
                f'<span class="dots" aria-hidden="true"></span><span class="price">{e(price(it["price"]))}</span></div>'
                + (f'<p class="tags">{e(it["tags"])}</p>' if it.get("tags") else "")
                + (f'<p class="desc">{e(it["desc"])}</p>' if it.get("desc") else "")
                + "</li>" for it in sec["items"])
            secs.append(f'<section class="menu-sec" id="{sid}"><h3>{e(sec["name"])}</h3>'
                        + (f'<p class="sec-note">{e(sec["note"])}</p>' if sec.get("note") else "")
                        + f'<ul class="items">{items}</ul></section>')
        panels.append(f"""<div class="menu-panel" role="tabpanel" id="panel-{x['id']}" aria-labelledby="tab-{x['id']}">
  <h2 class="panel-title">{e(x['name'])} menu <small>{e(x['hours'])}</small></h2>
  <nav class="chips" aria-label="{e(x['name'])} sections">{''.join(chips)}</nav>
  {''.join(secs)}
</div>""")
    notes = "".join(f"<li>{e(n)}</li>" for n in MENU["notes"])
    return page_shell("menus", page_hero("Fresh &amp; local", "Our menu",
                                         "Lunch, dinner, weekend brunch and the bar. Pasta is hand-rolled every morning; produce comes from Fraser Valley farms.",
                                         "hero/hero-6.webp") + f"""
<section class="section menu-wrap">
  <div class="wrap narrow">
    <div class="menu-tabs" role="tablist" aria-label="Menus">{tabs}</div>
    {''.join(panels)}
    <ul class="menu-notes">{notes}</ul>
    <div class="cta-box"><p>Ready to eat?</p>{book_btn()}<a class="btn btn-outline" href="order-online">Order for delivery</a></div>
  </div>
</section>
""")


def reservations():
    s = SITE
    return page_shell("reservations", page_hero("Reservations", "Book a table",
                                                "Book online in a few taps through our reservation system, or call us.",
                                                "bands/reserve-bg.webp", f'<div class="actions">{book_btn("Find a time")}</div>') + f"""
<section class="section">
  <div class="wrap split-row top">
    <div class="prose">
      <h2>Before you book</h2>
      <ul class="ticks">
        <li><strong>Parties of 8 or more:</strong> an 18% gratuity is added. For groups larger than online booking allows, see <a href="group-events">Group Events</a> or call us.</li>
        <li><strong>Dietary needs:</strong> we can accommodate gluten-free, vegetarian and vegan diets, and severe allergies with advance notice. Add a note to your booking.</li>
        <li><strong>Weekend brunch</strong> runs Saturday and Sunday, 10 AM – 2:30 PM.</li>
        <li><strong>Questions or changes:</strong> call <a href="tel:{s['phone_tel']}" data-track="phone_click">{e(s['phone_display'])}</a> or email <a href="mailto:{e(s['events_email'])}" data-track="email_click">{e(s['events_email'])}</a>.</li>
      </ul>
      <p>{book_btn("Book a table")}</p>
    </div>
    {hours_card()}
  </div>
</section>
""")


def group_events():
    s = SITE
    return page_shell("group-events", page_hero("An exclusive experience", "Private dining &amp; group events",
                                                "A warm, heritage setting for company dinners, family milestones and holiday parties, with custom farm-to-table menus.",
                                                "events/events-room.webp", f'<div class="actions"><a class="btn btn-primary" href="#enquire">Enquire about your event</a><a class="btn btn-ghost" href="tel:{s["phone_tel"]}" data-track="phone_click">Call {e(s["phone_display"])}</a></div>') + f"""
<section class="section">
  <div class="wrap split-row">
    <img src="assets/images/events/events-group.webp" alt="A large group celebrating together at Upriver Landing" loading="lazy" width="1200" height="801">
    <div>
      <h2>The fireplace room</h2>
      <p>Our semi-private dining room seats up to 32 guests beside the stone fireplace, with its own screen for slideshows and speeches.</p>
      <ul class="ticks">
        <li>Seats up to 32 guests, semi-private</li>
        <li>Custom set menus and family-style service</li>
        <li>Stone fireplace and screen for presentations</li>
        <li>Corporate dinners, birthdays, showers, rehearsal dinners, holiday parties</li>
      </ul>
      <p class="small">Menus and pricing are tailored to your group. Tell us your date, guest count and budget and our team will send options.</p>
    </div>
  </div>
</section>

<section class="section tint" id="enquire">
  <div class="wrap narrow">
    <div class="section-head"><p class="eyebrow">Start planning</p><h2>Enquire about your event</h2>
    <p class="lead">Tell us about your event and we'll send menu options. Prefer to talk? Call <a href="tel:{s['phone_tel']}" data-track="phone_click">{e(s['phone_display'])}</a>.</p></div>
    <form class="form card" name="group-enquiry" method="POST" data-netlify="true" netlify-honeypot="company_website" data-mailto="{e(s['events_email'])}">
      <input type="hidden" name="form-name" value="group-enquiry">
      <p class="hp"><label>Leave this empty <input name="company_website"></label></p>
      <div class="form-grid">
        <label>Name<input name="name" required autocomplete="name"></label>
        <label>Phone<input name="phone" type="tel" required autocomplete="tel"></label>
        <label>Email<input name="email" type="email" required autocomplete="email"></label>
        <label>Event date<input name="date" type="date" required></label>
        <label>Number of guests<input name="guests" type="number" min="1" max="200" required></label>
        <label>Occasion<select name="occasion"><option>Company dinner</option><option>Holiday party</option><option>Birthday</option><option>Family celebration</option><option>Other</option></select></label>
      </div>
      <label>Anything else? (budget, dietary needs, timing)<textarea name="message" rows="4"></textarea></label>
      <button class="btn btn-primary" type="submit" data-track="group_event_inquiry">Send enquiry</button>
      <p class="form-status small" role="status"></p>
    </form>
  </div>
</section>
""")


def gift_cards():
    s = SITE
    return page_shell("gift-cards", page_hero("Gift cards", "Give a table at Upriver Landing",
                                              "E-gift cards for lunch, dinner, weekend brunch and drinks, delivered instantly by email or scheduled for the big day.",
                                              "hero/hero-2.webp", f'<div class="actions"><a class="btn btn-primary" href="{e(s["toast_giftcards"])}" target="_blank" rel="noopener" data-track="gift_card_click">Buy an e-gift card</a></div>') + f"""
<section class="section">
  <div class="wrap narrow">
    <div class="promo card" data-until="2026-12-15">
      <p class="eyebrow">Holiday bonus · until December 15, 2026</p>
      <h2>Buy a gift card, get a bonus card</h2>
      <ul class="promo-list">
        <li><strong>$100 card</strong><span>+ $10 bonus</span></li>
        <li><strong>$200 – $999</strong><span>+ 15% bonus</span></li>
        <li><strong>$1,000 and up</strong><span>+ 20% bonus</span></li>
      </ul>
      <p class="small">Bonus cards are valid until March 31, 2027.</p>
    </div>
    <div class="feature-row">
      <div><h3>Instant or scheduled</h3><p>Sent straight to their inbox, or on a date you choose, with your personal message.</p></div>
      <div><h3>Use it on anything</h3><p>Food, drinks, weekend brunch and dining experiences at Patten House.</p></div>
      <div><h3>No expiry</h3><p>Gift cards don't expire and carry no fees.</p></div>
    </div>
    <div class="cta-box"><p>Checkout is secure and takes about a minute.</p>
      <a class="btn btn-primary" href="{e(s['toast_giftcards'])}" target="_blank" rel="noopener" data-track="gift_card_click">Buy an e-gift card</a></div>
    <p class="small center">Buying cards for your team or clients? Email <a href="mailto:{e(s['events_email'])}" data-track="email_click">{e(s['events_email'])}</a> for corporate orders.</p>
  </div>
</section>
""")


def about():
    return page_shell("about", page_hero("Our story &amp; philosophy", "Heading upriver, toward the source",
                                         "An upscale casual, farm-to-table restaurant in a heritage home in downtown Chilliwack.",
                                         "hero/hero-1.webp") + f"""
<section class="section">
  <div class="wrap split-row top">
    <div class="prose">
      <h2>Patten House</h2>
      <p>Upriver Landing lives in Patten House, a heritage home at 9254 Nowell Street, on the corner of Princess Avenue just behind District 1881. The house is more than a century old and has welcomed a long line of Chilliwack restaurants; we're proud to be its newest.</p>
      <p>We opened in 2026 and were first known as Upriver Social House. The name changed, the idea didn't: <em>going upriver</em> means moving against the easy current, toward food that's fresher and closer to its source.</p>
      <h2>How we cook</h2>
      <p>The farms around Chilliwack grow world-class produce, and the rivers and coast deliver some of the best seafood anywhere. We buy from farmers, ranchers and dairies within an hour of the kitchen, then get out of the way.</p>
      <p>We cure our own salmon, roll pasta by hand every morning and plan dishes around that day's deliveries, so the menu changes with the seasons. We call it upscale casual: serious about food, relaxed about everything else.</p>
      <p><a class="link-arrow" href="vendors">Meet our farms</a></p>
    </div>
    <div class="stack">
      <img src="assets/images/about/about-booth.webp" alt="Orange leather booth beside the stone fireplace" loading="lazy" width="700" height="1050">
    </div>
  </div>
</section>
<section class="section tint"><div class="wrap center">
  <p class="quote">“Serious about food, relaxed about everything else.”</p>
  <div class="actions center-actions">{book_btn()}<a class="btn btn-outline" href="menus">View the menu</a></div>
</div></section>
""")


VENDORS = [
    ("sweet-earth-farms", "Sweet Earth Farms", "Ryder Lake, Chilliwack", "https://www.sweetearthfarms.ca",
     ["Tucked into the mountains just behind Chilliwack in Ryder Lake, Sweet Earth Farms is a small, flavour-first farm run by Miranda and James, with help from their kids Celia, Lily and Gus and a 1962 Massey Ferguson tractor named Charlie.",
      "The farm sits on the traditional territory of the Stó:lō people (S’ólh Téméxw) and has been growing food since 2014. Their slow-tended root vegetables and seasonal crops bring real depth of flavour to our kitchen."],
     "Roasted Vegetable & Hummus and seasonal sides"),
    ("myca-farms", "Myca Farms", "Fraser Valley", "https://www.mycafarms.ca/",
     ["Myca Farms is an artisan grower of small-batch gourmet mushrooms, cultivated from hand-selected cultures without pesticides.",
      "Their mushrooms bring texture and deep umami to our pans."],
     "Truffle Tagliatelle, Sautéed Gourmet Mushrooms and seasonal chef features"),
    ("baker-breeze-farms", "Baker Breeze Farms", "Fraser Valley", "https://ubcfarm.ubc.ca/saturday-farmers-market-vendor-feature-baker-breeze-farm/",
     ["Baker Breeze Farms is a multi-generational family farm led by Randy, whose ancestors arrived in Canada in 1885 to work the land. He returned to farming more than twenty years ago.",
      "They grow fruit and vegetables without herbicides, pesticides or fungicides. Their everbearing strawberries, hand-picked at peak sweetness, end up in our desserts and seasonal bar creations."],
     "House strawberry basil purée, seasonal salads and house-made desserts"),
]


def vendors():
    cards = "".join(f"""<article class="vendor card" id="{vid}">
  <p class="eyebrow">{e(loc)}</p>
  <h2>{e(name)}</h2>
  {''.join(f'<p>{e(p)}</p>' for p in paras)}
  <p class="featured"><strong>On our menu:</strong> {e(feat)}</p>
  <p><a class="link-arrow" href="{e(url)}" target="_blank" rel="noopener">Visit {e(name)}</a></p>
</article>""" for vid, name, loc, url, paras, feat in VENDORS)
    return page_shell("vendors", page_hero("Fresh from the farm", "Our sources",
                                           "The Fraser Valley farmers, growers and makers who supply our kitchen.",
                                           "hero/hero-5.webp") + f"""
<section class="section"><div class="wrap narrow vendor-list">{cards}
<p class="small center">We also work with Creekside Creamery for cheese, JD Farms for turkey and Old Yale Brewing for beer.</p>
<div class="cta-box"><p>Taste the Fraser Valley.</p>{book_btn()}<a class="btn btn-outline" href="menus">View the menu</a></div>
</div></section>
""")


GALLERY = [
    ("gallery-01.webp", "Smash burger with fries", "food"), ("gallery-02.webp", "Burrata with charred tomatoes", "food"),
    ("gallery-03.webp", "Grilled steak with herb butter", "food"), ("gallery-04.webp", "Craft cocktails", "drinks"),
    ("gallery-05.webp", "Booth beside the stone fireplace", "house"), ("gallery-06.webp", "Lemon meringue tart", "food"),
    ("gallery-07.webp", "Covered patio seating", "house"), ("gallery-08.webp", "Ahi tuna tataki", "food"),
    ("gallery-09.webp", "Chandelier above the staircase", "house"), ("gallery-10.webp", "Hand-rolled pasta", "food"),
    ("gallery-11.webp", "Evening dining room", "house"), ("gallery-12.webp", "Guests enjoying dinner", "events"),
]


def gallery():
    items = "".join(f'<li data-cat="{c}"><button class="g-item" data-full="assets/images/gallery/{f}" aria-label="Open photo: {e(a)}">'
                    f'<img src="assets/images/gallery/{f}" alt="{e(a)}" loading="lazy" width="500" height="600"></button></li>'
                    for f, a, c in GALLERY)
    filters = "".join(f'<button data-filter="{k}"{PRESSED_T if k == "all" else PRESSED_F}>{v}</button>'
                      for k, v in [("all", "All"), ("food", "Food"), ("drinks", "Drinks"), ("house", "The House"), ("events", "Events")])
    return page_shell("gallery", page_hero("A look inside", "Gallery", "Patten House, our kitchen and the people who fill it.", "hero/hero-3.webp") + f"""
<section class="section"><div class="wrap">
  <div class="filters" role="group" aria-label="Filter photos">{filters}</div>
  <ul class="gallery-grid">{items}</ul>
  <p class="center small">More on <a href="{e(SITE['social']['Instagram'])}" target="_blank" rel="noopener">Instagram @upriverlanding</a></p>
</div></section>
<dialog class="lightbox" aria-label="Photo viewer"><img alt=""><button class="lb-close" aria-label="Close">×</button></dialog>
""")


def order_online():
    s = SITE
    return page_shell("order-online", page_hero("Takeout &amp; delivery", "Order online",
                                                "Your Upriver favourites, delivered across Chilliwack by our delivery partners.",
                                                "hero/hero-5.webp") + f"""
<section class="section"><div class="wrap narrow">
  <div class="order-row">
    <a class="order-card card" href="{e(s['ubereats'])}" target="_blank" rel="noopener" data-track="order_ubereats"><strong>Order on Uber Eats</strong><span>Delivery across Chilliwack</span></a>
    <a class="order-card card" href="{e(s['doordash'])}" target="_blank" rel="noopener" data-track="order_doordash"><strong>Order on DoorDash</strong><span>Delivery or pickup</span></a>
  </div>
</div></section>
""")


def careers():
    jobs = "".join(f"""<article class="job card"><div><h3>{e(j['title'])}</h3><p class="tags">{e(j['type'])} · {e(j['pay'])}</p><p>{e(j['summary'])}</p></div>
<a class="btn btn-outline" href="mailto:{e(SITE['email'])}?subject={e(('Application: ' + j['title']).replace(' ', '%20'))}" data-track="email_click">Apply</a></article>""" for j in SITE["careers"])
    return page_shell("careers", page_hero("Join our team", "Careers at Upriver Landing",
                                           "We're always looking for people who care about food, hospitality and community.",
                                           "hero/hero-4.webp") + f"""
<section class="section"><div class="wrap narrow">
  <h2>Current openings</h2>
  <div class="job-list">{jobs}</div>
  <p class="small">Don't see your role? Send your resume to <a href="mailto:{e(SITE['email'])}" data-track="email_click">{e(SITE['email'])}</a> with the position in the subject line. Salaries are in CAD and based on experience.</p>
</div></section>
""")


def contact():
    s = SITE
    faq = [
        ("Do I need a reservation?", "Reservations are recommended, especially for dinner and weekend brunch. Book online or call us."),
        ("Can you handle dietary restrictions?", "Yes. We accommodate gluten-free, vegetarian and vegan diets, and severe allergies with advance notice. Look for GF, V and VG on the menu."),
        ("Where do I park?", "Parking is available at the restaurant and on nearby downtown streets."),
        ("Do you host private events?", "Yes. Our semi-private room seats up to 32 guests. See Group Events or call us."),
        ("What's on the menu?", "Seasonal farm-to-table dishes: hand-rolled pasta, burrata, AAA steaks, BC salmon and lingcod, plus craft cocktails, local beer and zero-proof drinks."),
    ]
    faq_html = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in faq)
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    return page_shell("contact", page_hero("Visit us", "Hours &amp; location",
                                           "In historic Patten House, behind District 1881 in downtown Chilliwack.",
                                           "hero/hero-1.webp") + f"""
<section class="section"><div class="wrap split-row top">
  <div>
    <div class="contact-list">
      <p><span class="label">Address</span>{e(s['street'])}<br>{e(s['city'])}, {e(s['region'])} {e(s['postal'])}</p>
      <p><span class="label">Phone</span><a href="tel:{s['phone_tel']}" data-track="phone_click">{e(s['phone_display'])}</a></p>
      <p><span class="label">General enquiries</span><a href="mailto:{e(s['email'])}" data-track="email_click">{e(s['email'])}</a></p>
      <p><span class="label">Reservations &amp; events</span><a href="mailto:{e(s['events_email'])}" data-track="email_click">{e(s['events_email'])}</a></p>
    </div>
    <div class="actions"><a class="btn btn-primary" href="{e(s['maps_url'])}" target="_blank" rel="noopener" data-track="directions_click">Get directions</a><a class="btn btn-outline" href="tel:{s['phone_tel']}" data-track="phone_click">Call us</a></div>
    {hours_card()}
  </div>
  <div class="map"><iframe src="{e(s['maps_embed'])}" title="Map to Upriver Landing" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
</div></section>
<section class="section tint"><div class="wrap narrow"><h2>Frequently asked questions</h2>{faq_html}</div></section>
""", extra_ld=[faq_ld])


def not_found():
    links = "".join(f'<li><a href="{href(p)}">{e(PAGES[p][2])}</a></li>' for p in NAV_ALL)
    return page_shell("404", f"""<section class="section"><div class="wrap narrow center">
<h1>We couldn't find that page</h1><p class="lead">It may have moved. Try one of these:</p>
<ul class="footer-links center-list">{links}</ul><p>{book_btn()}</p></div></section>""")


PAGES["404"] = ("Page not found | Upriver Landing", "This page could not be found.", "")


def page_shell(slug, body, extra_ld=None):
    out = head(slug, extra_ld) + header(slug) + body + footer()
    if slug == "404":
        out = out.replace('<link rel="canonical" href="https://upriverlanding.com/404">',
                          '<meta name="robots" content="noindex">')
    return out


def write(name, content):
    with open(os.path.join(ROOT, name), "w", encoding="utf-8") as f:
        f.write(content)


def main():
    builders = {"index": home, "menus": menus, "reservations": reservations, "group-events": group_events,
                "gift-cards": gift_cards, "about": about, "vendors": vendors, "gallery": gallery,
                "order-online": order_online, "careers": careers, "contact": contact, "404": not_found}
    for slug, fn in builders.items():
        write(f"{slug}.html", fn())
    urls = [s for s in PAGES if s != "404"]
    prio = {"index": "1.0", "menus": "0.9", "reservations": "0.9", "group-events": "0.8", "gift-cards": "0.7"}
    sm = "".join(f"<url><loc>{canonical(s)}</loc><lastmod>{TODAY}</lastmod><priority>{prio.get(s, '0.6')}</priority></url>\n" for s in urls)
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sm}</urlset>\n')
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {D}/sitemap.xml\n")
    print("Built", len(builders), "pages")


if __name__ == "__main__":
    main()
