"use strict";
// Writing (EE): free text corrected by the local LLM; each mistake comes back later as a 'fix' card.
const PROMPTS = ["Cuenta qué hiciste el fin de semana pasado.", "Escribe un correo a un compañero para cambiar una reunión.",
  "Da tu opinión sobre el último partido que viste.", "Recomienda un viaje a un amigo.",
  "Explica una noticia reciente con tus palabras.", "Cuenta un momento divertido de tu vida."];

SCREENS.write = {label: {en: "Writing", fr: "Écriture"}, run() {
  const prompt = PROMPTS[Math.floor(Date.now() / 864e5) % PROMPTS.length];
  app.innerHTML = `<div class="card"><div class="mut">${T("write")}</div><p class="big">${prompt}</p><textarea id="tx" rows="8"></textarea><button class="pri" id="go">${T("check")}</button><div id="out"></div></div><button id="hm">${T("home")}</button>`;
  $("#hm").onclick = home;
  $("#go").onclick = async () => {
    const text = $("#tx").value.trim();
    if (!text) return;
    $("#out").textContent = "…";
    try {
      const r = await post("/writing", {user_id: S.user.id, text, level: "B2", help_lang: S.lang === "fr" ? "French" : "English"});
      $("#out").innerHTML = `<h3>${T("corrected")}</h3><p>${esc(r.corrected)}</p><h3>${T("natural")}</h3><p>${esc(r.natural)}</p><ul>${(r.errors || []).map(e => `<li><s>${esc(e.span)}</s> → <b>${esc(e.fix)}</b> <span class="mut">${esc(e.why)}</span></li>`).join("")}</ul><p class="mut">+${r.new_cards} ${T("cards")}</p>`;
    } catch (e) { $("#out").textContent = (e.status === 503 ? T("llm") + " " : "") + e.message; }
  };
}};

KINDS.fix = {ask: (it, box) => {
  box.innerHTML = `<div class="mut">${T("fix")}</div><div class="big"><s>${esc(it.payload.wrong)}</s></div>`;
  return typed(box, T("ph"));
}};
