# retentionrules.com site rules

Set by Muddassir on November 6, 2026.

## Copy and design
- Design system comes from flows.retentionrules.com: Inter Display, one italic Instrument Serif phrase per headline, teal and mint, centred section openers. Set November 7, 2026.
- Every claim shows proof. Case studies carry real screenshots, and numbers match the screenshot exactly (total email revenue $2,442,707, not $2.5M). The overall total is $4M+. Never $40M.
- This site may show real client names and logos. Social posts still may not. Set November 7, 2026.
- Use every testimonial he has, Upwork and LinkedIn ones too: it does not matter whether we rely on them. A testimonial with a screenshot shows the screenshot; one without a screenshot is shown as a text quote, word for word from its source, with no made-up screenshot. Set by him on December 22, 2026; this replaces "only use testimonials that have a screenshot". Only use real logo files or plain text wordmarks. Never call an email sample his work until he confirms it.
- Page order: hero, trust, proof, problem, method, cases, testimonials, fit, FAQ, CTA. Case studies: result, client, problem, fix, result, proof, next step.
- Brand first. No big photos of him. Only a small round photo next to the story.
- Only story facts that relate to the work. The 2022 debt story stays off the site.
- Looks like an agency without saying so. Never show the commission rate.
- White space between every sentence. Clear readable messaging comes before any effect. No animation.
- One page, one type of CTA. Home and Case Studies route to further pages. Inner pages book a call. Ecommerce goes to flows.retentionrules.com, whose page is not edited unless he asks.
- Before each routing button, one or two lines call out the buyer in their own words (SaaS: churn. Ecommerce: email share of revenue. Coaches: money from existing subscribers). The problem goes in the line above the button, not on the button.
- Routing choices are three fully clickable cards, never a row of buttons with a shared headline. Each card lets the reader self-identify first ("I run a SaaS"), then names the problem in their words. Set by him on November 7, 2026.
- A CTA names the clear next step, never the ultimate outcome. It says what happens on click ("Book a free audit call"), not the result ("Fix my churn", "Find my leak"). Set by him on November 7, 2026.
- The founder story is his own words, about the reader and not a career timeline: doctor turned marketer, AI makes starting easy and growing hard, failure rates, retention, the sanctuary mission. Failure rates come from BLS Table 7; recheck when a new cohort is out. Set by him on November 7, 2026.
- Buttons and cards follow flows.retentionrules.com. Buttons: teal, 10px corners, sentence case, arrow. Cards: white or mint, 1px mint border, 22px corners, soft shadow. Testimonials are quote cards copied word for word from the screenshot. Set by him on November 30, 2026. On the coaches page, every testimonial sits in its own section, two columns stacked going down, with each screenshot shown in full inside its card, never hidden behind a tap or in a sideways scroll. Set by him on December 22, 2026. This replaces the November 7 rule of raised uppercase buttons and flat ruled cards.
- Every page follows the master sales page skeleton ("Copy Bank Building" in Drive): problem-solution lead, myths busted, founder story, offer introduction, two choice close. Each point is its own section. Pages may run long, but every section must be easy to skim on mobile and desktop. Set by him on November 30, 2026.
- The per-page design checklist lives in _build/DESIGN-CHECKLIST.md.
- Every page must pass the copy gate. `python3 _build/build.py` checks the grade.

## Editing
Copy lives in `_build/build.py`. Change it, run it, and all pages update. Do not edit the generated HTML.

## Go-live status
Done November 7, 2026. One gap: the www DNS record points to GitHub and http://www redirects to the main domain, but the GitHub certificate covers only retentionrules.com, so https://www fails. Removing and re-adding the Pages domain twice did not add www. GoDaddy asks for a new email code on every DNS save, so warn him first. Rollback values from before the move: ../retentionrules-dns-snapshot-2026-11-07.txt.

## Go-live order used (needs his OK at each step)
1. Push this repo (Muddassir91/retentionrules-apex). DNS still points at GoDaddy, so nothing shows yet.
2. In GoDaddy, remove the Domain Forwarding on retentionrules.com. He handles the one-time password.
3. Set apex A records to 185.199.108.153, .109.153, .110.153, .111.153. Set www CNAME to muddassir91.github.io. Leave flows and letters alone.
4. Turn on Enforce HTTPS in GitHub Pages once the certificate is ready. Rollback: retentionrules-dns-snapshot-2026-08-17.txt.
5. Copy ../RetentionRules-Main-Site-abdurrub-redirects/ over the abdurrub-com repo and push. Do not touch its CNAME or the abdurrub.com Google MX records. CSOS, creative strategy, survey and story template pages stay as they are unless he says otherwise.
6. Retest share previews on the live URLs.

## Workshop funnel (added December 15, 2026)
- Pages: /workshop/ (sales page), /workshop/checkout/ (ticket choice, contact summary and the Whop checkout built in), /workshop/thank-you/ (after checkout), /workshop/call/ (application for the done-for-you promo, shown at the end of the workshop).
- Copy and settings live in `_build/workshop.py`. Run `python3 _build/workshop.py`. Styles in `css/workshop.css`, behaviour in `js/workshop.js`.
- The pages are noindex and stay out of the nav and sitemap until launch. Placeholders are in [square brackets]; the build prints the ones left.
- Whop plan ids, the form endpoint, the date and the video embed are set at the top of `_build/workshop.py`.
- Never show the commission rate on these pages.

## Coaches page (redesigned December 15, 2026)
- A cold-traffic sales page for coaches and experts with 5,000+ subscribers and a program that already sells. He asked for it to look professional for cold traffic and not like a SaaS page.
- Order: promise hero with a real result card, logos, problem letter, money math band, offer with retainer comparison, value stack, how it runs, proof, myths, reviews, risk reversal promise, founder, fit, FAQ, two choice close. Taken from his "Landing Page - Travel Coaches" doc and the classic long-form sales page order.
- The header shows only the logo and the call button on this page, so cold visitors have no exits. Phones get a fixed call button at the bottom.
- Every button opens the call form at /coaches/call/, which ends on the coach calendar. The VSL sits under the subheader (see "Sales videos").
- Styles live in css/coaches.css, scoped to body.page-coaches, so no other page changes.

## Client concept pages (added December 18, 2026)
- /amit-yoga/ is a standalone concept sales page for a COE lead (Yoga with Amit, Prostate Revival). It is plain HTML in amit-yoga/index.html, not built by build.py, and uses his site's colours and system font, not the Retention Rules design system.
- It is noindex and stays out of the nav and sitemap. Placeholders are dashed yellow boxes or [square brackets].

## New 100K page (added December 20, 2026)
- /new100/ is the cold-traffic page for the new offer and funnel service for coaches and creators with a $3,000+ program. It is plain HTML in new100/index.html with styles in css/new100.css, not built by build.py.
- One action per page: it only pushes the call. Deal terms (the share, the deposit, ad spend, partner access) live in the onboarding doc "Retention Rules - Create Customers - Onboarding Call (template)", never on the page. The product is never named above the fold, only the mechanism.
- The fit quiz sits on the same page at /new100/#qualify and opens his call calendar when the answers fit.
- It is noindex and stays out of the nav and sitemap.

## Coaches headline (changed December 20, 2026)
- On his word, the coaches hero now reads "Add $20,000 in new sales in your business in 10 days. Zero upfront cost, no retainers." The subheader keeps his wording minus "no upfront fee, no retainer", which the headline now says.

## Contracts (his rule, Dec 20, 2026)
- Never write "no contract" or anything like it on any page, email or script. There is always a contract. Saying "no retainer", "no lock-in after the project" or "one promo at a time" is fine.

## Sales videos (his word, December 31, 2026)
- /new100/ and /coaches/ open with header, subheader, the VSL, then one red button with white text right below the video. The other buttons stay teal.
- Files: video/vsl-new100-v2.mp4 and video/vsl-coaches-v2.mp4 with a still each. Styles in css/vsl.css, one-tap play in js/vsl.js. Nothing loads before the tap, and it never plays by itself.
- To swap a video, use a new file name, so nobody sees the old one from their browser's memory.

## Call form (added January 1, 2027)
- /coaches/call/ asks three questions one at a time, then name, email and website, and sends everyone to the coach calendar whatever they answer. He asked for it so he can judge each lead before the call.
- It is noindex and stays out of the nav and sitemap. Every button on /coaches/ opens it since January 2, 2027, when he said the form is good. The coaches case study still opens the calendar.
- Questions and answers sit in the JSON block in coaches/call/index.html. Styles in css/lead-form.css, behaviour in js/lead-form.js, both made to be reused: another page needs only its own copy of that HTML file with its own questions. A question with a "good" list counts toward the Quality column.
- Answers land in his private Google Sheet "COE - Qualification Form Sheet" through a Google Form that only receives them. Keep that form published and don't rename or delete its questions.
- All text on it is black on white or mint, never grey.
- Every form has exactly 3 questions, then the last page with contact details (his word, January 2, 2027).
- Each page has its own questions, its own Google Form and its own Sheet, never shared (his word, January 2, 2027). The Sheets are named "COE - Qualification Form Sheet", "New100 - Qualification Form Sheet" and "Flows - Qualification Form Sheet".
- /new100/call/ asks three of the six questions from /new100/#qualify as they stand (program price, clients with results, monthly ad budget), and marks quality by that quiz's own rules for them. It is noindex and not linked until he says yes. The flows one is at flows.retentionrules.com/call/, with its own copy of the js and css.
