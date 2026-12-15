#!/usr/bin/env python3
"""Builds the workshop funnel: /workshop/, /workshop/thank-you/ and /workshop/call/.
Run: python3 _build/workshop.py

Copy lives in this file, the same way the main site's copy lives in build.py.
Anything in [square brackets] is a placeholder to fill before launch.
The pages are noindex and stay out of the nav and sitemap until launch.
"""
import datetime as dt
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

# ------------------------------------------------------------------ SETTINGS
WORKSHOP = "The Warm-List Promo Workshop"   # name options are in the offer doc
METHOD = "10-Day Promo Sprint"
HOST = "Muddassir Abdur Rub"
DAY = "[Thursday, January 14]"               # placeholder date
DAY_SHORT = "[January 14]"
TIME = "[12 to 2 PM ET]"
START_ISO = "2027-01-14T17:00:00Z"           # drives the countdown and the calendar file
LENGTH_HOURS = 2
PRICE_STD, PRICE_VIP, UPGRADE = 47, 97, 50
WHOP_STD = "[WHOP STANDARD CHECKOUT LINK]"   # paste the Whop links here
WHOP_VIP = "[WHOP VIP CHECKOUT LINK]"
WHOP_UPGRADE = "[WHOP VIP UPGRADE LINK]"
WHOP_PLAN_STD = "[WHOP STANDARD PLAN ID]"     # plan ids for the checkout built into /workshop/checkout/
WHOP_PLAN_VIP = "[WHOP VIP PLAN ID]"
FORM_ENDPOINT = "[FORM ENDPOINT]"            # where opt-ins and answers are sent
SUPPORT = "[support email]"
SENDER = "[sender email]"
BOOK_COACH = "https://calendar.app.google/AQSuMFqLSSZbnqQTA"
VSL_EMBED = ""                               # paste the video embed URL here
SEATS = "[100]"                              # live seats, a real cap (for example your Zoom limit)
NEXT_RUN = "[April 2027]"                    # the earliest the next workshop could run


# ------------------------------------------------------------------ BUILDING BLOCKS
def checks(*items, cls="checks"):
    return f'<ul class="{cls}">' + "".join(f"<li>{x}</li>" for x in items) + "</ul>"


def timer(label="Workshop starting in..."):
    cell = lambda k, n: f'<div><b data-{k}>00</b><span>{n}</span></div>'
    return (f'<div class="countdown"><p>{label}</p><div class="timer" role="timer" aria-label="{label}">'
            + cell("d", "Days") + cell("h", "Hours") + cell("m", "Min") + cell("s", "Sec") + "</div></div>")


def cta(main, small="", ticket="vip"):
    s = f"<small>{small}</small>" if small else ""
    return f'<a class="cta" href="#tickets" data-open="{ticket}"><span class="main">{main}</span>{s}</a>'


def ghost(main, small="", ticket="std"):
    s = f"<small>{small}</small>" if small else ""
    return f'<a class="ghost-cta" href="#tickets" data-open="{ticket}"><span>{main}</span>{s}</a>'


def head(label, h2, sub=""):
    s = f"<p>{sub}</p>" if sub else ""
    return f'<div class="head"><span class="eyebrow">{label}</span><h2>{h2}</h2>{s}</div>'


def vsl():
    if VSL_EMBED:
        inner = f'<iframe src="{VSL_EMBED}" title="Workshop video" allow="autoplay; fullscreen" allowfullscreen></iframe>'
    else:
        inner = '<div class="vsl-play" aria-hidden="true"></div><p class="vsl-note">Video sales letter goes here</p>'
    return f'<div class="vsl"><div class="vsl-inner">{inner}</div></div>'


def win(who, title, proof="", caption="", text=False):
    """A proof card. proof is an image file, 'link:file' for a text card that opens the
    screenshot, or '' when the screenshot still needs adding."""
    if proof.startswith("link:"):
        f = proof[5:]
        body = f'<small>From the same numbers message. <a href="/images/proof/{f}" target="_blank" rel="noopener" style="display:inline;border:0">See the screenshot</a></small>'
    elif proof:
        body = (f'<a href="/images/proof/{proof}" target="_blank" rel="noopener">'
                f'<img src="/images/proof/{proof}" alt="Screenshot showing {title}" loading="lazy"></a>')
        if caption:
            body += f"<small>{caption}</small>"
    elif text:
        body = f"<small>{caption}</small>" if caption else ""
        return f'<figure class="win text"><span class="who">{who}</span><h3>{title}</h3>{body}</figure>'
    else:
        body = '<div class="todo">Screenshot goes here</div>'
        if caption:
            body += f"<small>{caption}</small>"
    return f'<figure class="win"><span class="who">{who}</span><h3>{title}</h3>{body}</figure>'


def shell(path, title, desc, main, with_optin=False):
    optin = OPTIN if with_optin else ""
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{title} | Retention Rules</title>
<meta name="description" content="{desc}">
<meta property="og:site_name" content="Retention Rules">
<meta property="og:type" content="website">
<meta property="og:url" content="https://retentionrules.com{path}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://retentionrules.com/images/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="/images/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/workshop.css">
</head>
<body data-start="{START_ISO}" data-endpoint="{FORM_ENDPOINT}" data-vip="{WHOP_VIP}" data-std="{WHOP_STD}" data-book="{BOOK_COACH}" data-plan-vip="{WHOP_PLAN_VIP}" data-plan-std="{WHOP_PLAN_STD}">
<header class="topbar"><div class="wrap"><a class="brand" href="/"><img src="/images/rr-mark.png" alt="" width="36" height="36">Retention Rules</a></div></header>
<main>
{main}
</main>
{FOOT}
{optin}
<script src="/js/workshop.js" defer></script>
</body>
</html>
'''


FOOT = f'''<footer class="foot"><div class="wrap">
<a class="brand" href="/"><img src="/images/rr-mark.png" alt="" width="36" height="36">Retention Rules</a>
<p><strong style="color:#fff">Results disclaimer.</strong> The results on this page come from real client work. They are not typical, and they are not a promise of what you will make. Your results will differ, because they depend on your list, your offer, your market and your timing. What worked in the past may not work for you.</p>
<p>This site is not part of the Facebook website or Meta Platforms, Inc. Facebook is a trademark of Meta Platforms, Inc.</p>
<p>&copy; 2026 Abdurrub LLC. All rights reserved. <a href="[privacy policy link]" style="color:#5fe3d2">Privacy policy</a> &middot; <a href="[terms link]" style="color:#5fe3d2">Terms</a></p>
</div></footer>'''

OPTIN = f'''<dialog class="optin" id="optin" aria-labelledby="optin-title">
<div class="optin-inner">
<button class="x" type="button" aria-label="Close">&times;</button>
<span class="eyebrow">{WORKSHOP}</span>
<h2 id="optin-title">Save your seat</h2>
<p class="when-line">{DAY} &middot; {TIME} &middot; Live on Zoom &middot; <span data-ticket-name>VIP ticket</span></p>
<div class="steps-bar"><div class="labels"><span class="on">Step 1: Your details</span><span>Step 2: Checkout</span></div><div class="track"><i style="width:50%"></i></div></div>
<form novalidate>
<input type="hidden" name="ticket" value="vip">
<div class="field"><label for="o-name">Full name</label><input id="o-name" name="name" autocomplete="name" placeholder="First and last name" required></div>
<div class="field"><label for="o-email">Email address</label><input id="o-email" name="email" type="email" autocomplete="email" placeholder="you@example.com" required></div>
<div class="field"><label for="o-list">How many people are on your email list?</label>
<select id="o-list" name="list_size" required><option value="">Choose one</option><option value="under-2k">Under 2,000</option><option value="2k-5k">2,000 to 5,000</option><option value="5k-20k">5,000 to 20,000</option><option value="20k+">Over 20,000</option></select></div>
<div class="field"><label for="o-phone">Phone number (optional, for a reminder text)</label><input id="o-phone" name="phone" type="tel" autocomplete="tel" placeholder="+1 201 555 0123"></div>
<button class="cta" type="submit"><span class="main">Continue to checkout</span></button>
<p class="fine">We'll email your Zoom link and reminders. If you add your phone, we may text you a reminder before the workshop. Reply STOP to opt out of texts, or use the link in any email to unsubscribe. See our <a href="[privacy policy link]">privacy policy</a>.</p>
</form>
</div>
</dialog>'''


# ------------------------------------------------------------------ SALES PAGE
TICKET_SMALL_VIP = f"VIP ${PRICE_VIP} &middot; Live + lifetime replay + full toolkit + ${PRICE_VIP} credit"
TICKET_SMALL_STD = f"Standard ${PRICE_STD} &middot; Live + 7-day replay + planner"

HERO = f'''<section class="hero"><div class="wrap">
<p class="pill"><span class="dot"></span>For coaches with around 5,000 email subscribers or more, an offer that already sells and a business built on content, not ads</p>
<h1>Make an extra $20,000 from your email list within 10 days, <em>or get your ticket back and a free promo plan.</em></h1>
<p class="sub">In one {LENGTH_HOURS}-hour live workshop, you build a 10-day promo for the list you already have with the <strong>{METHOD}</strong>, so you can start sending it on Monday. You don't need ads, new content or a new course to do it.</p>
<p class="when-pill">Live on Zoom &middot; {DAY} &middot; {TIME}</p>
{vsl()}
<div class="cta-row">{cta("Save my seat", ticket="vip")}</div>
<p class="scarcity"><span class="dot"></span>Only {SEATS} live seats, and the next workshop won't run before {NEXT_RUN}</p>
<div class="trustline"><span>$4M+ from email for coaches and creators</span><span>No ads or new content needed</span><span>$20K in 10 days or your money back</span></div>
<p class="lede">Our emails have made $4M for coaches and creators like you. In this workshop you'll learn the exact process behind those numbers, and watch me pull up real coaching emails on screen and rebuild quiet newsletters into 10-day promos that subscribers actually buy from, even if your list hasn't bought anything in months.</p>
{timer()}
<p class="host">Hosted live by <strong>{HOST}</strong> (Founder, Retention Rules &middot; $4M+ in tracked email revenue using this exact process)</p>
<div class="hero-points">{checks(
    "<strong>Real promo teardowns, live:</strong> I'm pulling up real emails from coaches, course creators and membership owners, and rebuilding their offers, subject lines and send plans on screen.",
    "<strong>Built for the list you already have:</strong> It works on Kit, Kajabi, Klaviyo, GoHighLevel or any email tool, whether you have 5,000 subscribers or 50,000, and whether you're stuck at $50K a month or your last launch did half of the one before.",
    "<strong>Leave with a 10-day plan you can start on Monday:</strong> Follow along and you'll walk out with your offer, your angle and your 10 days of emails mapped out. If the promo doesn't bring in $20,000 within 10 days, the guarantee below has you covered.")}</div>
</div></section>'''

DIAGNOSIS = f'''<section class="band mint"><div class="wrap">
{head("The wrong diagnosis", "You don't have an audience problem. You have a <em>sleeping list</em> problem.")}
<div class="prose">
<p>Most coaches I talk to have already done the hard part. They have around 5,000 subscribers, an offer that has sold, a business doing somewhere near $50K a month and a newsletter that goes out most weeks.</p>
<p>Here's what happened when coaches and creators like them started treating the list as a sales channel and not just a newsletter:</p>
</div>
<div class="mid"><div class="stat-row">
<div class="stat-card"><b>$2,400,000+</b><span>generated from email for one coach, with the screenshot further down this page.</span></div>
<div class="stat-card"><b>$84,982</b><span>for a breathwork coach on one Black Friday, from her $3,000 offer.</span></div>
<div class="stat-card"><b>$40,000+</b><span>for a CSA trauma coach from a list of only 1,500 subscribers.</span></div>
</div></div>
<div class="prose">
<p>None of these lists doubled overnight, and the subscribers were the same people who had been reading the newsletter for months. What changed was what the emails asked them to do.</p>
<p>Now look at what almost every coach does instead:</p>
{checks(
    "<strong>Their last launch did half of the one before &rarr;</strong> so they post more content and chase new followers to refill the list.",
    "<strong>Their open rates slide &rarr;</strong> so they send less often, and the list goes even colder.",
    "<strong>Sales go quiet between launches &rarr;</strong> so they build a brand new course nobody asked for.",
    "<strong>They finally run a promo &rarr;</strong> so they send &ldquo;50% off&rdquo; three times and teach the list to wait for the next discount.", cls="crosses")}
<p><strong>Here is the blunt truth:</strong></p>
<div class="callout"><p>Growing a list you never sell to just means you <em>work twice as hard for the same money.</em></p></div>
<p>Here's the maths on a list of 5,000. An extra $20,000 works out to $4 per subscriber, which is just ten sales of a $2,000 program, or one buyer for every 500 people who already open your emails.</p>
<p>Almost every coach runs their list like a <strong>newsletter</strong>: helpful emails, a launch once or twice a year, and long months in between where thousands of people who already trust them hear about nothing they can buy.</p>
<p>A newsletter keeps a list warm. <strong>A warm list only buys when it gets one clear offer, a real reason to act this week, and ten days of emails that sound like you.</strong></p>
<p>Fix that one bottleneck, and the rest of your business gets easier:</p>
{checks(
    "Your list starts paying you inside 10 days, without more content, a new course or a new funnel.",
    "Launch months stop being the only good months on your calendar.",
    "You stop discounting to get sales, and start selling with bonuses and real deadlines.")}
</div>
</div></section>'''

SITUATIONS = f'''<section class="band"><div class="wrap">
{head("Who this is for", "Built for three <em>specific situations</em>")}
<div class="grid3">
<article class="situ"><span class="num">1</span><h3>The coach with a big list and a quiet inbox</h3>
<p>You have around 5,000 subscribers or more, you send a newsletter most weeks, and people reply to say they love it. <strong>The problem:</strong> almost nobody buys from it, and the list only makes money when you launch.</p>
<p class="change"><strong>What changes:</strong> You'll see how to turn the newsletter you already send into a 10-day promo for an offer your list has already bought, so the same readers start paying you.</p></article>
<article class="situ"><span class="num">2</span><h3>The creator stuck between launches</h3>
<p>Your launches work, and a good month can bring in $50K or more. <strong>The problem:</strong> every launch takes months to build, the months in between start from zero, and your revenue looks like a heart monitor instead of a line.</p>
<p class="change"><strong>What changes:</strong> You'll learn how to run a short promo in any month of the year, so the gaps between launches start paying for themselves.</p></article>
<article class="situ"><span class="num">3</span><h3>The expert who hates sounding salesy</h3>
<p>You've seen promos that read like a used car ad and you don't want your name on one. <em>&ldquo;Will people unsubscribe? Will a discount cheapen my program? What if my list is tired of hearing from me?&rdquo;</em></p>
<p class="change"><strong>What changes:</strong> You'll get the education-first email structure, the bonus instead of discount rule and the send plan that sell without cheapening your brand or burning out your list.</p></article>
</div>
</div></section>'''

TEARDOWN = f'''<section class="band mint-full teardown"><div class="wrap">
{head("Live teardowns", "Watch live promo <em>teardowns</em>")}
<div class="prose">
<p>When you watch me pull up a real coach's emails, show why the list isn't buying, and rebuild the promo live into something subscribers would act on this week, you can't unsee it. You'll spot the leaks in your own emails right away.</p>
<p>The whole purpose of this workshop is to show you, on a fundamental level, what will and will not get a warm list to buy.</p>
</div>
</div></section>'''

LEARN = f'''<section class="band"><div class="wrap">
{head("What you'll learn", f"Exactly what we're covering live on <em>{DAY_SHORT}</em>")}
<div class="hours">
<div class="hour"><div class="chip"><b>Hour 1</b><span>of {LENGTH_HOURS} &middot; Live</span></div><div>
<h3>The sleeping list diagnostic and the {METHOD}</h3>
<ul class="checks">
<li><strong>Newsletter vs. promo:</strong> Why two coaches with the same list size can see a 10x gap in what their list pays them.</li>
<li><strong>The 4 steps of the {METHOD}:</strong>
<ol>
<li><strong>Pick:</strong> How to choose the one offer your list can buy inside 10 days, and why long-lead offers like a retreat six months away stay out of your first promo.</li>
<li><strong>Prime:</strong> The two or three warm-up emails that tell a story, name the problem and get your list leaning in, so day one lands on people who are already curious.</li>
<li><strong>Pitch:</strong> How to run 5 to 7 days where every email has one job, the outcome shows up at the key moments, and from day two the call to action comes early.</li>
<li><strong>Pivot:</strong> How yesterday's opens, clicks and sales write today's email, and what to use in place of a deadline when you don't have one.</li>
</ol></li>
<li><strong>The list readiness check:</strong> How to tell if your list is ready for a promo this month, and what to fix first if it isn't.</li>
</ul></div></div>
<div class="hour"><div class="chip"><b>Hour 2</b><span>of {LENGTH_HOURS} &middot; Live</span></div><div>
<h3>Live promo teardowns and your 10-day plan</h3>
<p class="note">(Built around the questions coaches ask me most on sales calls)</p>
<p class="muted">I'm pulling up <strong>real emails from coaches and creators found in the wild</strong>, right on screen, showing why each list isn't buying, and rebuilding the promo live across the most common models:</p>
{checks(
    "<strong>A course creator's launch emails &rarr;</strong> Rebuilt into a 10-day promo that runs between launches.",
    "<strong>A high-ticket coach who sells on calls &rarr;</strong> Turned into a promo that books calls from the existing list.",
    "<strong>A membership or community &rarr;</strong> Rebuilt into a yearly plan push that brings in cash upfront.",
    "<strong>A newsletter that never sells &rarr;</strong> Reshaped so the story emails lead to one offer.",
    "<strong>A discount-only Black Friday blast &rarr;</strong> Rebuilt with bonuses and a real deadline, so the program never looks cheap.")}
<p class="finish">We'll finish with the <strong>10-Day Promo Planner</strong>, so you leave with your offer, your angle and your send plan mapped out, ready to start writing the next morning.</p>
</div></div>
</div>
</div></section>'''

WINS = f'''<section class="band mint"><div class="wrap">
{head("Proof", "What happens when coaches finally <em>sell to their list</em>", "Here are some of the results our emails have generated for coaches and creators.")}
<div class="wall">
{win("A screenshot from a coach himself", "Over $2,400,000 generated for a coach from email", "olly-kpis.jpg", "His own summary of the numbers, sent to me directly.")}
{win("Breathwork coach", "A breathwork coach generated $84,982 on this Black Friday", "", "We promoted her $3,000 offer to her list.", text=True)}
{win("CSA trauma coach", "40,000+ USD generated from a list of 1,500 subscribers", "", "Proof that a smaller list can still pay when the promo is right.", text=True)}
{win("The full breakdown", "A Black Friday promo made $256,000 for a creator", "olly-full.jpg", "The full numbers behind it, year by year.")}
{win("Ecom coach", "A Halloween promo made $38,000 for an ecom coach", "", "One short seasonal promo to a warm list.", text=True)}
{win("SaaS coach", "Promos made $168,000 for a SaaS coach", "", "Short promos between launches, to the same list.", text=True)}
{win("Across our clients", "Promos like these made over $1.2 million in two years", "", "The same 10-day structure you'll learn in this workshop.", text=True)}
</div>
</div></section>'''

TICKETS = f'''<section class="band mint-full" id="tickets"><div class="wrap">
{head("Choose your ticket", f"Two ways to attend on <em>{DAY_SHORT}</em>")}
<p class="when"><strong>Date:</strong> {DAY} &middot; <strong>Time:</strong> {TIME} (live on Zoom)</p>
<div class="tickets">
<article class="ticket best"><span class="flag">BEST VALUE</span>
<div class="price"><b>${PRICE_VIP}</b><h3>VIP</h3></div>
{checks(
    f"{LENGTH_HOURS}-hour live workshop with {HOST.split()[0]}",
    "The 10-Day Promo Planner (a one-page plan for your promo)",
    "<strong>Lifetime replay</strong> of the full workshop",
    "Slides and a searchable transcript",
    "<strong>The 10-day promo email skeleton</strong> (every email in the sprint, with its job and when it goes out)",
    "<strong>The subject line bank</strong> (subject lines from promos that sold, sorted by day)",
    "The daily numbers checklist (what to check each morning, and what to change)",
    f"<strong>${PRICE_VIP} credit</strong> (your VIP ticket credited toward your first done-for-you promo if you start within [30] days)")}
<div class="buy">{cta("Join the workshop", TICKET_SMALL_VIP, "vip")}</div>
</article>
<article class="ticket">
<div class="price"><b>${PRICE_STD}</b><h3>Standard</h3></div>
{checks(
    f"{LENGTH_HOURS}-hour live workshop with {HOST.split()[0]}",
    "The 10-Day Promo Planner (a one-page plan for your promo)",
    "<strong>7-day replay</strong> of the full workshop")}
<ul class="crosses" aria-label="Not included with Standard"><li>Slides and a searchable transcript</li><li>The 10-day promo email skeleton</li><li>The subject line bank</li><li>The daily numbers checklist</li><li>${PRICE_VIP} credit</li></ul>
<div class="buy">{ghost("Join the workshop", TICKET_SMALL_STD, "std")}</div>
</article>
</div>
</div></section>'''

FAQS = [
    ("Will you review my own list or promo, on the call or if I buy VIP?",
     f"Not one to one, because individual reviews would slow the workshop down for everyone. I'll rebuild real promos live instead, and most people see their own list in at least one of them. At the end I'll explain how my team can run a promo for you, and VIP buyers get their ${PRICE_VIP} credited toward it."),
    ("So you are going to pitch something at the end?",
     "Yes, for a few minutes. Some coaches would rather have us write and run the promo for them, so I'll explain how that works and who it's for. If that's not you, leave after the training and keep everything that comes with your ticket."),
    ("How long can I watch the replay?",
     "Standard tickets get 7 days of replay access from the day it's posted. VIP tickets get lifetime access, plus the slides, the transcript and the full toolkit."),
    ("My list is on the small side. Is this still for me?",
     "This workshop is built for coaches with around 5,000 subscribers and an offer that has sold before. If you have 2,000 to 5,000, the steps still work the same way, and one of our coaches made over $40,000 from a list of 1,500. Hour 1 shows you how to tell if your list is ready for a promo this month."),
    ("I already launch a few times a year. What's new here?",
     "A launch takes months to build. This is a short promo you can run in any month, to the list you already have, between launches. It's the part of the calendar most coaches leave empty."),
    ("Will this work on my email platform?",
     "Yes. Kit, Kajabi, Klaviyo, GoHighLevel, Mailchimp, ActiveCampaign or anything else that sends email. The sprint is about what you send and when, not the tool you send it from."),
    ("I live outside the US. Does this still apply to me?",
     "Yes. Your list lives in your inbox, not in a country. The workshop runs in English at a time that works for the US and Europe, and the replay covers every other time zone."),
]

GF = f'''<section class="band"><div class="wrap"><div class="gf">
<div class="guarantee"><div class="seal">$20K<br>or refund</div><span class="eyebrow">Better than no risk</span>
<h2>The $20K in 10 days, <em>keep everything</em> guarantee</h2>
<p>Join live or watch the replay with either ticket, then send the promo you build within 30 days. If it doesn't bring in an extra $20,000 within 10 days of your first email, email <a href="mailto:{SUPPORT}">{SUPPORT}</a> with your numbers and you get three things:</p>
<ul class="g-list"><li>Every cent of your ticket back.</li><li>You keep the full toolkit, the templates and the replay.</li><li>I get on a free 1:1 call with you and plan your next promo myself.</li></ul>
<p>Not sure the day after the workshop? Email within 7 days for a full refund, and nobody will ask you why.</p>
<p>(You're joining a workshop about selling to people who already trust you. If I didn't back my own offer, you shouldn't trust a word I say.)</p></div>
<div class="faq-head"><span class="eyebrow">FAQ</span><h2>Frequently asked <em>questions</em></h2>
<div class="faq">''' + "".join(
    f'<details{" open" if i == 0 else ""}><summary>{i + 1}. &ldquo;{q}&rdquo;</summary><p>{a}</p></details>'
    for i, (q, a) in enumerate(FAQS)) + '''</div></div>
</div></div></section>'''

CLOSE = f'''<section class="close"><div class="wrap">
<span class="eyebrow" style="color:#5fe3d2">Two choices</span>
<h2>One promo to your list can pay for <em>your whole quarter.</em></h2>
<div class="choices">
<div class="choice"><span class="eyebrow">Choice one</span><h3>Keep feeding the list</h3><p>Spend the next six months posting more content, chasing new followers and building the next course, while the 5,000 people who already trust you hear about nothing they can buy.</p></div>
<div class="choice go"><span class="eyebrow">Choice two</span><h3>Sell to the list you have</h3><p>Spend {LENGTH_HOURS} focused hours on {DAY_SHORT} learning the exact {METHOD} that turns the list you already have into a sales event, and leave with your 10-day plan.</p></div>
</div>
<p class="date">{DAY} &middot; {TIME} &middot; Live on Zoom &middot; Only {SEATS} live seats</p>
<div class="duo">{cta("Join the workshop", TICKET_SMALL_VIP, "vip")}{ghost("Join the workshop", TICKET_SMALL_STD, "std")}</div>
{timer()}
</div></section>'''

SALES = HERO + DIAGNOSIS + SITUATIONS + TEARDOWN + LEARN + WINS + TICKETS + GF + CLOSE


# ------------------------------------------------------------------ THANK YOU PAGE
start = dt.datetime.strptime(START_ISO, "%Y-%m-%dT%H:%M:%SZ")
end = start + dt.timedelta(hours=LENGTH_HOURS)
gfmt = lambda d: d.strftime("%Y%m%dT%H%M%SZ")
GCAL = ("https://calendar.google.com/calendar/render?action=TEMPLATE&amp;text="
        + WORKSHOP.replace(" ", "+") + f"&amp;dates={gfmt(start)}/{gfmt(end)}"
        + "&amp;details=Your+Zoom+link+is+in+your+confirmation+email.")
ICS = "\r\n".join([
    "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Retention Rules//Workshop//EN", "BEGIN:VEVENT",
    f"UID:warm-list-workshop-{gfmt(start)}@retentionrules.com", f"DTSTAMP:{gfmt(start)}",
    f"DTSTART:{gfmt(start)}", f"DTEND:{gfmt(end)}", f"SUMMARY:{WORKSHOP}",
    "DESCRIPTION:Your Zoom link is in your confirmation email.", "END:VEVENT", "END:VCALENDAR", ""])

THANKS = f'''<section class="hero"><div class="wrap">
<p class="pill"><span class="dot"></span>Your seat is saved</p>
<h1>You're in. Three quick steps to <em>get the most out of it.</em></h1>
<p class="lede">Your receipt and Zoom link are on their way to your inbox. These three steps take about three minutes, and they make sure you leave the workshop with a 10-day promo plan built for your own list.</p>
<div class="progress-card"><div class="labels"><span class="done">Ticket</span><span class="now">Calendar</span><span>5 questions</span><span>Inbox</span></div><div class="track"><i style="width:25%"></i></div></div>
</div></section>
<section class="band mint" style="padding-top:64px"><div class="wrap"><div class="tasks">
<article class="task"><span class="n">1</span><div><h3>Put it on your calendar</h3>
<p>{DAY} &middot; {TIME} &middot; Live on Zoom. Show up live if you can, because the teardowns are where most of the ideas come from, and you can ask your questions as we go.</p>
<div class="row"><a class="ghost-cta" href="{GCAL}" target="_blank" rel="noopener"><span>Add to Google Calendar</span></a><a class="ghost-cta" href="/workshop/workshop.ics" download><span>Add to Apple or Outlook</span></a></div></div></article>
<article class="task"><span class="n">2</span><div><h3>Answer 5 quick questions about your list</h3>
<p>I use your answers to pick the promos I tear down live, so the examples look like your business and your list, not someone else\'s.</p>
<form id="prep-form" class="mt" novalidate style="margin-top:18px">
<div class="two-col">
<div class="field"><label for="p-email">Email you signed up with</label><input id="p-email" name="email" type="email" autocomplete="email" required></div>
<div class="field"><label for="p-list">Email list size</label><select id="p-list" name="list_size"><option value="">Choose one</option><option>Under 2,000</option><option>2,000 to 5,000</option><option>5,000 to 20,000</option><option>Over 20,000</option></select></div>
<div class="field"><label for="p-tool">Email platform</label><select id="p-tool" name="platform"><option value="">Choose one</option><option>Kit</option><option>Kajabi</option><option>Klaviyo</option><option>GoHighLevel</option><option>Mailchimp</option><option>ActiveCampaign</option><option>Other</option></select></div>
<div class="field"><label for="p-offer">Best-selling offer and its price</label><input id="p-offer" name="offer" placeholder="For example, 12-week program, $2,000"></div>
</div>
<div class="field"><label for="p-what">What usually happens when you email your list about an offer?</label><textarea id="p-what" name="what_happens"></textarea></div>
<div class="field"><label for="p-hot">Would you like your emails considered for a live teardown?</label><select id="p-hot" name="teardown"><option>Yes, happy for you to show them</option><option>Only if you hide my name</option><option>No, thanks</option></select></div>
<button class="cta" type="submit"><span class="main">Send my answers</span></button>
<p class="form-msg">Thank you. I've got your answers and I'll use them to pick the teardowns.</p>
</form></div></article>
<article class="task"><span class="n">3</span><div><h3>Check your inbox and move us to your main tab</h3>
<p>Look for an email from {SENDER} with your Zoom link. If it isn't in your main inbox, check Promotions or Spam and drag it across, so the reminders and the replay link reach you.</p></div></article>
</div></div></section>
<section class="band"><div class="narrow"><div class="form-card" style="text-align:center">
<span class="eyebrow">Standard ticket?</span>
<h2 style="font-size:clamp(26px,3vw,34px)">Get the full toolkit for <em>${UPGRADE} more</em></h2>
<p class="muted" style="margin-top:14px">Upgrade to VIP for lifetime replay, the slides, the 10-day email skeleton, the subject line bank, the daily numbers checklist and the ${PRICE_VIP} credit toward a done-for-you promo.</p>
<a class="cta" href="{WHOP_UPGRADE}" style="margin-top:18px"><span class="main">Upgrade to VIP</span><small>One payment of ${UPGRADE}</small></a>
</div></div></section>'''


# ------------------------------------------------------------------ CALL PAGE
CALL = f'''<section class="hero"><div class="wrap">
<p class="pill"><span class="dot"></span>For workshop attendees with around 5,000 email subscribers or more and an offer that already sells</p>
<h1>Get an extra $20,000 to $200,000 from your list in 10 days or less, <em>and pay nothing unless it sells.</em></h1>
<p class="lede">You've seen the {METHOD}. If you'd rather not write ten emails and check the numbers every morning, my team plans, writes and runs the promo for your list, and you get the emails within 5 days of our first call. There's no retainer, setup or management fee, because we only earn from the revenue the promo brings in, and every email is yours to keep whether it sells or not. I take on [2 to 3] coaches a month.</p>
<div class="progress-card"><div class="labels three"><span class="now">Apply</span><span>Book your call</span><span>Plan your promo</span></div><div class="track"><i data-apply-bar style="width:33%"></i></div></div>
</div></section>
<section class="band mint"><div class="wrap">
{head("How it works", "Your promo, <em>done for you</em>", "Your only job is reading and approving the emails. Every sale is tracked inside the tools you already use, so you see the results yourself.")}
<div class="how">
<article class="situ"><span class="num">1</span><h3>We pick the offer</h3><p>On the call we look at your list and your best sellers, pick the one offer your list is most ready to buy, and shape the bonuses so the promo stands out without a discount.</p></article>
<article class="situ"><span class="num">2</span><h3>We write it in your voice</h3><p>Warm-ups, then the main promo, written from your past emails, videos, client stories and your buyers\' own words, so every email sounds like you and gives readers real value even if they don\'t buy.</p></article>
<article class="situ"><span class="num">3</span><h3>You approve, we send</h3><p>You read and approve the copy. We load it into your email platform and schedule every send.</p></article>
<article class="situ"><span class="num">4</span><h3>We adjust every day</h3><p>Each morning we read yesterday's numbers and change today's email, so the promo gets sharper as it runs.</p></article>
</div>
</div></section>
<section class="band"><div class="wrap">
{head("Is this for you", "Built for lists that are <em>ready to sell</em>")}
<div class="fitgrid">
<div class="fit yes"><h3>A good fit</h3>{checks("Your list has around 5,000 subscribers or more.", "You have an offer that has already sold, and your business brings in steady revenue each month.", "You can email your list for 10 days in a row.", "You make the decisions in your business.")}</div>
<div class="fit no"><h3>Not a fit yet</h3>{checks("You don't have a list yet, or it's under 5,000.", "Your offer hasn't sold yet.", "You want ads or a new funnel built.", "You run an ecommerce store, which we help with in a separate service.", cls="crosses")}</div>
</div>
</div></section>
<section class="band mint-full"><div class="wrap">
{head("Apply", "Apply for a <em>promo planning call</em>", "It takes about two minutes. If we're a fit, you'll pick a time on the next screen.")}
<div class="form-card"><form id="apply-form" novalidate>
<div class="two-col">
<div class="field"><label for="a-name">Full name</label><input id="a-name" name="name" autocomplete="name" required></div>
<div class="field"><label for="a-email">Email</label><input id="a-email" name="email" type="email" autocomplete="email" required></div>
<div class="field"><label for="a-site">Website</label><input id="a-site" name="website" type="url" placeholder="https://"></div>
<div class="field"><label for="a-tool">Email platform</label><select id="a-tool" name="platform"><option value="">Choose one</option><option>Kit</option><option>Kajabi</option><option>Klaviyo</option><option>GoHighLevel</option><option>Mailchimp</option><option>ActiveCampaign</option><option>Other</option></select></div>
<div class="field"><label for="a-list">Email list size</label><select id="a-list" name="list_size" required><option value="">Choose one</option><option value="under-2k">Under 2,000</option><option value="2k-5k">2,000 to 5,000</option><option value="5k-20k">5,000 to 20,000</option><option value="20k+">Over 20,000</option></select></div>
<div class="field"><label for="a-rev">Monthly revenue</label><select id="a-rev" name="revenue"><option value="">Choose one</option><option>Under $10K</option><option>$10K to $30K</option><option>$30K to $100K</option><option>Over $100K</option></select></div>
<div class="field"><label for="a-sold">Has your main offer sold before?</label><select id="a-sold" name="offer_sold" required><option value="">Choose one</option><option value="yes">Yes</option><option value="no">Not yet</option></select></div>
<div class="field"><label for="a-send">Can you email your list for 10 days in a row?</label><select id="a-send" name="can_send" required><option value="">Choose one</option><option value="yes">Yes</option><option value="no">No</option></select></div>
<div class="field"><label for="a-boss">Do you make the final decision?</label><select id="a-boss" name="decision" required><option value="">Choose one</option><option value="yes">Yes</option><option value="no">Someone else does</option></select></div>
<div class="field"><label for="a-when">When would you want to run it?</label><select id="a-when" name="when"><option value="">Choose one</option><option>This month</option><option>Next month</option><option>In 2 to 3 months</option><option>Not sure yet</option></select></div>
</div>
<div class="field"><label for="a-offer">Which offer would you promote, and at what price?</label><input id="a-offer" name="offer"></div>
<button class="cta" type="submit"><span class="main">Check if we're a fit</span></button>
</form></div>
<div class="result yes" id="fit-yes"><h3>You're a fit. Pick a time for your call.</h3>
<p>On the 30-minute call we look at your list, pick the offer and map your first promo. You leave with a plan either way.</p>
<a class="cta" href="{BOOK_COACH}" target="_blank" rel="noopener"><span class="main">Book my promo planning call</span></a></div>
<div class="result no" id="fit-no"><h3>Not yet, and that's fine.</h3>
<p>Right now the done-for-you promo is for lists of 5,000 or more, with an offer that has already sold. Use the 10-Day Promo Planner and the replay to run your first promo yourself, and apply again once your list is ready.</p></div>
</div></section>'''


# ------------------------------------------------------------------ CHECKOUT PAGE
VIP_ITEMS = [f"{LENGTH_HOURS}-hour live workshop with {HOST.split()[0]}", "The 10-Day Promo Planner", "Lifetime replay of the full workshop",
             "Slides and a searchable transcript", "The 10-day promo email skeleton", "The subject line bank",
             "The daily numbers checklist", f"${PRICE_VIP} credit toward your first done-for-you promo"]
STD_ITEMS = [f"{LENGTH_HOURS}-hour live workshop with {HOST.split()[0]}", "The 10-Day Promo Planner", "7-day replay of the full workshop"]

CHECKOUT = f'''<section class="co"><div class="wrap">
<div class="co-top"><a href="/workshop/">&larr; Back to the workshop</a><ol class="co-steps" aria-label="Checkout progress"><li class="done"><i>1</i>Your details</li><li class="now"><i>2</i>Payment</li></ol><span class="secure">Secure checkout</span></div>
<span class="eyebrow">{WORKSHOP}</span>
<h1 class="co-title">Save your seat and leave with your 10-day promo plan</h1>
<p class="muted">{DAY} &middot; {TIME} &middot; Live on Zoom &middot; Only {SEATS} live seats</p>
<div class="co-grid">
<div class="co-main">
<section class="co-card"><h2>1. Choose your ticket</h2>
<label class="pick"><input type="radio" name="t" value="vip" checked><span><b>VIP <i class="badge">Best value</i></b><small>Live + lifetime replay + full toolkit</small></span><strong>${PRICE_VIP}</strong></label>
<label class="pick"><input type="radio" name="t" value="std"><span><b>Standard</b><small>Live + 7-day replay + planner</small></span><strong>${PRICE_STD}</strong></label>
</section>
<section class="co-card"><div class="co-row"><h2>2. Your contact info</h2><a class="ghost-cta small" href="/workshop/#tickets" data-edit>Edit details</a></div>
<dl class="contact"><dt>Full name</dt><dd data-c="name">[from the pop-up]</dd><dt>Email address</dt><dd data-c="email">[from the pop-up]</dd><dt>Email list size</dt><dd data-c="list_size">[from the pop-up]</dd></dl>
</section>
<section class="co-card"><h2>3. Payment details</h2>
<div class="whop-slot" data-whop-slot><p>Whop's checkout loads here once the plan ids are added.</p></div>
<p class="fine">Payments are processed securely by Whop.</p>
</section>
</div>
<aside class="co-side">
<div class="order"><div class="co-row"><h2>Your order</h2><span class="eyebrow" data-ticket-label style="margin:0">VIP ticket</span></div>
<ul class="checks" data-items-vip>{"".join(f"<li>{x}</li>" for x in VIP_ITEMS)}</ul>
<ul class="checks" data-items-std hidden>{"".join(f"<li>{x}</li>" for x in STD_ITEMS)}</ul>
<div class="total"><div><strong>Total due today</strong><small>One-time payment. Any taxes show at checkout.</small></div><b data-total>${PRICE_VIP}</b></div></div>
<div class="side-card">{timer()}</div>
<div class="side-card mintcard"><h3>The $20K in 10 days guarantee</h3><p>Send your promo within 30 days. If it doesn't bring in $20,000 within 10 days, you get your ticket back, keep the toolkit and get a free 1:1 promo plan from me. You can also ask for a full refund within 7 days of the workshop.</p></div>
</aside>
</div>
</div></section>
<section class="band mint"><div class="wrap">
{head("Proof", "What happens when coaches finally <em>sell to their list</em>")}
''' + WINS[WINS.index('<div class="wall">'):]


def main():
    pages = {
        "/workshop/": (WORKSHOP, "A live workshop for coaches and creators: turn the email list you already have into a 10-day promo that sells.", SALES, True),
        "/workshop/checkout/": ("Complete your order", "Choose your ticket and pay securely with Whop.", CHECKOUT, False),
        "/workshop/thank-you/": ("You're in", "Three quick steps before the workshop.", THANKS, False),
        "/workshop/call/": ("Apply for a promo planning call", "For workshop attendees who want the promo done for them.", CALL, False),
    }
    for path, (title, desc, main_html, optin) in pages.items():
        for bad in ("—", "–"):
            assert bad not in main_html, f"dash in {path}"
        out = ROOT / path.strip("/") / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(shell(path, title, desc, main_html, optin), encoding="utf-8")
        print("built", path)
    (ROOT / "workshop" / "workshop.ics").write_text(ICS, encoding="utf-8")
    left = sorted(set(re.findall(r"\[[^\]<>]{3,60}\]", SALES + CHECKOUT + THANKS + CALL + OPTIN + FOOT)))
    print("placeholders still to fill:", ", ".join(left))


if __name__ == "__main__":
    main()
