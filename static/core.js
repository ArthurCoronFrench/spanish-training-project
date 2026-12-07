"use strict";
// Core client: session runner + home. Skills plug in through KINDS (exercise renderers) and SCREENS (extra pages).
const $ = s => document.querySelector(s), app = $("#app");
const KINDS = {}, SCREENS = {};
const S = {user: JSON.parse(localStorage.getItem("ed_user") || "null"), lang: localStorage.getItem("ed_lang") || "en", rules: {}, sheet: []};
const TX = {
  en: {check: "Check", next: "Continue", ok: "Correct!", no: "Not quite", ans: "Answer", go: "Start today’s session", home: "Home", streak: "day streak", lvl: "Level", today: "Today", weak: "Where you slip most", none: "No data yet: your mistakes will show up here.", due: "due", new: "new", phrases: "Useful phrases", ph: "Type in Spanish", subj: "Present subjunctive", name: "Your first name", hi: "Start", done: "Session complete", acc: "accuracy", more: "Another round", skip: "Skip", listen: "Listen", record: "Record", stop: "Stop", shadow: "Listen, then repeat out loud.", corrected: "Corrected", natural: "More natural", cards: "new review cards", llm: "The language model is unreachable (is Ollama running?).", mic: "Microphone or speech model unavailable.", fix: "Fix the mistake", write: "Write 4–8 sentences in Spanish.", offline: "Server unreachable.",
    k: {vocab: "Vocabulary", conj: "Conjugation", cloze: "Grammar", order: "Word order", text: "Reading", dictation: "Listening", speak: "Speaking", fix: "Correction"}},
  fr: {check: "Vérifier", next: "Continuer", ok: "Correct !", no: "Pas tout à fait", ans: "Réponse", go: "Commencer la session du jour", home: "Accueil", streak: "jours d’affilée", lvl: "Niveau", today: "Aujourd’hui", weak: "Tes points faibles", none: "Pas encore de données : tes erreurs apparaîtront ici.", due: "à revoir", new: "nouveaux", phrases: "Expressions utiles", ph: "Écris en espagnol", subj: "Subjonctif présent", name: "Ton prénom", hi: "Commencer", done: "Session terminée", acc: "de réussite", more: "Encore un tour", skip: "Passer", listen: "Écouter", record: "Enregistrer", stop: "Arrêter", shadow: "Écoute, puis répète à voix haute.", corrected: "Corrigé", natural: "Plus naturel", cards: "nouvelles cartes de révision", llm: "Le modèle de langue est injoignable (Ollama est-il lancé ?).", mic: "Micro ou modèle vocal indisponible.", fix: "Corrige l’erreur", write: "Écris 4 à 8 phrases en espagnol.", offline: "Serveur injoignable.",
    k: {vocab: "Vocabulaire", conj: "Conjugaison", cloze: "Grammaire", order: "Ordre des mots", text: "Lecture", dictation: "Écoute", speak: "Oral", fix: "Correction"}},
};
const T = k => TX[S.lang][k] ?? k;
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));
const json = async r => {
  if (!r.ok) {
    let d = "";
    try { d = (await r.json()).detail; } catch (e) { /* not JSON */ }
    const err = new Error(typeof d === "string" && d ? d : "server error, see the terminal running uvicorn");
    err.status = r.status;
    throw err;
  }
  return r.json();
};
function fail(e) {
  app.innerHTML = `<div class="card"><p class="no">${esc(e.status ? `${e.status}: ${e.message}` : T("offline"))}</p><button id="hm">${T("home")}</button></div>`;
  $("#hm").onclick = home;
}
const get = p => fetch("/api" + p).then(json);
const post = (p, o) => fetch("/api" + p, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(o)}).then(json);

// Free-text input with an accent bar; resolves with the typed string.
function typed(box, ph) {
  box.insertAdjacentHTML("beforeend", `<input id="in" type="text" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="${ph}"><div class="acc">${[..."áéíóúñü¿¡"].map(c => `<button data-ch="${c}" tabindex="-1">${c}</button>`).join("")}</div><button class="pri" id="ok">${T("check")}</button>`);
  const i = $("#in");
  i.focus();
  box.querySelectorAll("[data-ch]").forEach(b => b.onclick = () => { i.setRangeText(b.dataset.ch, i.selectionStart, i.selectionEnd, "end"); i.focus(); });
  return new Promise(res => {
    const go = () => i.value.trim() && res(i.value);
    $("#ok").onclick = go;
    i.onkeydown = e => { if (e.key === "Enter") go(); };
  });
}

KINDS.vocab = {ask: (it, box) => { box.innerHTML = `<div class="big">${esc(it.payload.prompt[S.lang])}</div>`; return typed(box, T("ph")); }};
KINDS.conj = {ask: (it, box) => { box.innerHTML = `<div class="big"><b>${esc(it.payload.verb)}</b> · ${esc(it.payload.person)}</div><div class="mut">${T("subj")}</div>`; return typed(box, T("ph")); }};
KINDS.cloze = {ask: (it, box) => new Promise(res => {
  box.innerHTML = `<div class="big">${esc(it.payload.sentence).replace("___", '<span class="blank"></span>')}</div>` + it.payload.options.map((o, i) => `<button class="opt" data-o="${i}">${i + 1}. ${esc(o)}</button>`).join("");
  box.querySelectorAll(".opt").forEach(b => b.onclick = () => res(it.payload.options[+b.dataset.o]));
})};
KINDS.order = {ask: (it, box) => new Promise(res => {
  const w = it.payload.words, idx = w.map((_, i) => i).sort(() => Math.random() - .5), sel = [];
  box.innerHTML = `<div class="big">${esc(it.payload.prompt[S.lang])}</div><div id="ans" class="chips"></div><hr><div id="pl" class="chips"></div><button class="pri" id="ok">${T("check")}</button>`;
  const draw = () => {
    $("#ans").innerHTML = sel.map(i => `<button class="chip" data-u="${i}">${esc(w[i])}</button>`).join("") || '<span class="mut">…</span>';
    $("#pl").innerHTML = idx.filter(i => !sel.includes(i)).map(i => `<button class="chip" data-w="${i}">${esc(w[i])}</button>`).join("");
    box.querySelectorAll("[data-u]").forEach(b => b.onclick = () => { sel.splice(sel.indexOf(+b.dataset.u), 1); draw(); });
    box.querySelectorAll("[data-w]").forEach(b => b.onclick = () => { sel.push(+b.dataset.w); draw(); });
  };
  $("#ok").onclick = () => sel.length === w.length && res(sel.map(i => w[i]).join(" "));
  draw();
})};

async function play() {
  let items;
  try { items = await get(`/session/${S.user.id}?n=20`); } catch (e) { return fail(e); }
  items = items.filter(it => KINDS[it.kind]);
  let n = 0, hits = 0, tot = 0, xp = 0;
  for (const it of items) {
    n++;
    const kind = (TX[S.lang].k[it.kind] || it.kind) + (it.kind === "vocab" ? " · " + it.tag : "");
    app.innerHTML = `<div class="row"><span class="mut">${n}/${items.length}</span><div class="bar"><i style="width:${(n - 1) / items.length * 100}%"></i></div><button id="skip">${T("skip")}</button><button id="quit">✕</button></div><div class="card"><div class="mut">${esc(kind)}</div><div id="box"></div><div id="fb"></div></div>`;
    const out = new Promise(r => { $("#skip").onclick = () => r(null); $("#quit").onclick = () => r(false); });
    const given = await Promise.race([KINDS[it.kind].ask(it, $("#box")), out]);
    if (given === false) return home();
    if (given === null) continue;
    let r;
    try { r = await post("/answer", {user_id: S.user.id, item_id: it.id, given}); } catch (e) { return fail(e); }
    tot++; if (r.verdict !== "wrong") hits++; xp += r.xp;
    document.querySelectorAll("#box button, #box input").forEach(e => e.disabled = true);
    const exp = Array.isArray(r.answer) ? r.answer.join(" · ") : r.answer, bad = r.verdict === "wrong";
    const why = r.explain || (S.rules[it.tag] || {})[S.lang] || "";
    $("#fb").innerHTML = `<div class="fb ${bad ? "no" : "ok"}"><p><b>${bad ? T("no") : T("ok")}</b>${r.verdict === "accent" ? " ✎" : ""}</p>${r.verdict === "exact" ? "" : `<p>${T("ans")}: <b>${esc(exp)}</b></p>`}${why ? `<p class="mut">${esc(why)}</p>` : ""}<p class="mut">+${r.xp} XP</p><button class="pri" id="nx">${T("next")}</button></div>`;
    await new Promise(res => { $("#nx").onclick = res; $("#nx").focus(); });
  }
  app.innerHTML = `<div class="card"><h1>${T("done")} 🎉</h1><p class="big">${tot ? Math.round(hits / tot * 100) : 0}% ${T("acc")}</p><p>+${xp} XP</p></div><button class="pri" id="more">${T("more")}</button><p></p><button id="hm">${T("home")}</button>`;
  $("#more").onclick = play; $("#hm").onclick = home;
}

async function home() {
  let st;
  try { st = await get(`/stats/${S.user.id}`); } catch (e) { return fail(e); }
  const mx = Math.max(60, ...st.days), lv = Math.floor(st.xp / 300) + 1;
  app.innerHTML = `<div class="row"><h1>Español Diario</h1><div class="lg">${["en", "fr"].map(l => `<button data-lg="${l}" class="${S.lang === l ? "on" : ""}">${l.toUpperCase()}</button>`).join("")}</div></div>
<div class="card"><div class="row"><span>🔥 <b>${st.streak}</b> ${T("streak")}</span><span>${T("lvl")} <b>${lv}</b> · ${st.xp} XP</span></div><div class="mut" style="margin:10px 0 4px">${T("today")}: ${st.today}/150 XP</div><div class="bar"><i style="width:${Math.min(100, st.today / 1.5)}%"></i></div></div>
<div class="card"><div class="cols">${st.days.map(x => `<i style="height:${x / mx * 100}%" title="${x} XP"></i>`).join("")}</div><div class="mut">14 d · XP</div></div>
<div class="card"><b>${T("weak")}</b>${st.weak.length ? st.weak.map(([t, c]) => `<div class="row"><span>${esc((S.rules[t] || {})[S.lang] || t)}</span><span class="no">×${c}</span></div>`).join("") : `<div class="mut">${T("none")}</div>`}</div>
<button class="pri" id="go">${T("go")}</button><p class="mut">${st.due} ${T("due")} · ${st.new} ${T("new")}</p>
<div class="nav">${Object.entries(SCREENS).map(([k, s]) => `<button data-sc="${k}">${s.label[S.lang]}</button>`).join("")}</div>
<details class="card"><summary>${T("phrases")}</summary>${S.sheet.map(r => `<div class="row" style="margin:6px 0"><b>${esc(r.es)}</b><span class="mut">${esc(r[S.lang])}</span></div>`).join("")}</details>`;
  $("#go").onclick = play;
  document.querySelectorAll("[data-lg]").forEach(b => b.onclick = () => { S.lang = b.dataset.lg; localStorage.setItem("ed_lang", S.lang); home(); });
  document.querySelectorAll("[data-sc]").forEach(b => b.onclick = () => SCREENS[b.dataset.sc].run());
}

async function boot() {
  try { [S.rules, S.sheet] = await Promise.all([get("/rules"), get("/sheet")]); } catch (e) { /* offline: home() will report it */ }
  if (S.user) return home();
  app.innerHTML = `<div class="card"><h1>Español Diario</h1><input id="nm" type="text" placeholder="${T("name")}"><p></p><button class="pri" id="hi">${T("hi")}</button></div>`;
  $("#hi").onclick = async () => {
    const name = $("#nm").value.trim();
    if (!name) return;
    S.user = await fetch("/api/users?name=" + encodeURIComponent(name), {method: "POST"}).then(json);
    localStorage.setItem("ed_user", JSON.stringify(S.user));
    home();
  };
}
window.addEventListener("load", boot);  // after the skill scripts have registered themselves
