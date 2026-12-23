/* Client checkout page (/pay/).
   Link format: https://retentionrules.com/pay/?plan=plan_XXXXXXXX
   The plan id is the last part of any Whop payment link.
   Whop sets the price: this page only reads the invoice and shows it.
   No key or secret belongs in this file. */
(function () {
  "use strict";

  var ACCOUNT = "biz_BbAkOh29H59PD3"; // only this business's links open here
  var API = "https://api.whop.com/api/v1/variants/";
  var SDK = "https://cdn.whop.com/elements/amber/elements.js";

  var SAMPLE = {
    billing_type: "one_time",
    initial_price_due: { currency: "usd", amount: "1200.00" },
    description: "Email marketing services for Sample Client from June 1 - June 10, 2026.\n\nEmails sent = 8\nInvoice = 1 of 1\nDate = Sent on June 11, 2026"
  };

  var $ = function (s) { return document.querySelector(s); };
  var params = new URLSearchParams(location.search);
  var plan = params.get("plan") || "";
  var status = params.get("status");

  function show(view) {
    document.querySelectorAll("[data-view]").forEach(function (el) {
      el.hidden = el.getAttribute("data-view") !== view;
    });
    document.body.classList.toggle("is-message", view === "message");
  }

  function message(title, text, label, href) {
    $("[data-message-title]").textContent = title;
    $("[data-message-text]").textContent = text;
    var p = $("[data-message-link]");
    p.hidden = !href;
    if (href) {
      p.firstElementChild.textContent = label;
      p.firstElementChild.href = href;
    }
    show("message");
  }

  function money(due) {
    return new Intl.NumberFormat("en-US", { style: "currency", currency: due.currency.toUpperCase() })
      .format(Number(due.amount));
  }

  function row(name, value) {
    var d = document.createElement("div"), t = document.createElement("dt"), v = document.createElement("dd");
    t.textContent = name;
    v.textContent = value;
    d.append(t, v);
    return d;
  }

  /* "Name = value" lines in the Whop description become table rows.
     Every other line stays a sentence. All of it is set as text, never as HTML. */
  function invoice(v) {
    var total = money(v.initial_price_due);
    var lines = (v.description || "").split("\n").map(function (l) { return l.trim(); }).filter(Boolean);
    if (!lines.length) lines = ["Marketing services from Retention Rules."];
    var text = $("[data-lines]"), rows = $("[data-rows]");
    text.textContent = "";
    rows.textContent = "";
    lines.forEach(function (line) {
      var at = line.indexOf(" = ");
      if (at > 0) {
        var value = line.slice(at + 3).trim();
        if (value !== total) rows.append(row(line.slice(0, at).trim(), value));
      } else {
        var p = document.createElement("p");
        p.textContent = line;
        text.append(p);
      }
    });
    if ((v.billing_type || v.plan_type) === "renewal" && v.formatted_price) rows.append(row("Billing", v.formatted_price));
    $("[data-amount]").textContent = total;
    $("[data-total]").textContent = total;
    $("[data-tax-note]").hidden = !(v.collect_tax && v.tax_type === "exclusive");
    show("invoice");
    return total;
  }

  function sampleForm(total) {
    $("[data-sample-bar]").hidden = false;
    var box = $("[data-form]");
    box.innerHTML =
      '<div class="mock"><p class="mock-tag">Whop\'s live payment form loads in this space on a client\'s invoice.</p>' +
      '<div class="mock-field"><b>Email address</b><span>client@example.com</span></div>' +
      '<div class="mock-field"><b>Card number</b><span>1234 1234 1234 1234</span></div>' +
      '<div class="mock-pair"><div class="mock-field"><b>Expiry date</b><span>MM / YY</span></div>' +
      '<div class="mock-field"><b>Security code</b><span>CVC</span></div></div>' +
      '<div class="mock-field"><b>Country</b><span>United States</span></div>' +
      '<p class="mock-pay" data-mock-pay></p></div>';
    $("[data-mock-pay]").textContent = "Pay " + total;
  }

  /* Whop's form runs in its own frame, so it is styled through these names.
     Whop's own summary is hidden except the live total, which includes any tax. */
  var LABEL = { color: "#000000", fontSize: "17px", fontWeight: "600", lineHeight: "1.5" };
  var INPUT = { color: "#000000", fontSize: "17px", minHeight: "56px", borderRadius: "10px", borderColor: "#7f9a94" };
  var SMALL = { color: "#000000", fontSize: "16px", lineHeight: "1.6" };
  var HIDE = { display: "none" };
  var LOOK = {
    theme: { appearance: "light", accentColor: "teal", grayColor: "gray" },
    variables: (function () {
      var v = {};
      ["slate", "gray", "mauve", "sage", "olive", "sand"].forEach(function (g) {
        ["9", "10", "11", "12", "a9", "a10", "a11", "a12"].forEach(function (n) { v["--" + g + "-" + n] = "#000000"; });
      });
      ["--color-text", "--color-text-secondary", "--color-text-tertiary", "--text-secondary", "--text-tertiary", "--text-muted",
       "--muted-foreground", "--color-muted-foreground", "--whop-text-secondary", "--color-gray-11", "--color-gray-10", "--color-gray-a11", "--color-gray-a10", "--color-gray-a9", "--color-gray-9"].forEach(function (n) { v[n] = "#000000"; });
      return v;
    })(),
    classes: {
      "whop-CheckoutSummaryHead": HIDE,
      "whop-CheckoutItem": HIDE,
      "whop-CheckoutItemHeadline": HIDE,
      "whop-CheckoutItemDescription": HIDE,
      "whop-CheckoutDetails": { backgroundColor: "#ffffff", paddingTop: "0px", paddingBottom: "24px" },
      "whop-CheckoutPrice": { display: "flex", flexDirection: "row-reverse", justifyContent: "space-between", alignItems: "center", width: "100%" },
      "whop-CheckoutTotal": { color: "#000000", fontSize: "24px", fontWeight: "700" },
      "whop-CheckoutPriceContext": SMALL,
      "whop-CheckoutPayButton": { backgroundColor: "#0f766e", color: "#ffffff", fontSize: "20px", fontWeight: "600", minHeight: "60px", borderRadius: "10px" },
      "whop-EmailLabel": LABEL,
      "whop-EmailInput": INPUT,
      "whop-CardLabel": LABEL,
      "whop-CardFieldInput": { borderColor: "#7f9a94" },
      "whop-PaymentBillingBlock": { color: "#000000" },
      "whop-AddressGroup": { borderColor: "#7f9a94" },
      "whop-AddressFieldLabel": LABEL,
      "whop-AddressFieldInput": { color: "#000000", fontSize: "17px" },
      "whop-AddressFieldSelect": { color: "#000000", fontSize: "17px" },
      "whop-AddressManualEntry": { color: "#0f766e", fontSize: "16px" },
      "whop-PaymentFieldLabel": LABEL,
      "whop-PaymentFieldInput": INPUT,
      "whop-PaymentMethodLabel": LABEL,
      "whop-PaymentDetailText": SMALL,
      "whop-PaymentDetailSubtext": SMALL,
      "whop-CheckoutRequirementLabel": LABEL,
      "whop-CheckoutRequirementInput": INPUT,
      "whop-CheckoutTerms": SMALL,
      "whop-CheckoutTermsAccept": SMALL,
      "whop-CheckoutPolicyLink": { color: "#0f766e" }
    }
  };

  function backLink() { return location.pathname + "?plan=" + plan; }

  function fallback() {
    message("Your payment form didn't load.",
      "Refresh this page to try again, or pay the same invoice on Whop's own secure page.",
      "Pay on Whop's page", "https://whop.com/checkout/" + plan);
  }

  function mount() {
    var s = document.createElement("script");
    s.src = SDK;
    s.setAttribute("data-whop-elements", "");
    s.onerror = fallback;
    s.onload = function () {
      try {
        window.WhopElements({ appearance: LOOK, skipPixel: true }).checkout.create({
          plan: plan,
          returnUrl: location.origin + backLink()
        }).create("checkout", { onError: fallback }).mount("[data-form]");
      } catch (e) { fallback(); }
    };
    document.head.append(s);
  }

  if (params.get("sample") === "1") {
    sampleForm(invoice(SAMPLE));
    return;
  }
  if (!/^plan_[A-Za-z0-9]{8,40}$/.test(plan)) {
    message("This payment link is not complete.",
      "Open the full link from the message you received, or reply to that message and ask for a new one.");
    return;
  }
  /* Whop sends the buyer back here with a status. It is a display only:
     the Whop dashboard is the proof of payment. */
  if (status === "succeeded") {
    message("Thank you, your payment went through.",
      "You can close this page now, and Muddassir will carry on with your work.");
    return;
  }
  if (status === "failed" || status === "canceled") {
    message("Your payment did not go through.",
      "You can go back to your invoice and try again, or use a different card.",
      "Go back to your invoice", backLink());
    return;
  }
  if (status) {
    message("Your payment is still being processed.",
      "There is no need to pay again, because your bank is still confirming this one.");
    return;
  }

  fetch(API + plan, { credentials: "omit" }).then(function (r) {
    if (r.status === 404) return null;
    if (!r.ok) throw new Error(r.status);
    return r.json();
  }).then(function (v) {
    // Whop's older API version says "company", newer ones say "account".
    var seller = v && (v.account || v.company);
    if (!seller || seller.id !== ACCOUNT) {
      message("This invoice could not be found.",
        "Reply to the message this link came in, and ask Muddassir for a new one.");
      return;
    }
    invoice(v);
    mount();
  }).catch(fallback);
})();
