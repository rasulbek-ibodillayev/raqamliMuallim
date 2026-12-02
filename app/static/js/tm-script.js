/* raqamliMuallim — «O'qituvchi rejimi» ssenariysi: blok qanday qadamlarga bo'linishi (pleyer — teacher.js va ekspert
   muharriri — content-editor.js bir xil qoidadan foydalanadi, shuning uchun ekspert yozgan izohlar to'g'ri qadamga tushadi).

   Ssenariy bazada: content_blocks.data.say — qatorlar ro'yxati, har biri blokning bitta bo'lagiga (qadamiga) mos:
     text, callout — gaplar (xatboshilar "\n\n" bilan, gaplar . ! ? … bilan ajraladi);
     code          — bo'sh bo'lmagan qatorlar;
     table         — jadval qatorlari (sarlavha qatori ham);
     mermaid       — chizma bosqichlari: N ta izoh bo'lsa, chizma elementlari N ta ketma-ket guruhga bo'linadi;
     image, formula — bitta izoh.
   Bo'sh qator — avtomatik matn (gapning o'zi, jadval katakchalari, rasm tavsifi; kod qatori — ovozsiz). */
(function () {
  "use strict";

  function sentences(text) {
    var out = (text || "").replace(/\s+/g, " ").trim().match(/[^.!?…]+(?:[.!?…]+["»”)]*)?\s*/g) || [];
    return out.map(function (s) { return s.trim(); }).filter(Boolean);
  }

  function paragraphs(text) {
    return (text || "").split("\n\n").filter(function (p) { return p.trim(); });
  }

  // Blok ma'lumotidan bo'laklar: [{show — ekranda nima, auto — izoh yozilmasa nima aytiladi}]
  function units(kind, d) {
    d = d || {};
    if (kind === "text" || kind === "callout") {
      var out = [];
      paragraphs(d.body || d.text).forEach(function (p) {
        sentences(p).forEach(function (s) { out.push({ show: s, auto: s }); });
      });
      return out;
    }
    if (kind === "code") {
      return (d.code || "").split("\n").filter(function (l) { return l.trim(); }).map(function (l) { return { show: l, auto: "" }; });
    }
    if (kind === "table") {
      var lines = typeof d.body === "string"
        ? d.body.split("\n").filter(function (r) { return r.trim(); }).map(function (r) { return r.split("|"); })
        : (d.head ? [d.head] : []).concat(d.rows || []);
      return lines.map(function (cells) {
        var c = cells.map(function (x) { return String(x).trim(); }).filter(Boolean);
        return { show: c.join(" | "), auto: c.join(" — ") };
      });
    }
    if (kind === "image") return [{ show: d.alt || "", auto: [d.alt, d.caption].filter(Boolean).join(". ") }];
    if (kind === "formula") return [{ show: d.tex || "", auto: "" }];
    return [];
  }

  // Qurilmadagi o'zbekcha ovoz (Web Speech API) yoki null; tabiiy (online/natural) ovoz ustun
  function voice() {
    if (!("speechSynthesis" in window)) return Promise.resolve(null);
    function find() {
      var uz = (window.speechSynthesis.getVoices() || []).filter(function (v) { return /^uz([-_]|$)/i.test(v.lang); });
      uz.sort(function (a, b) { return (/natural|online/i.test(b.name) ? 1 : 0) - (/natural|online/i.test(a.name) ? 1 : 0); });
      return uz[0] || null;
    }
    var v = find();
    if (v) return Promise.resolve(v);
    return new Promise(function (res) {
      var done = false;
      function fin() { if (!done) { done = true; res(find()); } }
      window.speechSynthesis.addEventListener("voiceschanged", fin, { once: true });
      setTimeout(fin, 1200);
    });
  }

  window.rmTm = { sentences: sentences, paragraphs: paragraphs, units: units, voice: voice,
                  kinds: ["text", "callout", "code", "table", "mermaid", "image", "formula"] };
})();
