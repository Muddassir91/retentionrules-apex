/* Workshop funnel: countdown, opt-in pop-up, form posting and the call filter.
   Settings come from data attributes on <body>, written by _build/workshop.py. */
(function () {
  var body = document.body;
  var cfg = {
    start: body.getAttribute("data-start"),
    endpoint: body.getAttribute("data-endpoint") || "",
    vip: body.getAttribute("data-vip") || "",
    std: body.getAttribute("data-std") || "",
    book: body.getAttribute("data-book") || ""
  };
  var isLink = function (u) { return /^https:\/\//.test(u); };

  /* Countdown */
  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function tick() {
    var end = Date.parse(cfg.start);
    if (!end) return;
    var left = Math.max(0, end - Date.now());
    var d = Math.floor(left / 864e5), h = Math.floor(left / 36e5) % 24,
        m = Math.floor(left / 6e4) % 60, s = Math.floor(left / 1e3) % 60;
    document.querySelectorAll(".timer").forEach(function (t) {
      t.querySelector("[data-d]").textContent = pad(d);
      t.querySelector("[data-h]").textContent = pad(h);
      t.querySelector("[data-m]").textContent = pad(m);
      t.querySelector("[data-s]").textContent = pad(s);
    });
  }
  if (document.querySelector(".timer")) { tick(); setInterval(tick, 1000); }

  /* Send a form to the lead endpoint, if one is set. Resolves either way. */
  function send(form, extra) {
    var data = new FormData(form);
    Object.keys(extra || {}).forEach(function (k) { data.append(k, extra[k]); });
    if (!isLink(cfg.endpoint)) return Promise.resolve();
    return fetch(cfg.endpoint, { method: "POST", body: data, headers: { Accept: "application/json" } })
      .catch(function () {});
  }

  /* Opt-in pop-up: every ticket button opens it with the ticket it came from */
  var dlg = document.getElementById("optin");
  if (dlg) {
    var ticketField = dlg.querySelector("[name=ticket]");
    var ticketName = dlg.querySelector("[data-ticket-name]");
    document.querySelectorAll("[data-open]").forEach(function (b) {
      b.addEventListener("click", function (e) {
        e.preventDefault();
        var t = b.getAttribute("data-open");
        ticketField.value = t;
        ticketName.textContent = t === "vip" ? "VIP ticket" : "Standard ticket";
        if (dlg.showModal) dlg.showModal(); else dlg.setAttribute("open", "");
      });
    });
    dlg.querySelector(".x").addEventListener("click", function () { dlg.close(); });
    dlg.addEventListener("click", function (e) { if (e.target === dlg) dlg.close(); });
    var form = dlg.querySelector("form");
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var t = ticketField.value;
      var link = t === "vip" ? cfg.vip : cfg.std;
      try {
        sessionStorage.setItem("rr_ws", JSON.stringify({
          name: form.querySelector("[name=name]").value,
          email: form.querySelector("[name=email]").value,
          list_size: form.querySelector("[name=list_size]").selectedOptions[0].text,
          ticket: t
        }));
      } catch (err) {}
      send(form, { step: "optin" }).then(function () {
        window.location.href = "/workshop/checkout/?t=" + t;
      });
    });
  }

  /* Checkout: ticket switch, contact summary and the Whop embed */
  var co = document.querySelector(".co");
  if (co) {
    var saved = {};
    try { saved = JSON.parse(sessionStorage.getItem("rr_ws") || "{}"); } catch (err) {}
    co.querySelectorAll("[data-c]").forEach(function (el) {
      var v = saved[el.getAttribute("data-c")];
      if (v) el.textContent = v;
    });
    var plans = { vip: body.getAttribute("data-plan-vip"), std: body.getAttribute("data-plan-std") };
    var prices = { vip: co.querySelector("input[value=vip]").parentNode.querySelector("strong").textContent,
                   std: co.querySelector("input[value=std]").parentNode.querySelector("strong").textContent };
    var slot = co.querySelector("[data-whop-slot]");
    function pick(t) {
      co.querySelector("input[value=" + t + "]").checked = true;
      co.querySelector("[data-items-vip]").hidden = t !== "vip";
      co.querySelector("[data-items-std]").hidden = t !== "std";
      co.querySelector("[data-ticket-label]").textContent = t === "vip" ? "VIP ticket" : "Standard ticket";
      co.querySelector("[data-total]").textContent = prices[t];
      var plan = plans[t] || "";
      if (/^plan_/.test(plan)) {
        slot.innerHTML = "";
        var d = document.createElement("div");
        d.setAttribute("data-whop-checkout-plan-id", plan);
        if (saved.email) d.setAttribute("data-whop-checkout-prefill-email", saved.email);
        d.setAttribute("data-whop-checkout-theme", "light");
        slot.appendChild(d);
        if (!document.getElementById("whop-loader")) {
          var s = document.createElement("script");
          s.id = "whop-loader"; s.async = true; s.src = "https://js.whop.com/static/checkout/loader.js";
          document.body.appendChild(s);
        } else if (window.wco && window.wco.reload) { window.wco.reload(); }
      }
    }
    var start = (location.search.match(/[?&]t=(vip|std)/) || [])[1] || saved.ticket || "vip";
    pick(start);
    co.querySelectorAll("input[name=t]").forEach(function (r) {
      r.addEventListener("change", function () { pick(r.value); });
    });
  }

  /* Thank you page questionnaire */
  var q = document.getElementById("prep-form");
  if (q) {
    q.addEventListener("submit", function (e) {
      e.preventDefault();
      send(q, { step: "prep" }).then(function () {
        q.querySelector(".form-msg").classList.add("show");
        q.querySelector("button").disabled = true;
      });
    });
  }

  /* Call application: only a fit sees the calendar */
  var a = document.getElementById("apply-form");
  if (a) {
    a.addEventListener("submit", function (e) {
      e.preventDefault();
      var list = a.querySelector("[name=list_size]").value;
      var sold = a.querySelector("[name=offer_sold]").value;
      var send10 = a.querySelector("[name=can_send]").value;
      var boss = a.querySelector("[name=decision]").value;
      var fit = (list === "5k-20k" || list === "20k+") && sold === "yes" && send10 === "yes" && boss === "yes";
      send(a, { step: "apply", fit: fit ? "yes" : "no" }).then(function () {
        a.style.display = "none";
        var bar = document.querySelector("[data-apply-bar]");
        if (bar) bar.style.width = fit ? "100%" : "66%";
        document.getElementById(fit ? "fit-yes" : "fit-no").classList.add("show");
        window.scrollTo({ top: document.getElementById(fit ? "fit-yes" : "fit-no").offsetTop - 120 });
      });
    });
  }
})();
