"use strict";
// Speaking (EO): shadowing. Listen to the model sentence, repeat it aloud; Whisper transcribes, the server scores the words.
KINDS.speak = {ask: (it, box) => new Promise(res => {
  const text = it.payload.text, model = new Audio("/api/tts?text=" + encodeURIComponent(text));
  box.innerHTML = `<div class="big">${esc(text)}</div><p class="mut">${T("shadow")}</p><div class="row"><button id="pl">▶ ${T("listen")}</button><button class="pri" id="rec">● ${T("record")}</button></div><p id="st" class="mut"></p>`;
  $("#pl").onclick = () => { model.currentTime = 0; const p = model.play(); if (p) p.catch(() => {}); };
  let rec = null, chunks = [];
  $("#rec").onclick = async () => {
    if (rec && rec.state === "recording") return rec.stop();
    try {
      const stream = await navigator.mediaDevices.getUserMedia({audio: true});
      chunks = [];
      rec = new MediaRecorder(stream);
      rec.ondataavailable = e => chunks.push(e.data);
      rec.onstop = async () => {
        stream.getTracks().forEach(t => t.stop());
        $("#rec").disabled = true;
        $("#st").textContent = "…";
        try {
          const fd = new FormData();
          fd.append("audio", new Blob(chunks, {type: rec.mimeType}), "speech.webm");
          const r = await fetch("/api/speaking?target=" + encodeURIComponent(text), {method: "POST", body: fd}).then(json);
          $("#st").textContent = "👂 " + r.heard;
          res(r.heard);
        } catch (e) { $("#rec").disabled = false; $("#st").textContent = e.status ? e.message : T("mic"); }
      };
      rec.start();
      $("#rec").textContent = "■ " + T("stop");
    } catch (e) { $("#st").textContent = T("mic"); }
  };
})};
