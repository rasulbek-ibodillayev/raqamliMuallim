/* Admin «Dars ovozlari» (09.12): har mavzu nazariyasini teacher.js pleyeri kabi bo'laklab (window.rmTmCollect), matnlarni
   serverga yuboradi; ovozlarni fon vazifasi «tts_pre» Azure'da yaratadi. */
(function () {
  "use strict";
  var card = document.getElementById("voices");
  var box = document.querySelector("[data-voices-box]");
  var btn = document.querySelector("[data-voices-start]");
  var log = document.querySelector("[data-voices-log]");
  if (!card || !box || !btn) return;
  var topics = JSON.parse(card.dataset.topics || "[]");
  var url = card.dataset.url.replace(/0$/, "");
  var csrf = (document.querySelector('meta[name="csrf-token"]') || {}).content || "";

  function line(t) { var p = document.createElement("div"); p.textContent = t; log.appendChild(p); }

  btn.addEventListener("click", async function () {
    if (typeof window.rmTmCollect !== "function") { line("teacher.js yuklanmadi"); return; }
    btn.disabled = true;
    var total = 0, chars = 0;
    for (var i = 0; i < topics.length; i++) {
      var t = topics[i];
      try {
        var html = await fetch(url + t.id, { credentials: "same-origin" }).then(function (r) { return r.text(); });
        box.innerHTML = html;
        var texts = [];
        box.querySelectorAll("[data-voices-sec]").forEach(function (sec) { texts = texts.concat(window.rmTmCollect(sec)); });
        var r = await fetch(url + t.id, {
          method: "POST", credentials: "same-origin",
          headers: { "Content-Type": "application/json", Accept: "application/json", "X-CSRFToken": csrf },
          body: JSON.stringify({ texts: texts })
        }).then(function (r) { return r.json(); });
        total += r.n || 0;
        chars += r.chars || 0;
        line(t.code + " " + t.title + ": " + (r.n || 0) + " ta matn");
      } catch (e) {
        line(t.code + ": xato — " + e);
      }
    }
    box.innerHTML = "";
    line("Navbatga qo‘yildi: " + total + " ta matn, ≈ " + chars + " belgi (har format uchun). Ovozlar fon vazifasida yaratiladi.");
  });
})();
