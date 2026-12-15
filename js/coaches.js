/* Coaches page application form. Checks the answers, sends them to the form
   endpoint if one is set, then shows the booking calendar to lists that fit
   and a kind note to the rest. */
(function () {
  var form = document.getElementById("coach-apply");
  if (!form) return;
  var card = form.parentNode;
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var missing = false;
    form.querySelectorAll("[required]").forEach(function (el) {
      var bad = !el.value || (el.type === "email" && el.value.indexOf("@") < 1);
      el.closest(".field").classList.toggle("bad", bad);
      if (bad && !missing) { missing = true; el.focus(); }
    });
    if (missing) return;
    var data = {};
    new FormData(form).forEach(function (v, k) { data[k] = v; });
    var fit = data.list_size !== "under5k" && data.revenue !== "under10k" && data.ready === "yes";
    data.fit = fit ? "yes" : "no";
    var url = form.getAttribute("data-endpoint");
    var done = function () {
      form.hidden = true;
      card.querySelector(fit ? ".apply-result.ok" : ".apply-result.later").hidden = false;
      card.scrollIntoView({ behavior: "smooth", block: "center" });
    };
    if (url && url.indexOf("http") === 0) {
      fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) })
        .then(done, done);
    } else {
      done();
    }
  });
})();
