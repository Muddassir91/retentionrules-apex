#!/usr/bin/env python3
"""Builds retentionrules.com as plain HTML. Run: python3 _build/build.py

Edit copy in this file, run it, and every page plus the shared header and
footer update together. It also runs the Flesch-Kincaid copy gate per page.
"""
import html as htmllib
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://retentionrules.com"
FLOWS = "https://flows.retentionrules.com/"
LETTERS = "https://letters.retentionrules.com/"
BOOK = "https://calendar.app.google/LEcHPfT7csau1WCQ7"
BOOK_COACH = "https://calendar.app.google/AQSuMFqLSSZbnqQTA"
# The coaches page's buttons open the call form, which ends on BOOK_COACH (his word, January 2, 2027).
COACH_FORM = "/coaches/call/"
FK_TOOL = ROOT.parent / "Content-Master/tools/fk_grade.py"




# ---------------------------------------------------------------- BUILDING BLOCKS
# Every page is built from these. Each section is one idea, with a centred head.
# Page skeleton (Copy Bank Building, Drive): problem-solution lead, myths busted,
# founder story, offer introduction, two choice close. Each point is its own section.

def btn(label, href, ghost=False):
    attrs = ' target="_blank" rel="noopener"' if "calendar.app.google" in href else ""
    cls = "btn ghost" if ghost else "btn"
    return f'<a class="{cls}" href="{href}"{attrs}>{label}</a>'


def ps(*lines):
    return "".join(f"<p>{x}</p>" for x in lines)


def sec(body, cls="", id=""):
    i = f' id="{id}"' if id else ""
    return f'<section class="sec {cls}"{i}><div class="wrap">{body}</div></section>'


def head(label, h2, sub=""):
    s = f"<p>{sub}</p>" if sub else ""
    return f'<div class="head"><span class="label">{label}</span><h2>{h2}</h2>{s}</div>'


def hero(pill, h1, sub, cta="", trust=()):
    t = '<div class="trustline">' + "".join(f"<span>{x}</span>" for x in trust) + "</div>" if trust else ""
    return (f'<section class="hero"><div class="wrap"><p class="pill">{pill}</p><h1>{h1}</h1>'
            f'<p class="sub">{sub}</p>{cta}{t}</div></section>')


def lead_copy(*lines):
    return f'<div class="lead-copy">{ps(*lines)}</div>'


def action(button, line=""):
    p = f"<p>{line}</p>" if line else ""
    return f'<div class="action">{p}{button}</div>'


LOGOS = [("img", "passion-mark.png", "Passion.io"), ("img", "moonlamp-wordmark.png", "The Original Moon Lamp"),
         ("text", "", "Oshun"), ("text", "", "Psychic Sharma"),
         ("img", "javaburn-logo.png", "Java Burn"), ("img", "allfemme-black.png", "Allfemme")]


def logos():
    out = ""
    for kind, f, n in LOGOS:
        if f == "passion-mark.png":
            out += f'<span class="lg pass"><img src="/images/logos/{f}" alt="" loading="lazy">{n}</span>'
        elif kind == "img":
            cls = "lg multi" if "moonlamp" in f else "lg"
            out += f'<span class="{cls}"><img src="/images/logos/{f}" alt="{n}" loading="lazy"></span>'
        else:
            out += f'<span class="lg word">{n}</span>'
    return f'<div class="logos nocheck">{out}</div>'


def logostrip():
    return f'<section class="logostrip"><div class="wrap"><span class="label">Brands I have worked with</span>{logos()}</div></section>'


def trust():
    return '<section class="trust"><div class="wrap"><h2><em>$4M+</em> in tracked revenue.</h2>' + logos() + "</div></section>"


def stats(*items, four=False):
    cls = "stats four" if four else "stats"
    return f'<div class="{cls}">' + "".join(f'<div class="stat"><b>{a}</b><span>{b}</span></div>' for a, b in items) + "</div>"


def shot(img, alt, cap="", big=False):
    c = f"<figcaption>{cap}</figcaption>" if cap else ""
    cls = "shot big" if big else "shot"
    return f'<figure class="{cls}"><div class="frame"><img src="/images/proof/{img}" alt="{alt}" loading="lazy"></div>{c}</figure>'


def cards(*items, cols="three", numbered=False, mint=False):
    out = ""
    for i, (t, h, p) in enumerate(items, 1):
        if numbered:
            top = f'<span class="num">{i}</span>'
        else:
            top = f'<span class="tag">{t}</span>' if t else ""
        out += f'<div class="card{" mint" if mint else ""}">{top}<h3>{h}</h3><p>{p}</p></div>'
    return f'<div class="grid {cols}">{out}</div>'


def myths(*items):
    out = "".join(
        f'<div class="card myth"><div><span class="m">Myth {i}</span><h3>&ldquo;{m}&rdquo;</h3></div>'
        f'<div><span class="t">The truth</span><p>{t}</p></div></div>'
        for i, (m, t) in enumerate(items, 1))
    return f'<div class="myths">{out}</div>'


def compare(old_title, old, new_title, new):
    li = lambda xs: "<ul>" + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"
    return (f'<div class="compare"><div class="col"><h3>{old_title}</h3>{li(old)}</div>'
            f'<div class="col good"><h3>{new_title}</h3>{li(new)}</div></div>')


def bars(title, rows, note=""):
    top = max(v for _, v, _ in rows)
    out = "".join(
        f'<div class="bar">{a}<i style="width:{max(round(v / top * 100), 28)}%">{t}</i></div>' for a, v, t in rows)
    n = f"<small>{note}</small>" if note else ""
    return f'<div class="chart"><h3>{title}</h3>{out}{n}</div>'


def steps(*items):
    cls = "steps three" if len(items) == 3 else "steps"
    return f'<div class="{cls}">' + "".join(f'<div class="step"><b>{a}</b><span>{b}</span></div>' for a, b in items) + "</div>"


def faq(*items):
    out = ""
    for i, (q, a) in enumerate(items):
        out += f'<details{" open" if i == 0 else ""}><summary>{q}</summary><p>{a}</p></details>'
    return f'<div class="faq">{out}</div>'


def door(who, prob, go, href):
    return f'<a class="door" href="{href}"><span class="who">{who}</span><span class="prob">{prob}</span><span class="go">{go}</span></a>'


def doors():
    return '<div class="doors">' + door(
        "I run a SaaS", "Losing more than 5% of your customers to churn each month?", "See how it works for SaaS", "/saas/"
    ) + door(
        "I run an ecommerce brand", "Email brings in less than 20% of your revenue?", "See how it works for ecommerce", FLOWS
    ) + door(
        "I'm a coach or expert", "Want more money from the subscribers you already have?", "See how it works for coaches", "/coaches/"
    ) + "</div>"


def case(href, pic, num, title, text, more="See the proof"):
    if pic.startswith("word:"):
        p = f'<div class="pic logo"><span class="lg word">{pic[5:]}</span></div>'
    elif pic.startswith("logo:"):
        p = f'<div class="pic logo multi"><img src="/images/logos/{pic[5:]}" alt="" loading="lazy"></div>'
    else:
        p = f'<div class="pic"><img src="/images/proof/{pic}" alt="" loading="lazy"></div>'
    inner = f'{p}<div class="txt"><b>{num}</b><h3>{title}</h3><p>{text}</p>'
    if href:
        return f'<a class="case" href="{href}">{inner}<span class="more">{more}</span></div></a>'
    return f'<div class="case">{inner}<span class="note">Summary only. Ask about it on a call.</span></div></div>'


# Testimonials. Each quote is copied word for word from its screenshot.
# The screenshot sits one tap away inside the card.
TESTIMONIALS = {
    "matt": ("Muddassir has been a key player in crafting some of passion.io's most impactful marketing campaigns. Whether it was the high-stakes urgency of our Black Friday email launch or the carefully timed sequences for our AI Coach waitlist, he consistently produced copy that impressed our marketing team.",
             "Matthias Bellmann", "Founder, Passion.io. LinkedIn recommendation", "linkedin-matthias-passion-io.png", False),
    "kit": ("HIRE HIM! Muddassir is one of the most intelligent and strategic humans I've ever worked with. He goes above and beyond to see his clients succeed.",
            "Upwork client", "Email and funnel project in ConvertKit", "upwork-convertkit.png", True),
    "brain": ("Muddassir is absolutely fantastic! He is a hidden gem. So much thought went into this project, it was very refreshing to work with someone who thought like a marketer, about the customers needs, wants, pains and fears and incorporated all of that into the copy.",
              "Upwork client", "Facebook ads project", "upwork-fb-ads-brainhive.png", True),
    "strat": ("Muddassir is an experienced marketer who shared valuable strategic insights for my business. I recommend working with him!",
              "Upwork client", "SaaS email strategy", "upwork-saas-email-strategy.png", True),
    "copy": ("great experience working with Muddassir - look forward to more in future!",
             "Upwork client", "SaaS email copywriter", "upwork-saas-email-copywriter.png", True),
    "ayman": ("When Muddassir wrote my cold email campaign, I was blown away by the quality of his work. His ability to craft engaging and persuasive emails is truly remarkable. Thanks to Muddassir's expertise, my response rate was an impressive 80%, and people appreciated my outreach emails.",
              "Ayman S.", "Content Writer. Verified Upwork review", "upwork-ayman.png", False),
}


def quotes(*keys):
    out = ""
    for k in keys:
        text, name, src, img, stars = TESTIMONIALS[k]
        s = '<span class="stars" aria-label="5 stars">&#9733;&#9733;&#9733;&#9733;&#9733;</span>' if stars else ""
        out += (f'<figure class="quote">{s}<blockquote>&ldquo;{text}&rdquo;</blockquote>'
                f'<figcaption>{name}<span>{src}</span></figcaption>'
                f'<details><summary>See the screenshot</summary><img src="/images/proof/{img}" alt="Screenshot of the review from {name}." loading="lazy"></details></figure>')
    cls = "quotes two" if len(keys) in (2, 4) else "quotes"
    return f'<div class="{cls}">{out}</div>'


# Coaches page only: every testimonial, stacked in two columns going down,
# with each screenshot shown in full inside its card (his rule, Dec 22 2026).
# Upwork screenshots are cropped above the fee row: no prices on pages.
# Quotes are copied word for word from each screenshot. Kristine Knights and
# Talha Javed have no screenshot, so their cards show the quote as text,
# word for word from his Upwork profile (Upwork Master Doc, section 5.1).
COACH_REVIEWS = [
    ("Muddassir has been a key player in crafting some of passion.io's most impactful marketing campaigns. Whether it was the high-stakes urgency of our Black Friday email launch or the carefully timed sequences for our AI Coach waitlist, he consistently produced copy that impressed our marketing team. Our Head of Acquisition even referred to his work as outstanding.",
     "Matthias Bellmann", "Founder, Passion.io. LinkedIn recommendation", "linkedin-matthias-passion-io.png"),
    ("Awesome experience with Muddassir. Perfect to consult when you\u2019re short on time and need quality ideas for email marketing strategy. He went beyond the brief, made strategic suggestions, and showed us how his style (Stealth Writing) is the way forward. Email revenue grew from $10k/mo to $70k/mo. Highly recommended.",
     "Kristine Knights", "7-figure fitness coach", None),
    ("I had the pleasure of working with Muddassir, and I must say that his email writing skills are exceptional. When Muddassir wrote my cold email campaign, I was blown away by the quality of his work. His ability to craft engaging and persuasive emails is truly remarkable. Thanks to Muddassir's expertise, my response rate was an impressive 80%, and people appreciated my outreach emails. It's not always easy to make a positive impression with cold emails, but with Muddassir's help, I was able to achieve outstanding results.",
     "Ayman S.", "Content Writer. Verified Upwork review", "upwork-ayman.png"),
    ("HIRE HIM! Muddassir is one of the most intelligent and strategic humans I've ever worked with. He goes above and beyond to see his clients succeed. He wrote incredible copy for my sales pages and is developing further strategies for me now. You won't be disappointed.",
     "Upwork client", "Email Marketing Expert + Funnel Expert (ConvertKit)", "upwork-convertkit-full.jpg"),
    ("Muddassir is the best writer and person I\u2019ve worked with. His experience in email copywriting and email funnels speaks for itself. He researched my competitors and found gaps we still use today.",
     "Talha Javed", "$200k Ecom Store Owner", None),
    ("Muddassir is absolutely fantastic! He is a hidden gem. So much thought went into this project, it was very refreshing to work with someone who thought like a marketer, about the customers needs, wants, pains and fears and incorporated all of that into the copy. I will be 100% using him again!",
     "Upwork client", "Facebook ads project", "upwork-fb-ads-brainhive.png"),
    ("Muddassir is an experienced marketer who shared valuable strategic insights for my business. I recommend working with him!",
     "Upwork client", "SaaS Email Strategy", "upwork-saas-email-strategy-nofee.png"),
    ("great experience working with Muddassir - look forward to more in future!",
     "Upwork client", "SaaS email copywriter", "upwork-saas-email-copywriter-nofee.png"),
]


def coach_reviews():
    out = ""
    for text, name, src, img in COACH_REVIEWS:
        pic = (f'<img src="/images/proof/{img}" alt="Screenshot of the review from {name}." loading="lazy">'
               if img else "")
        out += (f'<figure class="c-review"><blockquote>&ldquo;{text}&rdquo;</blockquote>'
                f'<figcaption><b>{name}</b><span>{src}</span></figcaption>{pic}</figure>')
    return f'<div class="c-reviews">{out}</div>'


def close(h2, text, button, fine=""):
    f = f'<p class="fine nocheck">{fine}</p>' if fine else ""
    return f'<section class="close"><div class="wrap"><h2>{h2}</h2><p>{text}</p>{button}{f}</div></section>'


def two_choice(h2, text, stay, go, button, fine=""):
    """The two choice close: keep going as you are, or take the next step."""
    f = f'<p class="fine nocheck">{fine}</p>' if fine else ""
    return (f'<section class="close"><div class="wrap"><span class="label">Two choices</span><h2>{h2}</h2><p>{text}</p>'
            f'<div class="choices"><div class="choice"><span class="label">Choice one</span><h3>{stay[0]}</h3><p>{stay[1]}</p></div>'
            f'<div class="choice go"><span class="label">Choice two</span><h3>{go[0]}</h3><p>{go[1]}</p>{button}</div></div>{f}</div></section>')


def founder(*lines, button="", title="Message from the founder"):
    b = button
    return ('<div class="founder founder-card"><div><img src="/images/muddassir.png" alt="Muddassir Abdur Rub" width="150" height="150">'
            '<p class="who">Muddassir Abdur Rub<span>Founder, ex doctor</span></p></div>'
            f'<div><h2>{title}</h2>{ps(*lines)}{b}</div></div>')

NAV = [("SaaS", "/saas/"), ("Ecommerce", FLOWS), ("Coaches", "/coaches/"),
       ("Case Studies", "/case-studies/"), ("About", "/about/"), ("Newsletter", LETTERS)]


def header(path, book):
    links = "".join(
        f'<a href="{h}"{" aria-current=page" if h == path else ""}>{t}</a>' for t, h in NAV)
    label = "Check if you qualify" if book and book.startswith("#") else "Book a call"
    button = btn(label, book) if book else ""
    return f'''<header class="site-head"><div class="wrap head-row">
<a class="brand" href="/"><img src="/images/rr-mark.png" alt="" width="44" height="44">Retention Rules</a>
<nav class="nav" aria-label="Main">{links}{button}</nav>
<details class="menu"><summary>Menu</summary><div class="menu-links">{links}{button}</div></details>
</div></header>'''


FOOT_WORK = [("SaaS", "/saas/"), ("Ecommerce", FLOWS), ("Coaches", "/coaches/"), ("Case Studies", "/case-studies/")]
FOOT_COMPANY = [("About", "/about/"), ("Newsletter", LETTERS)]


def foot_col(title, items):
    links = "".join(f'<a href="{h}">{t}</a>' for t, h in items)
    return f'<div class="foot-col"><h2>{title}</h2>{links}</div>'


# Results disclaimer follows the standard earnings disclaimer pattern: results are
# real but not typical, what they depend on, no promise, past is not future.
FOOTER = f'''<footer class="site-foot"><div class="wrap">
<div class="foot-top">
<div class="foot-brand"><a class="brand" href="/"><img src="/images/rr-mark.png" alt="" width="44" height="44">Retention Rules</a>
<p>Most growth comes from the customers you already have.</p></div>
{foot_col("Work", FOOT_WORK)}
{foot_col("Company", FOOT_COMPANY)}
</div>
<div class="foot-legal">
<p><strong>Results disclaimer.</strong> The results on this site come from real client work. They are not typical. They are not a promise of what you will make. Your results will differ. They depend on your list, your offer, your market and your timing. Some of that is out of our hands. What worked in the past may not work for you. Any range we state is a goal, not a promise. A guarantee only counts if an offer states it in writing, on that offer's terms.</p>
<p>Retention Rules is a business of Abdurrub LLC.</p>
<p>&copy; 2026 Abdurrub LLC. All rights reserved.</p>
</div>
</div></footer>'''


def page(path, title, desc, body, book=None):
    url = SITE + path
    full_title = "Retention Rules" if path == "/" else f"{title} | Retention Rules"
    schema = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"Organization",'
              f'"name":"Retention Rules","url":"{SITE}/","logo":"{SITE}/images/rr-logo.png",'
              '"founder":{"@type":"Person","name":"Muddassir Abdur Rub"}}</script>') if path == "/" else ""
    extra = '<link rel="stylesheet" href="/css/coaches.css">\n<link rel="stylesheet" href="/css/vsl.css">\n<script src="/js/vsl.js" defer></script>\n' if path == "/coaches/" else ""
    body_cls = ' class="page-coaches"' if path == "/coaches/" else ""
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full_title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:site_name" content="Retention Rules">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{full_title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{SITE}/images/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Retention Rules logo">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{full_title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{SITE}/images/og.png">
<link rel="icon" type="image/png" href="/images/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/site.css">
{extra}{schema}
</head>
<body{body_cls}>
{header(path, book)}
<main>
{body}
</main>
{FOOTER}
</body>
</html>
'''


def redirect(target, title, desc=""):
    desc = desc or "Retention Rules helps businesses at $250K to $1M a year earn more from the leads and customers they already paid for."
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{target}">
<meta http-equiv="refresh" content="0; url={target}">
<meta property="og:site_name" content="Retention Rules">
<meta property="og:type" content="website">
<meta property="og:url" content="{target}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{SITE}/images/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{SITE}/images/og.png">
<script>location.replace("{target}" + location.hash);</script>
</head>
<body><p><a href="{target}">Continue to {title}</a></p></body>
</html>
'''




OLLY_ALT = "Slack message from Olly at Passion.io listing total email revenue of $2,442,707, Black Fridays of $615,355, mini promos of $643,381, nurture emails of $68,564 and webinar follow ups of $1,115,407."
BOOK_LINE = "Within 48 hours, you get a list of 3 to 5 places you are losing money."

# Numbers from the Slack message. Used as stat cards so nobody has to squint at the screenshot.
OLLY_STATS = stats(("$2,442,707", "total email revenue, 2023 to 2025"),
                   ("$13 to $27", "revenue per lead on the same traffic"),
                   ("$1,115,407", "from webinar follow up emails"),
                   ("$615,355", "from three Black Fridays"), four=True)

STORY = (
    "AI has made it easier than ever to start a business.",
    "But it's harder than ever to grow and scale one.",
    "In the US, about 22% of new businesses close within their first year. About 42% close within 3 years.",
    "AI can't replace the things that make a business a business, like a strong retention system.",
    "That's where Retention Rules comes in.",
    "AI has flooded the market with loud competitors. My mission is to create a sanctuary for business owners.",
    "We help them build better relationships and generate more revenue. We help them retain the customers they already have.",
    '<small class="muted">Source: <a href="https://www.bls.gov/bdm/us_age_naics_00_table7.txt">US Bureau of Labor Statistics</a>. Businesses opened in the year to March 2023.</small>',
)

METHOD = cards(
    ("", "Read the chart", "Sales calls. Support tickets. Replies. Revenue by email. Your customers tell you what is wrong."),
    ("", "Find the leak", "Each leak gets a name and a place. The biggest one goes first."),
    ("", "Fix it", "The emails get written and launched in your voice. Then the numbers get checked."),
    numbered=True)

PROOF_SPLIT = (
    '<div class="split"><div><span class="label">The proof</span><h2>Do not take my word for it. <em>Read the Slack message.</em></h2>'
    + ps("Olly at Passion.io sent me these numbers from his team.",
         "Every big number on this site has a screen like this one behind it.",
         '<a href="/case-studies/saas/">Read the full case study</a>')
    + "</div>" + shot("olly-kpis.jpg", OLLY_ALT, "The start of the message. The case study shows all of it.") + "</div>"
)

# ---------------------------------------------------------------- HOME
# Reader: cold, unaware. Lead: proclamation. One action: pick your business.
HOME = hero(
    "For businesses doing $250K to $1M a year",
    "Most growth comes from <em>the customers you already have.</em>",
    "You paid to get your leads and customers. Retention Rules finds the money leaking from them, then fixes it.",
    btn("Choose your business", "#choose"),
    ("100% Job Success on Upwork", "Klaviyo deliverability certified", "Founded by an ex doctor"),
) + trust() + sec(
    head("Start here", "Which one <em>sounds like you?</em>", "Pick your business. The page you land on shows the fix.") + doors(),
    id="choose"
) + sec(
    head("The problem", "Buying more ads is <em>the costly fix.</em>", "Sales dip, so the business buys more traffic. The leak stays open.")
    + cards(
        ("", "Leads go cold", "You paid for each lead. Most hear from you a few times, then never again."),
        ("", "Customers buy once", "They buy, then drift off. Nobody gives them a reason to come back."),
        ("", "Emails all sound the same", "Same claim. Same discount. So your list stops reading."),
        numbered=True), "panel"
) + sec(
    head("What the leak costs", "The money is <em>already on your list.</em>", "Here is what one list was holding back. Same traffic the whole time.")
    + OLLY_STATS + action('<a href="/case-studies/">See every case study</a>')
) + sec(
    head("Myths busted", "Five things that <em>keep the leak open.</em>", "Each one sounds right. Each one costs money.")
    + myths(
        ("We need more traffic.", "Most businesses have more leads than they use. Passion.io doubled revenue per lead on the same traffic."),
        ("Email is dead.", "Email made $2,442,707 for one client from 2023 to 2025."),
        ("More emails will burn out our list.", "We went from one newsletter a week to two or three. Unsubscribes stayed in the normal range. Newsletter revenue grew 4x."),
        ("A discount is the best reason to buy.", "Psychic Sharma kept the same offers. New writing took opens from 10% to 34%."),
        ("Any writer can fix this.", "Writing comes last. First comes the research: sales calls, tickets and replies. That tells you what to write."),
    ), "panel"
) + sec(
    head("The method", "A doctor's rule, <em>used on your marketing.</em>", "Doctors find out what is wrong before they treat it. Each job here runs the same way.")
    + METHOD
) + sec(
    head("The offer", "One fix for <em>each kind of business.</em>", "Each one starts small and shows you the numbers first.")
    + cards(
        ("SaaS", "Free leak audit, then the emails", "Within 48 hours, you get 3 to 5 leaks by name. If we are a fit, I write the emails that close them."),
        ("Ecommerce", "9 email flows for a one-time pay", "Written, designed and launched in 6 days. If they don't recover $20K within 90 days, you get a full refund."),
        ("Coaches", "Post-paid Promo Campaigns", "I write and launch a promo to your list. No retainer. No setup fee. You pay only from the sales it makes."),
    ) + action(btn("Choose your business", "#choose")), "panel"
) + sec(PROOF_SPLIT) + sec(
    head("Case studies", "Real work. <em>Real screens.</em>", "Three results. Each one shows the proof.")
    + '<div class="cases">' + case(
        "/case-studies/saas/", "olly-kpis.jpg", "$13 to $27", "Revenue per lead at Passion.io", "Same traffic. Each lead became worth twice as much."
    ) + case(
        "/case-studies/coaches/", "bf-day3.png", "$615,355", "Three Black Fridays", "Promo emails to a list of coaches, from 2023 to 2025."
    ) + case(
        "/case-studies/ecommerce/", "word:Psychic Sharma", "10% to 34%", "Open rate at Psychic Sharma", "Same list. Same offers. New writing."
    ) + '</div>' + action('<a href="/case-studies/">See all case studies</a>'), "panel"
) + sec(
    head("What clients say", "People notice when <em>the emails get sharper.</em>")
    + quotes("matt", "kit", "brain", "ayman", "strat", "copy")
) + sec(
    founder("I'm a doctor turned full-time direct response marketer.", *STORY,
            "<strong>If it is getting harder to keep your customers buying from you, let&#39;s talk.</strong>",
            button=btn("Book a free audit call", BOOK)), "panel"
) + sec(
    head("Is this a fit?", "Who <em>this is for.</em>")
    + compare("Not a fit", ["No sales yet", "No list and no customers", "You want a cheap writer"],
              "A good fit", ["$250K to $1M a year", "SaaS, ecommerce or coaching", "A proven offer and a list"])
) + sec(
    head("Questions", "What people <em>ask first.</em>") + faq(
        ("Who is Retention Rules for?", "SaaS founders, ecommerce brands and coaches doing $250K to $1M a year. You need a proven offer and a list."),
        ("What does it cost?", "It depends on your business. SaaS starts with a free audit. Ecommerce is a one-time pay. Coaches pay nothing upfront. Each page has the details."),
        ("Which email tools do you work in?", "Klaviyo, HubSpot, Kit, ActiveCampaign, Mailchimp and most others."),
        ("Will the emails sound like me?", "Yes. Every email is written in your voice, from your customers' own words."),
        ("How fast do I see results?", "The audit takes 48 hours. Flows launch in 6 days. A promo runs for 5 to 7 days."),
    ), "panel"
) + (
    '<section class="close"><div class="wrap"><span class="label">Two choices</span><h2>Keep buying traffic, <em>or fix the leak.</em></h2>'
    '<p>You can keep paying for new leads and hope they stick. Or you can earn more from the ones you have. Pick your business to start.</p>'
    + doors() + "</div></section>"
)

# ---------------------------------------------------------------- SAAS
# Reader: problem aware. Lead: problem-solution, opens on a real customer line.
SAAS = hero(
    "For SaaS founders with a churn problem",
    '"I bought the app and then <em>never opened it again.</em>"',
    "A real SaaS customer said that. Some of your users think it too. Retention Rules finds where they drop off and writes the emails that bring them back.",
    btn("Book a free audit call", BOOK),
    ("$2.4M+ in SaaS email revenue", "Revenue per lead doubled", "Free leak audit in 48 hours"),
) + logostrip() + sec(
    head("Sound familiar?", "Where <em>the money leaks.</em>", "You paid to get each of these people. Each one is still on your list.")
    + cards(
        ("", "Trials end with no sale", "People try the product. Then the trial ends and they go quiet."),
        ("", "Users never set it up", "They pay, then never get to the first win. They cancel soon after."),
        ("", "Webinars go nowhere", "People sign up and watch. Then they get a weak follow up."),
        ("", "You only email to launch", "Your list hears from you when you want money. So it stops reading."),
        cols="two", numbered=True)
) + sec(
    head("What a fixed leak looks like", "Same app. Same traffic. <em>More money.</em>", "These numbers come from one SaaS that sells an app to coaches.")
    + OLLY_STATS, "panel"
) + sec(
    head("Why it stays broken", "More ads do not <em>fix churn.</em>")
    + compare("The usual fix", ["Buy more traffic", "Add a discount", "Send a monthly newsletter", "Guess what users want"],
              "What we do", ["Read your sales calls and tickets", "Find the biggest leak first", "Write each email for one job", "Check the numbers after launch"])
) + sec(
    head("Myths busted", "Five things founders <em>believe about churn.</em>")
    + myths(
        ("Churn is a product problem.", "Often the product is fine. The user never got to the first win. Welcome emails can walk them there."),
        ("Our users ignore email.", "They ignore emails that sound like everyone else. Emails in their own words get read."),
        ("A webinar is done when it ends.", "At Passion.io, the follow up emails made $1,115,407. The sale closes after the webinar."),
        ("We only need to email at launch.", "A list that only hears from you at launch stops reading. Passion.io's newsletter made 4x more once it went out two or three times a week."),
        ("We need a bigger list first.", "Your leads are worth more than you think. Revenue per lead went from $13 to $27 on the same traffic."),
    ), "panel"
) + sec(
    head("The method", "A doctor's rule, <em>used on your funnel.</em>", "Doctors find out what is wrong before they treat it. Your emails get the same care.")
    + METHOD
) + sec(
    head("The offer", "Start with a <em>free leak audit.</em>", "You get the leaks by name before you pay for anything.")
    + cards(
        ("", "A look at your funnel", "We go through your trial, welcome, webinar and launch emails together."),
        ("", "3 to 5 leaks by name", "Within 48 hours, you get each leak, where it is and why it costs you."),
        ("", "The biggest leak first", "The list is ranked, so you know what to fix first."),
        ("", "Yours to keep", "The list is yours, even if we never work together."),
        cols="four", numbered=True, mint=True)
    + action(btn("Book a free audit call", BOOK), "It takes one call. You keep the list."), "panel"
) + sec(
    head("What gets built", "Four places <em>to stop the leak.</em>", "If we are a fit, these are the emails I write and launch.")
    + cards(
        ("Onboarding", "Welcome emails", "They get a new user to the first win."),
        ("Recovery", "Trial and cart emails", "They reach people who were close to buying."),
        ("Webinars", "Webinar follow up", "It reaches people who showed up and did not buy."),
        ("Revenue", "Launch and promo emails", "They give people a reason to buy now."),
        cols="four")
) + sec(
    '<div class="split"><div><span class="label">The proof</span><h2>$2.4M+ for one SaaS. <em>Here is the message.</em></h2>'
    + ps("Passion.io sells an app to coaches. I wrote its emails for two years.",
         "Olly's team pulled these numbers. Webinar follow up alone brought in $1,115,407.",
         '<a href="/case-studies/saas/">Read the full case study</a>')
    + "</div>" + shot("olly-kpis.jpg", OLLY_ALT) + "</div>"
    + '<div class="grid two mt">'
    + bars("Revenue per lead", [("2023", 13, "$13"), ("2024", 20, "$20"), ("2025", 27, "$27")], "Numbers from the Slack message above.")
    + bars("Webinar follow up revenue", [("2023", 108094, "$108,094"), ("2024", 658024, "$658,024"), ("2025", 349289, "$349,289")], "2025 is a partial year.")
    + "</div>", "panel"
) + sec(
    head("What SaaS clients say", "Read the <em>real reviews.</em>") + quotes("matt", "strat", "kit", "copy")
) + sec(
    founder("I'm a doctor turned full-time direct response marketer.",
            "Doctors don't treat before they know what is wrong. I work the same way.",
            "At Passion.io, I sat in on more than 20 sales calls before I changed the emails. That research shaped every email I wrote.",
            "Your users already tell you why they leave. I find where they say it, then write the emails that answer it.",
            button=btn("Book a free audit call", BOOK)), "panel"
) + sec(
    head("How it starts", "Three steps. <em>The first is free.</em>")
    + steps(("Book a call", "We look at your funnel. I ask where you think it leaks."),
            ("Get your leaks", "Within 48 hours, you get 3 to 5 leaks by name. You keep the list."),
            ("Fix it", "If we are a fit, I write the emails. We launch them and check the numbers."))
) + sec(
    head("Is this a fit?", "Who <em>this is for.</em>")
    + compare("Not a fit", ["No users yet", "No list to email", "You want a cheap writer"],
              "A good fit", ["$250K to $1M a year", "Real users and a list", "You want the leak found first"]), "panel"
) + sec(
    head("Questions", "What founders <em>ask first.</em>") + faq(
        ("What happens on the call?", "We look at your funnel. Then I go find the leaks. You get them within 48 hours."),
        ("What does the audit cost?", "It is free. You keep the list of leaks, even if we never work together."),
        ("What does the fix cost?", "You get a price after the audit, once we both know how big the leaks are."),
        ("Which email tools do you work in?", "Klaviyo, HubSpot, Kit, ActiveCampaign, Mailchimp and most others."),
        ("Do I need to give you access?", "Not for the audit. Read access helps, but we can start from a screen share."),
        ("How long until the emails are live?", "It depends on how many leaks we fix. You get a timeline with the price."),
    )
) + two_choice(
    "Find out what your users <em>are telling you.</em>", BOOK_LINE,
    ("Keep guessing", "Buy more traffic, add a discount and hope this month is different."),
    ("Get your leaks by name", "Book a call. In 48 hours you know where the money goes and what to fix first."),
    btn("Book a free audit call", BOOK),
)

# ---------------------------------------------------------------- COACHES
# Cold-traffic sales page for coaches and experts with 5,000+ subscribers.
# Structure: long-form direct response sales page (his "Landing Page - Travel
# Coaches" doc plus the classic long-form order): promise lead with the audience
# named, proof above the fold, problem, cost on paper, offer, value stack, how it
# runs, proof, myths, reviews, risk reversal, founder, fit, FAQ, two choice close.
# Every button books a call. Coaches-only styles live in css/coaches.css and are
# scoped to body.page-coaches, so no other page changes.
CTA_COACH = "Book a free promo call"


def c_btn(label=CTA_COACH):
    return btn(label, COACH_FORM)


def c_sec(body, cls="", id=""):
    i = f' id="{id}"' if id else ""
    return f'<section class="cs {cls}"{i}><div class="wrap">{body}</div></section>'


def c_head(label, h2, sub=""):
    s = f"<p>{sub}</p>" if sub else ""
    return f'<div class="chead"><span class="label">{label}</span><h2>{h2}</h2>{s}</div>'


def c_hero():
    card = ('<figure class="hero-lens"><img src="/images/proof/black-friday-proof.jpg" '
            'alt="Slack message from Passion.io with the line Black Fridays: $615,355 boxed in red and shown enlarged" '
            'width="1100" height="802"></figure>')
    return ('<section class="c-hero"><div class="wrap"><div class="c-hero-grid"><div class="c-hero-copy">'
            '<p class="pill">For coaches and experts with a social audience, 5,000+ email subscribers and a program that already sells</p>'
            '<h1>Add <em>$20,000 in new sales</em> in your business in 10&nbsp;days. Zero upfront cost, no&nbsp;retainers.</h1>'
            '<p class="sub">Get the same strategies that generated $4M for coaches and creators. Everything done for you.</p>'
            '<div class="vsl"><div class="vsl-box"><video controls playsinline preload="none" width="1280" height="720" poster="/video/vsl-coaches-v2.jpg" src="/video/vsl-coaches-v2.mp4" aria-label="A four-minute video on adding $20,000 in new sales to your business"></video><button type="button" class="vsl-play" aria-label="Play the video with sound" hidden><span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 2.5v19l16-9.5z"/></svg></span></button></div>'
            f'{c_btn()}</div>'
            '<ul class="ticks"><li>If the promo makes no sales, you owe nothing</li><li>One promo at a time, and you choose after each one whether to run another</li><li>Your only job is reading the emails</li><li>$1.25M+ made from promo emails</li></ul>'
            f'</div>{card}</div></div></section>')


def c_pains(*items):
    return '<ul class="pains">' + "".join(f"<li><b>{a}</b><span>{b}</span></li>" for a, b in items) + "</ul>"


def c_equation():
    parts = (("5,000", "subscribers who chose to hear from you"), ("1 in 100", "of them buys"),
             ("$497", "a program you already sell"))
    ops = '<span class="op" aria-hidden="true">&times;</span>'
    body = ops.join(f'<div class="term"><b>{a}</b><span>{b}</span></div>' for a, b in parts)
    return (f'<div class="equation">{body}<span class="op" aria-hidden="true">=</span>'
            '<div class="term total"><b>$24,850</b><span>from one promo, before anyone new joins your list</span></div></div>')


def c_compare(rows):
    out = "".join(f'<div class="row"><span class="q">{q}</span><span class="no">{a}</span><span class="yes">{b}</span></div>'
                  for q, a, b in rows)
    return ('<div class="ctable"><div class="row th"><span class="q"></span><span class="no">A writer on retainer</span>'
            f'<span class="yes">A Post-paid Promo</span></div>{out}</div>')


def c_stack(*items):
    out = "".join(f'<li><span class="n">{i}</span><div><h3>{a}</h3><p>{b}</p></div></li>' for i, (a, b) in enumerate(items, 1))
    return f'<div class="stack-card"><p class="stack-top">Here is everything you get with one Post-paid Promo</p><ol class="vstack">{out}</ol></div>'


def c_steps(*items):
    out = "".join(f'<li><span class="n">{i}</span><h3>{a}</h3><p>{b}</p></li>' for i, (a, b) in enumerate(items, 1))
    return f'<ol class="timeline">{out}</ol>'


def c_myths(*items):
    out = "".join(f'<div class="myth2"><p class="m">&ldquo;{m}&rdquo;</p><p class="t">{t}</p></div>' for m, t in items)
    return f'<div class="myths2">{out}</div>'


def c_promise():
    lines = ("There is nothing to pay before the promo goes out, with no retainer and no setup fee.",
             "If the promo makes no sales, you owe me nothing at all.",
             "I only earn on sales from my promo while it runs, so every sale after it ends is yours.",
             "Every sale is counted in your own payment and store records, so you see the numbers yourself.")
    li = "".join(f"<li>{x}</li>" for x in lines)
    return ('<div class="promise"><div class="seal" aria-hidden="true"><span>No sales<br>no bill</span></div>'
            f'<div><span class="label">The promise</span><h2>You only pay <em>when you get paid.</em></h2><ul>{li}</ul></div></div>')


def c_fit(no, yes):
    li = lambda xs: "".join(f"<li>{x}</li>" for x in xs)
    return (f'<div class="fit"><div class="col no"><h3>This is not for you if</h3><ul>{li(no)}</ul></div>'
            f'<div class="col yes"><h3>This is for you if</h3><ul>{li(yes)}</ul></div></div>')


def c_close():
    return ('<section class="c-close"><div class="wrap"><span class="label">Two choices</span>'
            '<h2>See what your list can do <em>in the next 10 days.</em></h2>'
            '<p class="lede">Book a free call, and we look at your list and your best-selling program and pick your first promo together.</p>'
            '<div class="choices2"><div class="ch"><span class="label">Choice one</span><h3>Wait for the next launch</h3>'
            '<p>Your list stays quiet, and the money it could make this month stays on the table.</p></div>'
            '<div class="ch go"><span class="label">Choice two</span><h3>Run a promo with no risk</h3>'
            f'<p>I write it, launch it and get paid only from the sales, and if nothing sells, you owe nothing.</p>{c_btn()}</div></div>'
            '<p class="fine nocheck">The $20,000 figure is a goal and depends on your list, your offer and your audience. It is not a guarantee. '
            'The Black Friday numbers above came in over 30 days.</p></div></section>'
            f'<div class="mobile-cta">{c_btn("Book a free call")}</div>')


COACHES = c_hero() + logostrip() + c_sec(
    c_head("Does this sound familiar?", "Your list sits quiet <em>between launches.</em>",
           "You spent years getting thousands of people to subscribe, yet most months that list makes nothing.")
    + '<div class="letter">' + c_pains(
        ("You only email when you launch.", "Your people hear from you a few times a year, so when you finally ask them to buy, many have forgotten why they joined."),
        ("Promos feel pushy to you.", "So you skip them, and the money your subscribers were ready to spend goes to the coach who asked."),
        ("You have no time to write a campaign.", "You coach all week, and a full promo never makes it to the top of your list."),
        ("Every writer wants a retainer.", "You pay first, every month, whether the emails sell or not, so all the risk sits with you."))
    + "<p class=\"after\">None of this means your list is the problem, because a list that already trusts you only needs a real reason to buy and someone to write it.</p></div>"
) + c_sec(
    c_head("What a quiet list costs", "One promo, <em>on paper.</em>", "Here is simple math for a list your size, as an example and not a promise.")
    + c_equation()
    + '<p class="eq-note">Change any number and the math tells the same story, because one promo turns a quiet month into a sales stream your business didn\'t have before.</p>', "dark"
) + c_sec(
    c_head("Introducing", "The Post-paid <em>Promo Campaign.</em>",
           "I come up with the idea, write the campaign and launch it on your email list and socials, and I work on commission only.")
    + c_compare((("When you pay", "Every month, before anything is sent", "Only after the promo makes sales"),
                 ("If it flops", "You still pay the full fee", "You owe nothing"),
                 ("Who carries the risk", "You do", "I do"),
                 ("Your time", "Briefs, edits and chasing", "Read the emails and say yes or no")))
    + '<div class="cta-row">' + c_btn() + "</div>", "mint"
) + c_sec(
    c_head("What you get", "The whole promo, <em>done for you.</em>")
    + c_stack(("The idea", "A real reason for your people to buy this week, built around one program you already sell."),
              ("The research", "Your buyers' own words, pulled from your reviews, comments and client stories, so every email sounds like you."),
              ("The emails and posts", "A warm-up and the main sale, written in your voice and delivered in one Google Doc."),
              ("The launch", "Once you approve the copy, I load it into your email tool and get it live."),
              ("The daily tweaks", "I check each day's numbers while the promo runs and adjust the next email, so you never have to look at a dashboard."),
              ("A page check", "Before the promo starts, I review your sales page so the clicks land somewhere ready to sell."))
) + c_sec(
    c_head("How it runs", "Four steps, and your only job <em>is reading.</em>")
    + c_steps(("We talk", "We go over your list, your best-selling program and your dates on a free call."),
              ("I build it", "Within 5 days of the call, you get the idea and every email to read, and you can say no at any time."),
              ("It runs", "A few warm-up emails wake the list up, then the sale stays open for 5 to 7 days."),
              ("You get paid first", "When it ends, we look at the sales in your own records, and I bill my commission on the cash you collected.")), "mint"
) + c_sec(
    c_head("The proof", "$615,355 from three <em>Black Fridays.</em>",
           "These promos went to a list of coaches at Passion.io, and short promos between launches made another $643,381.")
    + stats(("$615,355", "from three Black Fridays"), ("$256,094", "in 30 days, the record year"), ("$643,381", "from short promos"))
    + '<div class="split mt">' + bars("Black Friday email revenue", [("2023", 168311, "$168,311"), ("2024", 256094, "$256,094"), ("2025", 190950, "$190,950")], "From the Slack message beside this chart.")
    + shot("olly-full.jpg", OLLY_ALT) + '</div>' + action('<a href="/case-studies/coaches/">See the emails in the case study</a>')
) + c_sec(
    c_head("What clients say", "From the people <em>who saw it work.</em>") + coach_reviews()
) + c_sec(
    c_head("Myths busted", "Five reasons coaches <em>skip promos.</em>", "None of them hold up once you look closer.")
    + c_myths(("Promos burn out my list.", "Each email gives people something useful, so even those who don't buy are glad they read it."),
              ("I need a new product first.", "Your birthday, a new bonus or the end of the year is reason enough, and the program stays the same."),
              ("Black Friday is for stores.", "Three Black Fridays sent to a list of coaches made $615,355."),
              ("Good marketing needs a retainer.", "Here you pay nothing upfront, and if the promo sells nothing, you owe nothing."),
              ("It won't sound like me.", "I study your emails, videos and client stories first, and you approve every line before it goes out.")), "mint"
) + c_sec(c_promise() + '<div class="cta-row">' + c_btn() + "</div>", "mint") + c_sec(
    founder("I'm a doctor turned full-time direct response marketer.",
            "At Passion.io, I wrote the Black Friday emails that went to a list of coaches.",
            "I learned that a list does not get tired of good emails, it gets tired of the same email.",
            "So each promo starts with a real reason to buy, and each email gives your people something even if they don't buy.",
            "I only get paid if it works, and that keeps me honest.",
            button=c_btn())
) + c_sec(
    c_head("Is this for you?", "Who <em>this is for.</em>", "A promo needs people who already know and trust you.")
    + c_fit(["You have fewer than 5,000 email subscribers", "You have no program that sells today", "You want someone to build a list from zero"],
            ["You have 5,000+ subscribers who know you", "Your program already sells every month", "You're open to selling to your list in the next 30 days"]), "mint"
) + c_sec(
    c_head("Questions", "What coaches <em>ask first.</em>") + faq(
        ("What does it cost?", "There's nothing to pay upfront, because I take a commission on the sales from the promo, and we go over the numbers on the call."),
        ("What if it makes no sales?", "You owe me nothing."),
        ("Do I have to commit to more than one promo?", "It's one promo under a short written agreement, and if it works for both of us, we can run another, but you're free to say no at any time."),
        ("How are sales tracked?", "Inside the tools you already use, like your payment, store or CRM records, so you see the results yourself."),
        ("Which sales stay mine?", "I only earn on sales from my promo during the promo, so every sale after it ends is yours, and so is every upsell."),
        ("Will this burn out my list?", "No, because each email gives people something, so even those who don't buy are glad they read it."),
        ("What happens on the call?", "We look at your list, your best-selling program and how you promote today, and you leave with a clear plan whether or not we work together."),
        ("How much work is it for me?", "You read the copy and say yes or no, and I handle the rest."),
        ("Do you build sales pages?", "No, I write the promo and review your page, and the page stays yours."),
    )
) + c_close()

# ---------------------------------------------------------------- CASE STUDIES
CASES = hero(
    "Real numbers. Real screens.",
    "The work, <em>with the proof.</em>",
    "Pick your kind of business. Each case study shows what was wrong, what changed and what it made.",
) + trust() + sec(
    head("How to read them", "Each case study runs <em>the same way.</em>", "So you can skim to the part you care about.")
    + steps(("The result", "The number first, with the screen behind it."),
            ("The problem", "What was wrong, in plain words."),
            ("The fix", "What changed, step by step."),
            ("The proof", "The real message or email. No mockups."))
) + sec(
    head("SaaS", "Three wins for <em>one app.</em>", "Passion.io sells an app to coaches. I wrote its emails for two years.")
    + '<div class="cases">' + case(
        "/case-studies/saas/", "olly-kpis.jpg", "$2.4M+", "Passion.io email revenue", "Revenue per lead doubled from $13 to $27 on the same traffic."
    ) + case(
        "/case-studies/webinar/", "buyer-persona-system.png", "$1,115,407", "Webinar follow up emails", "The biggest revenue line, built from customer research."
    ) + case(
        "/case-studies/nurture/", "nurture-email-faq.png", "4x", "Newsletter revenue", "From $9,712 to $42,423 on the same list, with no promos."
    ) + "</div>", "panel", id="saas"
) + sec(
    head("Coaches", "Promos to <em>a list of coaches.</em>", "Black Friday and short promos, from 2023 to 2025.")
    + '<div class="cases two">' + case(
        "/case-studies/coaches/", "bf-day3.png", "$615,355", "Three Black Fridays", "Promo emails to a list of coaches. The 2024 promo was a record."
    ) + case(
        "/case-studies/coaches/", "bf-final.png", "$643,381", "Short promos", "Mini promos to the same list, from 2023 to 2025."
    ) + "</div>", id="coaches"
) + sec(
    head("Ecommerce", "Stores that <em>sell online.</em>", "Readings, lamps and wellness.")
    + '<div class="cases">' + case(
        "/case-studies/ecommerce/", "word:Psychic Sharma", "10% to 34%", "Psychic Sharma open rate", "Same list. Same offers. The writing changed."
    ) + case(
        "", "logo:moonlamp-wordmark.png", "$784K", "The Original Moon Lamp", "Black Friday email revenue from an existing list."
    ) + case(
        "", "word:Oshun", "30+ emails", "Oshun", "A full email system, built from scratch before launch."
    ) + "</div>", "panel", id="ecommerce"
) + sec(
    head("What clients say", "In their <em>own words.</em>") + quotes("matt", "kit", "brain", "ayman", "strat", "copy")
) + (
    '<section class="close"><div class="wrap"><span class="label">Your turn</span><h2>Which one <em>is you?</em></h2>'
    '<p>Pick your business. The next page shows how the fix works for you.</p>' + doors() + "</div></section>"
)


def case_page(pill, h1, sub, cta, stat_items, client, problem, fix_head, fix_items, result, proof, quote_keys, closing):
    """Case study order: result, client, problem, fix, result, proof, next step."""
    out = hero(pill, h1, sub, cta) + sec(stats(*stat_items), "tight")
    out += sec(head("The client", client[0]) + lead_copy(*client[1:]), "panel")
    out += sec(head("The problem", problem[0]) + lead_copy(*problem[1:-1]) + (problem[-1] or ""))
    out += sec(head("The fix", fix_head[0], fix_head[1]) + fix_items, "panel")
    out += sec(head("The result", result[0], result[1]) + result[2])
    out += sec(head("The proof", proof[0], proof[1]) + proof[2], "panel")
    out += sec(head("What the client said", "In their <em>own words.</em>") + quotes(*quote_keys))
    out += closing
    return out


SAAS_CLOSE = two_choice(
    "Find the leak <em>in your business.</em>", BOOK_LINE,
    ("Keep guessing", "Buy more traffic and hope the next month is different."),
    ("Get your leaks by name", "Book a call. In 48 hours you know where the money goes."),
    btn("Book a free audit call", BOOK))

CASE_SAAS = case_page(
    "SaaS case study: Passion.io",
    "Revenue per lead doubled <em>on the same traffic.</em>",
    "Each lead brought in $13. Two years later, each one brought in $27. Email made $2,442,707 along the way.",
    btn("Book a free audit call", BOOK),
    [("$13 to $27", "revenue per lead, 2023 to 2025"), ("$2,442,707", "total email revenue"), ("3.5x", "email revenue from the newsletter")],
    ("An app for <em>coaches.</em>", "Passion.io sells an app to coaches.", "Its founder ran a live workshop each Friday.", "I worked there as senior copywriter and wrote the emails."),
    ("The money sat <em>after the webinar.</em>", "Before the emails changed, the research did. It showed where the money was.",
     "The biggest money sat in the days after a webinar. So I went to work on those emails first.",
     '<div class="narrow mt">' + bars("Email revenue by source", [("Webinar", 1115407, "$1,115,407"), ("Promos", 643381, "$643,381"), ("Black Friday", 615355, "$615,355"), ("Nurture", 68564, "$68,564")]) + "</div>"),
    ("Read the chart, <em>then write.</em>", "Four kinds of research, then three changes to the emails."),
    cards(("Research", "20+ sales calls", "I sat in and took down the words people used."),
          ("Research", "Support tickets", "I read them for the doubts that stop a sale."),
          ("Research", "Two-question emails", "I asked the list, again and again."),
          ("Research", "Friday workshops", "After each one, I logged new pains and doubts."),
          cols="four")
    + '<div class="mt">' + cards(("Change", "Split the list", "People got emails that fit them."),
                                 ("Change", "Sharper message", "It used the customers' own words."),
                                 ("Change", "A voice readers knew", "Every email sounded like the same person."),
                                 mint=True) + "</div>"
    + '<div class="mt">' + shot("buyer-persona-system.png", "The buyer persona document built for Passion.io from sales calls.", "One of the research docs. Each email started here.", big=True) + "</div>",
    ("Each lead became <em>worth twice as much.</em>", "The traffic stayed the same.",
     '<div class="narrow">' + bars("Revenue per lead", [("2023", 13, "$13"), ("2024", 20, "$20"), ("2025", 27, "$27")]) + "</div>"),
    ("The full <em>Slack message.</em>", "Olly's team pulled every number on this page.", OLLY_STATS + '<div class="mt">' + shot("olly-full.jpg", OLLY_ALT, big=True) + "</div>"),
    ("matt",),
    SAAS_CLOSE,
)

CASE_WEBINAR = case_page(
    "SaaS case study: Passion.io",
    "Webinar follow up emails made <em>$1,115,407.</em>",
    "People who watch a webinar have raised a hand. The emails after it are where the sale closes. So that is where I went to work.",
    btn("Book a free audit call", BOOK),
    [("$1,115,407", "from webinar follow up emails"), ("6x", "growth from 2023 to 2024"), ("20+", "sales calls behind the copy")],
    ("A weekly webinar <em>for coaches.</em>", "Passion.io sells an app to coaches.", "Its founder ran a live workshop each Friday. People who watched were close to buying."),
    ("Warm leads, <em>weak follow up.</em>", "People showed up and watched. Then the emails after the webinar had to close the sale.",
     "That week after the webinar was the biggest chance to earn. It needed a plan for each day.", ""),
    ("One job <em>for each day.</em>", "Seven days after each webinar, each with its own email."),
    steps(("Same day", "The first email went out within hours. It took on the top doubt from the live chat."),
          ("Days 2 to 4", "Three emails. Each one explained one feature and tied it to one pain."),
          ("Day 5", "A customer story that matched the reader."),
          ("Days 6 and 7", "A clear deadline and the full bonus list."))
    + '<div class="mt">' + cards(
        ("", "Two follow ups", "Cold traffic and the existing list each got their own."),
        ("", "Swap the weakest", "Each cycle, the weakest email got a new idea from the research."),
        ("", "Test every subject", "Weak subject lines got cut in the same campaign."),
        numbered=True) + "</div>",
    ("It earned more <em>each year.</em>", "2025 is a partial year.",
     '<div class="narrow">' + bars("Webinar follow up revenue", [("2023", 108094, "$108,094"), ("2024", 658024, "$658,024"), ("2025", 349289, "$349,289")]) + "</div>"),
    ("The research and <em>the numbers.</em>", "The research doc behind the emails, and the message with the numbers.",
     '<div class="shots">' + shot("buyer-persona-system.png", "The buyer persona document behind the webinar emails.", "The research doc behind the emails.") + shot("olly-full.jpg", OLLY_ALT, "The full message from Olly's team.") + "</div>"),
    ("matt", "strat"),
    two_choice("Your webinar leads <em>are still on your list.</em>", BOOK_LINE,
               ("Leave them be", "They watched, they left and they forget you."),
               ("Follow up the right way", "Book a call. Find out what your webinar follow up is missing."),
               btn("Book a free audit call", BOOK)),
)

CASE_NURTURE = case_page(
    "SaaS case study: Passion.io",
    "Newsletter revenue grew <em>4x on the same list.</em>",
    "No promos. No sale dates. The list did not grow to do it. The emails changed.",
    btn("Book a free audit call", BOOK),
    [("$9,712", "in 2023"), ("$42,423", "in 2025"), ("24", "kinds of email opening tested")],
    ("A list that <em>read but rarely bought.</em>", "Passion.io sells an app to coaches.", "Its newsletter went out once a week. It made $9,712 in 2023."),
    ("Too few sends, <em>one format.</em>", "One email a week is easy to miss. The same format each week is easy to skip.",
     "The list was fine. It just did not hear from us enough, in enough ways.", ""),
    ("Two changes. <em>That's all.</em>", "No new list. No discount."),
    cards(("", "More sends", "We went from one email a week to two or three. Unsubscribes stayed in the normal range."),
          ("", "New formats", "Stories, reader questions, Reddit notes and customer reviews took turns."),
          cols="two", numbered=True)
    + '<div class="narrow mt">' + lead_copy("First came a story worth reading on its own. Then came a soft plug at the end.", "The product never led. It always closed.") + "</div>",
    ("4x, with <em>no promos.</em>", "Each year, the newsletter made more.",
     '<div class="narrow">' + bars("Newsletter email revenue", [("2023", 9712, "$9,712"), ("2024", 16429, "$16,429"), ("2025", 42423, "$42,423")]) + "</div>"),
    ("A real email and <em>the numbers.</em>", "One of the reader question emails, and the message with the numbers.",
     '<div class="shots">' + shot("nurture-email-faq.png", "A reader question email written for Passion.io.", "One of the reader question emails.") + shot("olly-full.jpg", OLLY_ALT, "The full message from Olly's team.") + "</div>"),
    ("matt", "copy"),
    two_choice("Your newsletter could be <em>a revenue line.</em>", BOOK_LINE,
               ("Keep it as is", "One email a week that people skim and forget."),
               ("Make it pay", "Book a call. Find out what your newsletter could earn."),
               btn("Book a free audit call", BOOK)),
)

CASE_COACH = case_page(
    "Coaches case study: Passion.io",
    "Three Black Friday promos. <em>$615,355.</em>",
    "One list of coaches. One promo window a year. Here is what those emails did, and here are the emails.",
    btn("Book a call", BOOK_COACH),
    [("$256,094", "in 30 days, a record year"), ("11", "emails in the 7 day early access"), ("About $100K", "before any rival sale began")],
    ("A list of <em>coaches.</em>", "Passion.io sells an app to coaches.", "Once a year, the Black Friday promo went to the whole list."),
    ("Every sale opens <em>on the same day.</em>", "Most Black Friday sales open on Friday. By then, inboxes are full of rival offers.",
     "Our people would see every other deal before they saw ours.", ""),
    ("Open early. <em>Give each day a job.</em>", "We opened early for the people on the list. They could buy from us before they saw a single rival offer."),
    steps(("Day 1", "A tease to warm up the list."),
          ("Day 2", "The cart opens, then a new angle on burnout."),
          ("Day 3", "A feature, with keeping clients as the angle."),
          ("Day 4", "The top questions, then a short reminder."))
    + '<div class="mt">' + steps(("Day 5", "A second feature reveal."),
                                              ("Day 6", "Customer wins, then three myths busted."),
                                              ("Day 7", "The close, with all the bonuses laid out.")) + "</div>",
    ("A record <em>in 2024.</em>", "Black Friday email revenue, three years running.",
     '<div class="narrow">' + bars("Black Friday email revenue", [("2023", 168311, "$168,311"), ("2024", 256094, "$256,094"), ("2025", 190950, "$190,950")]) + "</div>"),
    ("The real emails <em>and the numbers.</em>", "Two of the emails, then the message with the numbers.",
     '<div class="shots">' + shot("bf-day3.png", "A Passion.io Black Friday email: early access gone in 3 days.", "Three days to go.")
     + shot("bf-final.png", "A Passion.io Black Friday email: midnight deadline.", "The final day.") + "</div>"
     + '<div class="mt">' + shot("olly-full.jpg", OLLY_ALT, big=True) + "</div>"),
    ("matt", "brain"),
    two_choice("See what a promo can do <em>for your list.</em>", "Book a call. We will look at your list and your offer.",
               ("Wait for next year", "Your list stays quiet until the next launch."),
               ("Run a promo with no risk", "No retainer. No setup fee. You pay only from the sales."),
               btn("Book a call", BOOK_COACH)),
)

CASE_ECOM = case_page(
    "Ecommerce case study: Psychic Sharma",
    "Same list. Same offers. <em>Opens went from 10% to 34%.</em>",
    "Psychic Sharma had a list that barely opened its emails. The writing was the one thing that changed.",
    btn("See the flows and price", FLOWS),
    [("10% to 34%", "top open rate"), ("Under 1% to 3%", "click rate on the best sends"), ("5", "sends in one sprint, each with a new idea")],
    ("Online readings <em>for women 35 to 60.</em>", "This brand sells readings online to women aged 35 to 60.", "Many of them were tired of dating."),
    ("The emails led <em>with the offer.</em>", "Every email opened with the deal. People learned to skip them.",
     "The open rate sat at 10%.", ""),
    ("Lead with a story. <em>Five new ideas.</em>", "The subject lines stopped selling and started to raise a question. The offer came in the last third of each email."),
    cards(("", "Two people, one difference", "A tale of two people with one small difference."),
          ("", "A confession", "A mistake, told as a confession."),
          ("", "A famous name", "A hook about a famous name."),
          ("", "Dating apps", "A take on dating apps that broke the pattern."),
          ("", "The quiet fear", "A quiet email about the fear of being alone."),
          numbered=True),
    ("Opens more <em>than tripled.</em>", "The list, the offers and the platform stayed the same.",
     '<div class="grid two">' + bars("Top open rate", [("Before", 10, "10%"), ("After", 34, "34%")]) + bars("Best click rate", [("Before", 1, "Under 1%"), ("After", 3, "3%")]) + "</div>"),
    ("What it <em>looked like.</em>", "Same list, same offers. Only the writing changed.",
     stats(("10%", "open rate before"), ("34%", "top open rate after"), ("3%", "click rate on the best sends"))),
    ("brain", "kit"),
    two_choice("Get emails that <em>bring buyers back.</em>", "See the flows, the price and the guarantee.",
               ("Keep the same emails", "Same deal up top. Same 10% opens."),
               ("Get the 9 flows", "Written, designed and launched in 6 days, with a refund guarantee."),
               btn("See the flows and price", FLOWS)),
)

# ---------------------------------------------------------------- ABOUT
# Story template: Pixar Story Spine (Kenn Adams, 1991).
ABOUT = hero(
    "The story",
    "Why <em>Retention Rules exists.</em>",
    "I'm a doctor turned full-time direct response marketer. This is why I do this work, and how.",
    btn("Book a free audit call", BOOK),
) + logostrip() + sec(
    founder(*STORY, title="Message from the founder")
) + sec(
    head("The rule", "One rule came with me <em>from medicine.</em>", "Find out what is wrong before you treat it. Every job here runs on it.")
    + METHOD, "panel"
) + sec(
    head("How the work runs", "Four promises <em>on every job.</em>")
    + cards(
        ("", "Research first", "Sales calls, tickets and replies come before a single email is written."),
        ("", "Your voice", "Every email is written to sound like you, in your customers' words."),
        ("", "Numbers checked", "After launch, we look at what each email made."),
        ("", "Your list stays yours", "Everything I write and build belongs to you."),
        cols="four", numbered=True)
) + sec(
    head("The track record", "The numbers <em>so far.</em>", "Every number has a screen behind it.")
    + stats(("$4M+", "in tracked revenue"), ("$2,442,707", "email revenue for one SaaS"), ("100%", "Job Success on Upwork"), ("Certified", "Klaviyo deliverability"), four=True)
    + '<div class="mt">' + shot("olly-full.jpg", OLLY_ALT, "The message that sums it up, from Olly's team at Passion.io.", big=True) + "</div>", "panel"
) + sec(
    head("What clients say", "Read the <em>real reviews.</em>") + quotes("matt", "kit", "brain", "ayman")
) + sec(
    head("Fit", "Who <em>this is for.</em>")
    + compare("Not a fit", ["No sales yet", "No list and no customers", "Agencies"],
              "A good fit", ["$250K to $1M a year", "SaaS, ecommerce and coaches", "A proven offer and a list"]), "panel"
) + two_choice(
    "See where <em>you are losing money.</em>", BOOK_LINE,
    ("Keep buying traffic", "Pay for new leads and hope they stick this time."),
    ("Find the leak first", "Book a call. In 48 hours you get 3 to 5 leaks by name."),
    btn("Book a free audit call", BOOK),
)

NOT_FOUND = hero(
    "Page not found",
    "This page <em>moved.</em>",
    "Pick your business and you will find what you came for.",
) + sec(doors())


PAGES = {
    "/": ("Retention Rules", "Most growth comes from the customers you already have. Retention Rules helps businesses at $250K to $1M a year earn more from the leads and customers they already paid for.", HOME, None),
    "/saas/": ("Retention for SaaS", "Retention Rules finds where your SaaS users drop off and writes the emails that bring them back. Within 48 hours, you get a list of 3 to 5 places you are losing money.", SAAS, BOOK),
    "/coaches/": ("Post-paid Promo Campaigns for Coaches", "For coaches with 5,000+ email subscribers: turn your audience and email list into consistent revenue with a Post-paid Promo Campaign, and only pay from what it sells.", COACHES, COACH_FORM),
    "/case-studies/": ("Case Studies", "SaaS, ecommerce and coaching case studies from Retention Rules, with the numbers and the screens behind them.", CASES, None),
    "/case-studies/saas/": ("Passion.io Case Study", "How Passion.io took revenue per lead from $13 to $27 on the same traffic, with $2,442,707 in email revenue.", CASE_SAAS, BOOK),
    "/case-studies/webinar/": ("Webinar Follow Up Case Study", "How webinar follow up emails brought in $1,115,407 at Passion.io.", CASE_WEBINAR, BOOK),
    "/case-studies/nurture/": ("Newsletter Revenue Case Study", "How newsletter revenue grew 4x on the same list at Passion.io, with no promos.", CASE_NURTURE, BOOK),
    "/case-studies/coaches/": ("Black Friday Case Study", "Three Black Friday promos brought in $615,355 from a list of coaches at Passion.io.", CASE_COACH, BOOK_COACH),
    "/case-studies/ecommerce/": ("Psychic Sharma Case Study", "Same list, same offers. How Psychic Sharma took its open rate from 10% to 34%.", CASE_ECOM, None),
    "/about/": ("The Story", "I left medicine in 2019. One rule came with me. It is the rule behind every job at Retention Rules.", ABOUT, BOOK),
}

REDIRECTS = {
    "/ecommerce/": (FLOWS, "Retention Rules for Ecommerce"),
    "/newsletter/": (LETTERS, "Retention Rules Newsletter"),
}

# Old abdurrub.com URLs and where each one lands. Written to _abdurrub-redirects/
# and only copied over the abdurrub-com repo at go-live. CSOS, creative strategy,
# survey and story template pages are left alone on purpose.
OLD_MAP = {
    "/": "/",
    "/about/": "/about/",
    "/contact/": "/",
    "/work/": "/case-studies/",
    "/work-with-me/": "/",
    "/blog/": LETTERS,
    "/email-marketing/": "/saas/",
    "/email-marketing/passion-io/": "/case-studies/saas/",
    "/email-marketing/osum/": "/saas/",
    "/dtc/": FLOWS,
    "/dtc/qualify/": FLOWS + "qualify/",
    "/dtc-retention/": FLOWS,
    "/dtc-retention/moon-lamp/": "/case-studies/#ecommerce",
    "/dtc-retention/oshun/": "/case-studies/#ecommerce",
    "/dtc-retention/psychic-sharma/": "/case-studies/ecommerce/",
    "/product-marketing/": "/case-studies/saas/",
    "/productmarketing/": "/case-studies/saas/",
    "/product-marketing/black-friday/": "/case-studies/coaches/",
    "/product-marketing/blogs/": "/case-studies/saas/",
    "/product-marketing/cross-functional/": "/case-studies/saas/",
    "/product-marketing/customer-research/": "/case-studies/saas/",
    "/product-marketing/dogfooding/": "/case-studies/saas/",
    "/product-marketing/funnel-intent/": "/case-studies/saas/",
    "/product-marketing/notion-system/": "/case-studies/saas/",
    "/product-marketing/nurture-revenue/": "/case-studies/nurture/",
    "/product-marketing/positioning-pivot/": "/case-studies/saas/",
    "/product-marketing/webinar-followups/": "/case-studies/webinar/",
    "/product-marketing/youai-launch/": "/case-studies/saas/",
}


def write(path, text):
    out = ROOT / path.strip("/") / "index.html" if path != "/" else ROOT / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")


def plain_copy(html_text):
    """Page copy for the grade check: no quotes from others, no fine print, no nav."""
    s = re.sub(r"(?is)<(blockquote|cite)\b.*?</\1>", " ", html_text)
    s = re.sub(r'(?is)<p class="fine nocheck">.*?</p>', " ", s)
    s = re.sub(r"(?i)</(p|h1|h2|h3|li|div|td|th|strong|b)>", ". ", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = htmllib.unescape(s)
    s = re.sub(r"(\.\s*){2,}", ". ", s)
    s = re.sub(r"[?!]\s*\.", "?", s)
    return re.sub(r"[ \t]+", " ", s)


def main():
    failed = False
    for path, (title, desc, body, book) in PAGES.items():
        write(path, page(path, title, desc, body, book))
        copy = plain_copy(body)
        if FK_TOOL.exists():
            res = subprocess.run([sys.executable, str(FK_TOOL)], input=copy, text=True, capture_output=True)
            first = res.stdout.strip().splitlines()[0] if res.stdout.strip() else ""
            print(f"{path:28} {first}")
            if res.returncode:
                failed = True
                print(res.stdout)
        for bad in ("—", "–"):
            assert bad not in body, f"dash in {path}"
    for path, (target, title) in REDIRECTS.items():
        write(path, redirect(target, title))

    (ROOT / "404.html").write_text(page("/404/", "Page moved", "Retention Rules", NOT_FOUND).replace(
        '<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex">'), encoding="utf-8")
    urls = "".join(f"<url><loc>{SITE}{p}</loc></url>" for p in PAGES)
    (ROOT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")

    # Prepared for go-live only. Not part of the published site.
    old_root = ROOT.parent / "RetentionRules-Main-Site-abdurrub-redirects"
    for old, new in OLD_MAP.items():
        target = new if new.startswith("http") else SITE + new
        out = old_root / old.strip("/") / "index.html" if old != "/" else old_root / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(redirect(target, "Retention Rules"), encoding="utf-8")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
