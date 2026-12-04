"use strict";
// Reading comprehension (CE): a short text, one multiple-choice question per line, graded together.
KINDS.text = {ask: (it, box) => new Promise(res => {
  const p = it.payload, pick = p.questions.map(() => null);
  box.innerHTML = `<h3>${esc(p.title)}</h3><p class="read">${esc(p.text)}</p>` +
    p.questions.map((q, qi) => `<div class="q"><b>${esc(q.q)}</b>${q.options.map((o, oi) => `<button class="opt" data-q="${qi}" data-o="${oi}">${esc(o)}</button>`).join("")}</div>`).join("") +
    `<button class="pri" id="ok" disabled>${T("check")}</button>`;
  box.querySelectorAll(".opt").forEach(b => b.onclick = () => {
    const q = +b.dataset.q;
    pick[q] = p.questions[q].options[+b.dataset.o];
    box.querySelectorAll(`[data-q="${q}"]`).forEach(x => x.classList.toggle("sel", x === b));
    $("#ok").disabled = pick.includes(null);
  });
  $("#ok").onclick = () => res(JSON.stringify(pick));
})};
