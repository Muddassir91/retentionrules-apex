/* One-question-per-screen call form. The page holds its questions in <script type="application/json" id="form">.
   Answers go to a private Google Sheet through a Google Form that only receives answers and can't show them.
   Everyone goes on to the calendar, whatever they answer and even if saving fails. */
(() => {
  const C = JSON.parse(document.getElementById('form').textContent), main = document.querySelector('main'), $ = (i) => document.getElementById(i);
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => '&#' + c.charCodeAt(0) + ';');
  const total = C.questions.length + 1, last = total - 1, done = total, K = 'rr_form_' + C.page;
  // A question without options is typed, like a store address.
  const typed = (q, i) => `<form class="fields typed" novalidate><label>${esc(q.label)}<input id="q${i}" type="url" inputmode="url" autocomplete="url" autocapitalize="none" spellcheck="false" maxlength="200" placeholder="${esc(q.placeholder || '')}"></label><p class="err" role="alert" hidden>${esc(q.error)}</p><button class="btn" type="submit">Continue</button></form>`;
  const address = (t) => { t = t.trim(); if (t && !/^https?:\/\//i.test(t)) t = 'https://' + t; try { const h = new URL(t).hostname; return h.includes('.') && h.length > 4 ? t : ''; } catch (e) { return ''; } };
  main.innerHTML = C.questions.map((q, i) => `<section class="step" data-q="${q.id}" hidden aria-labelledby="h${i}">${q.kicker ? `<p class="kicker">${esc(q.kicker)}</p>` : ''}<h1 id="h${i}" tabindex="-1">${q.title}</h1>${q.hint ? `<p class="hint">${esc(q.hint)}</p>` : ''}${q.options ? `<div class="opts" role="radiogroup" aria-labelledby="h${i}">${q.options.map((o, j) => `<button type="button" class="opt" role="radio" aria-checked="false"><kbd aria-hidden="true">${'ABCDEFGH'[j]}</kbd><span>${esc(o)}</span></button>`).join('')}</div>` : typed(q, i)}</section>`).join('') +
    `<section class="step" hidden aria-labelledby="hc"><h1 id="hc" tabindex="-1">${C.contact.title}</h1><p class="hint">${esc(C.contact.hint)}</p><form class="fields" id="f" novalidate>
    <label>First name<input id="name" name="name" autocomplete="given-name" maxlength="80"></label>
    <label>Email<input id="email" name="email" type="email" inputmode="email" autocomplete="email" autocapitalize="none" spellcheck="false" maxlength="160"><small>Please book with this same email, so your answers reach the right call.</small></label>
    ${C.contact.site ? `<label>${esc(C.contact.site)}<input id="site" name="site" inputmode="url" autocomplete="url" autocapitalize="none" spellcheck="false" maxlength="200"></label>` : ''}
    <label class="trap" aria-hidden="true">Company<input id="company" name="company" tabindex="-1" autocomplete="off"></label>
    <p class="err" id="err" role="alert" hidden></p><button class="btn" id="go" type="submit">${esc(C.contact.button)}</button></form></section>
    <section class="step" hidden aria-labelledby="hd"><h1 id="hd" tabindex="-1">${C.done.title}</h1><p class="hint">${esc(C.done.hint)}</p><a class="btn" href="${esc(C.booking)}">${esc(C.done.button)}</a></section>`;
  const steps = [...main.querySelectorAll('.step')];
  let at = 0, busy = false, s = { answers: {} };
  try { const o = JSON.parse(sessionStorage.getItem(K)); if (o && o.answers) s = o; } catch (e) {}
  const keep = () => { try { sessionStorage.setItem(K, JSON.stringify(s)); } catch (e) {} };
  C.questions.forEach((q, i) => { if (!q.options && s.answers[q.id]) $('q' + i).value = s.answers[q.id]; });
  C.questions.forEach((q, i) => steps[i].querySelectorAll('.opt').forEach((b, j) => b.setAttribute('aria-checked', String(s.answers[q.id] === q.options[j]))));

  const show = (n, focus) => {
    const back = n < at; at = n;
    steps.forEach((x, i) => { x.hidden = i !== n; x.classList.toggle('backward', back); });
    const p = n >= done ? 100 : Math.round((n + 0.35) / total * 100);
    $('fill').style.width = p + '%'; $('bar').setAttribute('aria-valuenow', p);
    $('count').textContent = n >= done ? 'All done' : n === last ? 'Last step' : 'Question ' + (n + 1) + ' of ' + total;
    $('back').hidden = n === 0 || n >= done; $('keys').hidden = n >= last || !C.questions[n].options;
    scrollTo(0, 0); if (focus) steps[n].querySelector('h1').focus({ preventScroll: true });
  };
  const pick = (b) => {
    if (busy) return; busy = true;
    const q = C.questions[at], all = [...steps[at].querySelectorAll('.opt')];
    all.forEach((x) => x.setAttribute('aria-checked', String(x === b)));
    s.answers[q.id] = q.options[all.indexOf(b)]; keep();
    setTimeout(() => { busy = false; next(); }, 260);
  };
  main.addEventListener('click', (e) => { const b = e.target.closest('.opt'); if (b) pick(b); });
  const next = () => { history.pushState({ n: at + 1 }, ''); show(at + 1, true); };
  main.querySelectorAll('.typed').forEach((f) => {
    const box = f.querySelector('input'), err = f.querySelector('.err');
    box.addEventListener('input', () => { err.hidden = true; box.removeAttribute('aria-invalid'); });
    f.addEventListener('submit', (e) => {
      e.preventDefault(); const t = address(box.value);
      if (!t) { err.hidden = false; box.setAttribute('aria-invalid', 'true'); box.focus(); return; }
      s.answers[C.questions[at].id] = t; keep(); next();
    });
  });
  $('back').onclick = () => history.back();
  addEventListener('popstate', (e) => { const n = (e.state && e.state.n) || 0; if (at < done) show(Math.min(n, last), true); });
  document.addEventListener('keydown', (e) => {
    if (at >= last || !C.questions[at].options || e.metaKey || e.ctrlKey || e.altKey) return;
    const o = [...steps[at].querySelectorAll('.opt')], k = e.key.toUpperCase(), i = 'ABCDEFGH'.indexOf(k);
    if (k.length === 1 && i >= 0 && o[i]) { e.preventDefault(); pick(o[i]); return; }
    if (k === 'ARROWDOWN' || k === 'ARROWUP') { e.preventDefault(); const c = o.indexOf(document.activeElement); o[k === 'ARROWDOWN' ? (c + 1) % o.length : (c <= 0 ? o.length : c) - 1].focus(); }
  });

  const quality = () => {
    const f = C.questions.filter((q) => q.good), n = f.filter((q) => q.good.includes(s.answers[q.id])).length;
    return n + ' of ' + f.length + ' ' + (n === f.length ? 'strong fit' : n === f.length - 1 ? 'close' : 'weak fit');
  };
  const from = () => {
    // The ad tags sit on the page whose button brought them here, so look there when this address has none.
    let q = new URLSearchParams(location.search);
    try { const r = new URL(document.referrer); if (!q.has('utm_source') && r.host === location.host) q = r.searchParams; } catch (e) {}
    return ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content'].map((k) => (q.get(k) || '').slice(0, 100)).filter(Boolean).join(' / ');
  };
  const send = async (v) => {
    const b = new URLSearchParams(), put = (k, x) => { if (C.sheet.fields[k]) b.set('entry.' + C.sheet.fields[k], x); };
    put('quality', quality()); put('name', v.name); put('email', v.email); put('site', v.site); put('page', C.page); put('from', from());
    C.questions.forEach((q) => put(q.id, s.answers[q.id]));
    const t = b.toString(); if (s.sent === t) return; // the same answers sent twice would show as two leads
    for (let i = 0; i < 3; i++) {
      try { await fetch(C.sheet.url, { method: 'POST', mode: 'no-cors', body: b, keepalive: true }); s.sent = t; keep(); return; } catch (e) { await new Promise((r) => setTimeout(r, 500 * (i + 1))); }
    }
  };
  const bad = (id, m) => { $('err').textContent = m; $('err').hidden = false; $(id).setAttribute('aria-invalid', 'true'); $(id).focus(); };
  $('f').addEventListener('input', (e) => { e.target.removeAttribute('aria-invalid'); $('err').hidden = true; });
  $('f').addEventListener('submit', async (e) => {
    e.preventDefault(); if (busy) return;
    const miss = C.questions.findIndex((q) => q.options ? !q.options.includes(s.answers[q.id]) : !s.answers[q.id]); if (miss >= 0) return show(miss, true);
    const v = { name: $('name').value.trim(), email: $('email').value.trim(), site: $('site') ? $('site').value.trim() : '' };
    if (!v.name) return bad('name', 'Please add your first name so I know who is coming.');
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.email)) return bad('email', 'Please check your email, because it looks like something is missing.');
    if ($('site') && !v.site) return bad('site', 'Please add your website or main social page so I can look before we talk.');
    busy = true; $('go').disabled = true; $('go').textContent = 'Saving your answers';
    if (!$('company').value) await Promise.race([send(v), new Promise((r) => setTimeout(r, 6000))]);
    busy = false; $('go').disabled = false; $('go').textContent = C.contact.button;
    show(done, true); setTimeout(() => location.assign(C.booking), 1400);
  });
  history.replaceState({ n: 0 }, ''); show(0);
})();
