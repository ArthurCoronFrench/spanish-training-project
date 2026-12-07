"use strict";
// Listening (CO): the sentence is spoken by the local TTS (Piper); the learner types what they hear.
Object.assign(TX.en, {noaudio: "Audio unavailable: install Piper (see README)."});
Object.assign(TX.fr, {noaudio: "Audio indisponible : installe Piper (voir le README)."});
KINDS.dictation = {ask: (it, box) => {
  const a = new Audio("/api/tts?text=" + encodeURIComponent(it.payload.text));
  box.innerHTML = `<div class="row"><button id="pl">▶ ${T("listen")}</button><select id="sp"><option value="1">1×</option><option value="0.75">0.75×</option><option value="0.5">0.5×</option></select></div><p id="au" class="mut"></p>`;
  const play = () => { a.playbackRate = +$("#sp").value; a.currentTime = 0; const p = a.play(); if (p) p.catch(() => {}); };
  a.onerror = () => { $("#au").textContent = T("noaudio"); };
  $("#pl").onclick = play;
  play();
  return typed(box, T("ph"));
}};
