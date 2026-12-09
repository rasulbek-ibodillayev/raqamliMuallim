/* raqamliMuallim — darsda «O'qituvchi rejimi» (pilot, docs/talablar-va-yechimlar.md 12-bo'lim).

   Ekrandagi hamma narsani ovoz boshqaradi: matn gap-gap chiqadi (aytilayotgan so'z ajratiladi), sxema qalam bilan chizilgandek
   chiziladi, kod qatorma-qator yoziladi, jadval qatorma-qator ochiladi. Kutubxonasiz, server xotirasini band qilmaydi.

   Qadamlar bloklardan avtomatik tuziladi (lesson_topic.html: [data-tm-block] — blok turi, [data-tm-say] — ekspert yozgan
   ovozli matn, bo'lsa). Har qadam: {say — aytiladigan matn, units — ketma-ket ochiladigan elementlar, min — eng qisqa davomiylik}.

   Ovoz manbalari (engine):
   - speech — qurilmadagi o'zbekcha ovoz (Web Speech API): server diski 0, AI limiti 0;
   - silent — ovoz yo'q: subtitr, matn uzunligiga qarab vaqt;
   - (3-bosqich) server ovozi — bir marta yaratilgan fayl, shu interfeys orqali ulanadi. */

(function () {
  "use strict";

  var root = document.querySelector("[data-teacher]");
  if (!root) return;

  var REDUCED = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var READ_CPS = 22;               // harflar yozilish tezligi: inson o'qish tezligi (≈ 230 so'z/daq), belgi/soniya (1× da)
  var CPS = 18;                    // ovozsiz rejimda bitta gap qancha turadi, belgi/soniya (1× da)
  // Jadval, rasm, chizma, formula, kod sekinroq ochiladi: ko'rish, tahlil qilish va tushunish uchun vaqt; oxirida
  // «Tushunarli, davom et» / «Tushunmadim» so'raladi (o'quvchi o'zi davom ettiradi)
  var VISUAL = { table: 1, image: 1, mermaid: 1, formula: 1, code: 1 };
  var SLOW = 1.7;
  var SPEEDS = [1, 1.25, 1.5, 0.75];
  var store = {
    get: function (k) { try { return localStorage.getItem("tm:" + k); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem("tm:" + k, v); } catch (e) {} }
  };

  // ---------------- Matnni bo'laklash ----------------

  var sentences = window.rmTm.sentences;          // tm-script.js: muharrir bilan bir xil bo'laklash

  // Harflar: har belgi alohida <span class="tm-c"> (harfma-harf yozish uchun); ro'yxatini qaytaradi
  function letters(parent, text) {
    var out = [];
    Array.prototype.forEach.call(text, function (ch) {
      var c = document.createElement("span");
      c.className = "tm-c";
      c.textContent = ch;
      parent.appendChild(c);
      out.push(c);
    });
    return out;
  }

  // Elementning matnini harflarga ajratadi (sarlavhalar uchun)
  function charify(el) {
    if (!el) return [];
    if (el._tmChars) return el._tmChars;
    var out = [];
    (function walk(node) {
      Array.prototype.slice.call(node.childNodes).forEach(function (n) {
        if (n.nodeType === 3 && n.textContent) {
          var box = document.createDocumentFragment();
          out = out.concat(letters(box, n.textContent));
          node.replaceChild(box, n);
        } else if (n.nodeType === 1) walk(n);
      });
    })(el);
    el._tmChars = out;
    return out;
  }

  // <p> matnini gap → so'z → harf <span>lariga ajratadi; qadamlar ro'yxatini qaytaradi
  function splitParagraph(p) {
    var text = p.textContent;
    p.textContent = "";
    return sentences(text).map(function (s, i) {
      var sp = document.createElement("span");
      sp.className = "tm-sent";
      var chars = [], words = [];
      s.split(" ").forEach(function (w, k, all) {
        var ws = document.createElement("span");
        ws.className = "tm-w";
        chars = chars.concat(letters(ws, w));
        ws._tmEnd = chars.length;                 // so'z oxiri — shu harfgacha
        sp.appendChild(ws);
        words.push(ws);
        if (k < all.length - 1) chars = chars.concat(letters(sp, " "));
      });
      if (i) p.appendChild(document.createTextNode(" "));
      p.appendChild(sp);
      return { say: s, units: chars, words: words, box: sp };
    });
  }

  // Kod: har qator alohida <span class="tm-line"> (rang berilgan <span>lar qator chegarasida bo'linadi)
  function splitCode(codeEl) {
    var lines = [[]];
    function push(node) { lines[lines.length - 1].push(node); }
    Array.prototype.slice.call(codeEl.childNodes).forEach(function (n) {
      var parts = n.textContent.split("\n");
      parts.forEach(function (part, i) {
        if (i) lines.push([]);
        if (!part) return;
        if (n.nodeType === 3) push(document.createTextNode(part));
        else { var c = n.cloneNode(false); c.textContent = part; push(c); }
      });
    });
    codeEl.textContent = "";
    var out = [];
    lines.forEach(function (nodes, i) {
      var ln = document.createElement("span");
      ln.className = "tm-line";
      nodes.forEach(function (x) { ln.appendChild(x); });
      codeEl.appendChild(ln);
      if (i < lines.length - 1) codeEl.appendChild(document.createTextNode("\n"));
      if (ln.textContent.trim()) out.push(ln);
    });
    return out;
  }

  // Sxema: <img src="data:image/svg+xml;base64,…"> → xavfsiz inline SVG (faqat ruxsat etilgan teglar va atributlar)
  // Mermaid ranglari, shriftlari va to'ldirishi <style> va class orqali beriladi: ular saqlanadi (2026-12-04 — usiz mindmap
  // qora shakllar bo'lib chiqqan edi). CSS dan tashqi url(), @import va expression() olib tashlanadi — hech narsa yuklanmaydi.
  var SVG_TAGS = /^(svg|g|rect|circle|ellipse|line|path|polyline|polygon|text|tspan|defs|marker|title|desc|style)$/;
  var SVG_ATTR = /^(viewBox|width|height|x|y|x1|y1|x2|y2|cx|cy|r|rx|ry|d|dx|dy|points|fill|stroke|stroke-width|stroke-linecap|stroke-linejoin|stroke-dasharray|font-family|font-size|font-weight|font-style|text-anchor|dominant-baseline|alignment-baseline|transform|opacity|fill-opacity|stroke-opacity|id|class|style|markerWidth|markerHeight|markerUnits|refX|refY|orient|marker-end|marker-start|preserveAspectRatio|xmlns)$/;
  var svgSeq = 0;
  function safeCss(css) {
    return css.replace(/@import[^;]*;?/gi, "").replace(/expression\s*\(/gi, "(")
      .replace(/url\(\s*(['"]?)(?!#)[^)]*\)/gi, "none");
  }
  function inlineSvg(img) {
    var m = /^data:image\/svg\+xml;base64,(.*)$/.exec(img.getAttribute("src") || "");
    if (!m) return null;
    var src;
    try { src = new TextDecoder().decode(Uint8Array.from(atob(m[1]), function (c) { return c.charCodeAt(0); })); } catch (e) { return null; }
    var doc = new DOMParser().parseFromString(src, "image/svg+xml");
    var svgIn = doc.documentElement;
    if (!svgIn || svgIn.nodeName !== "svg") return null;
    var NS = "http://www.w3.org/2000/svg";
    // Mermaid hamma sxemaga id="my-svg" beradi: sahifadagi bir nechta sxemaning uslublari aralashmasin
    var uid = "tm-svg-" + (++svgSeq), own = new RegExp((svgIn.getAttribute("id") || "my-svg").replace(/[^\w-]/g, ""), "g");
    function copy(el) {
      if (!SVG_TAGS.test(el.nodeName)) return null;
      var out = document.createElementNS(NS, el.nodeName);
      Array.prototype.slice.call(el.attributes).forEach(function (a) {
        var v = a.value;
        if (!SVG_ATTR.test(a.name) || /url\(\s*['"]?(?!#)/i.test(v) || /javascript:/i.test(v)) return;
        if (a.name === "style") v = safeCss(v);
        out.setAttribute(a.name, v.replace(own, uid));
      });
      Array.prototype.slice.call(el.childNodes).forEach(function (c) {
        if (c.nodeType === 3) out.appendChild(document.createTextNode(el.nodeName === "style" ? safeCss(c.textContent).replace(own, uid) : c.textContent));
        else if (c.nodeType === 1 && el.nodeName !== "style") { var k = copy(c); if (k) out.appendChild(k); }
      });
      return out;
    }
    var svg = copy(svgIn);
    if (!svg) return null;
    svg.setAttribute("class", "lesson-diagram tm-svg");
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", img.getAttribute("alt") || "");
    return svg;
  }

  function svgUnits(svg) {
    return Array.prototype.slice.call(svg.querySelectorAll("rect, circle, ellipse, line, path, polyline, polygon, text"))
      .filter(function (el) { return !el.closest("defs, marker"); });
  }

  // ---------------- Qadamlar ----------------

  // Ekspert ssenariysi (data.say, tm-script.js): k-bo'lak uchun izoh; bo'sh bo'lsa — avtomatik matn
  function script(el) {
    try { var a = JSON.parse(el.dataset.tmScript || "[]"); return Array.isArray(a) ? a : []; } catch (e) { return []; }
  }

  // Mashq (quiz bloki, practice.js): o'qituvchi savolni aytadi va o'quvchi javob berguncha (rm-practice hodisasi)
  // yoki «Keyingi qadam» bosilguncha kutadi
  function practiceStep(el) {
    var box = el.querySelector("[data-practice]");
    if (!box) return [];
    var head = box.querySelector(".practice-head"), q = box.querySelector(".practice-q");
    var text = [head && head.textContent.trim(), q && q.textContent.trim()].filter(Boolean).join(". ");
    return [{ say: text, units: [el], kind: "fade", min: 800, block: el, wait: box }];
  }

  function blockSteps(el) {
    var kind = el.dataset.tmBlock, steps = [];
    if (kind === "quiz") return practiceStep(el);
    if (!el.firstElementChild) return steps;                     // ko'rsatilmaydigan blok (masalan, yechimli masala)
    var sc = script(el), has = sc.some(function (x) { return typeof x === "string" && x.trim(); });
    function say(k, auto) { var x = sc[k]; return typeof x === "string" && x.trim() ? x.trim() : auto; }
    // Butun blok uchun ovozli matn (audio_text) — ssenariy yo'q bo'lsa; matn blokida e'tiborsiz (gap-gap sinxron muhimroq)
    var whole = !has && kind !== "text" ? el.dataset.tmSay : "";
    var title = el.querySelector("h3, figcaption.eyebrow");
    function head() {
      if (title && title.textContent.trim()) steps.push({ say: title.textContent.trim(), units: charify(title), kind: "words", box: title });
    }
    if (whole) return [{ say: whole, units: [el], kind: "block", min: 1500, block: el }];
    var n = 0;                                                    // bo'lak raqami (tm-script.js tartibida)
    if (kind === "text" || kind === "callout") {
      head();
      if (kind !== "text" && el.querySelector(".strong")) {
        var t = el.querySelector(".strong");
        steps.push({ say: t.textContent.trim(), units: charify(t), kind: "words", box: t });
      }
      el.querySelectorAll("p").forEach(function (p) {
        splitParagraph(p).forEach(function (x) { steps.push({ say: say(n++, x.say), units: x.units, words: x.words, box: x.box, kind: "words" }); });
      });
    } else if (kind === "code") {
      var code = el.querySelector("pre code");
      var lines = code ? splitCode(code) : [];
      steps.push({ say: title ? title.textContent.trim() : rmT("tmCode"), units: [title, el.querySelector(".code")].filter(Boolean), kind: "fade" });
      if (has) {                                                  // qatorma-qator izoh bilan
        lines.forEach(function (ln) { steps.push({ say: say(n++, ""), units: [ln], kind: "type", min: 300 + ln.textContent.length * 28 }); });
      } else {
        var chars = lines.reduce(function (c, l) { return c + l.textContent.length; }, 0);
        steps.push({ say: "", units: lines, kind: "type", min: Math.min(9000, 300 + chars * 28) });
      }
    } else if (kind === "table") {
      head();
      steps.push({ say: "", units: [el.querySelector(".table-wrap")].filter(Boolean), kind: "fade", min: 1 });
      el.querySelectorAll("tr").forEach(function (row) {
        var cells = Array.prototype.map.call(row.children, function (c) { return c.textContent.trim(); }).filter(Boolean);
        steps.push({ say: say(n++, cells.join(" — ")), units: [row], kind: "fade", min: 700 });
      });
    } else if (kind === "mermaid" || kind === "image") {
      var img = el.querySelector("img");
      var svg = kind === "mermaid" && img ? inlineSvg(img) : null;
      var cap = el.querySelector("figcaption");
      var text = [img && img.getAttribute("alt"), kind === "image" && cap ? cap.textContent : ""].filter(Boolean).join(". ")
        || (title ? title.textContent.trim() : "");
      if (svg) {
        img.hidden = true;
        img.dataset.tmSwapped = "1";
        img.insertAdjacentElement("afterend", svg);
        var units = svgUnits(svg), parts = Math.max(1, kind === "mermaid" && has ? sc.length : 1);
        for (var k = 0; k < parts; k++) {                         // chizma bosqichlari: elementlar teng guruhlarga
          var chunk = units.slice(Math.round(k * units.length / parts), Math.round((k + 1) * units.length / parts));
          steps.push({ say: say(k, k ? "" : text), units: (k ? [] : [el]).concat(chunk), kind: "draw",
                       min: Math.min(12000, 600 + chunk.length * 450) });
        }
      } else {
        steps.push({ say: say(0, text), units: [el], kind: "fade", min: 1200 });
        for (var j = 1; kind === "mermaid" && j < sc.length; j++) steps.push({ say: say(j, ""), units: [], kind: "fade", min: 600 });
      }
    } else if (kind === "formula") {
      head();
      steps.push({ say: say(0, ""), units: [el.querySelector(".code") || el], kind: "fade", min: 1500 });
    } else {
      steps.push({ say: "", units: [el], kind: "fade", min: 600 });
    }
    steps.forEach(function (x) { x.block = el; });
    if (VISUAL[kind] && steps.length) {
      steps.forEach(function (x) { if (x.min) x.min = Math.round(x.min * SLOW); });
      steps[steps.length - 1].look = { id: el.dataset.tmId, kind: kind, el: el };
    }
    return steps;
  }

  // Ekspert savol yozmagan kichik mavzu uchun avtomatik diqqat savoli: shu qismda aytilgan gapdan bitta so'z tushirib
  // qoldiriladi, variantlar — o'sha so'z va shu qismdagi boshqa so'zlar. AI va server kerak emas, javob saqlanmaydi.
  var WORD = /^[A-Za-z\u00C0-\u024F\u0400-\u04FF\u2018\u2019\u02BB\u02BC'-]+$/;
  // Yordamchi so'zlar savolga ham, variantga ham olinmaydi (ma'nosiz savol bo'lmasin)
  var STOP = /^(uchun|bilan|kerak|mumkin|emas|yoki|hamda|lekin|keyin|orqali|qilib|bo‘lib|bo'lib|shuning|ammo|faqat|hamma|barcha|ushbu|shunday|qanday|nima|agar)$/i;
  function clean(w) { var c = w.replace(/^[«"“(]+|[»"”).,;:!?…]+$/g, ""); return STOP.test(c) ? "" : c; }
  function shuffle(a) { for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function autoAsk(steps) {
    var pool = {}, cands = [];
    steps.forEach(function (x) {
      (x.words || []).forEach(function (w) { var c = clean(w.textContent); if (c.length >= 4 && WORD.test(c)) pool[c.toLowerCase()] = c; });
    });
    steps.forEach(function (x) {
      if (!x.words || x.words.length < 5) return;
      var own = {};
      x.words.forEach(function (w) { own[clean(w.textContent).toLowerCase()] = 1; });
      x.words.forEach(function (w, k) {
        var c = clean(w.textContent);
        if (k && c.length >= 5 && WORD.test(c)) cands.push({ x: x, k: k, word: c, own: own });
      });
    });
    shuffle(cands);
    for (var n = 0; n < cands.length; n++) {
      var c = cands[n];
      var others = shuffle(Object.keys(pool).filter(function (k) { return !c.own[k]; })).slice(0, 2).map(function (k) { return pool[k]; });
      if (others.length < 2) continue;
      var parts = c.x.words.map(function (w) { return w.textContent; });
      parts[c.k] = parts[c.k].replace(c.word, "_____");
      var text = parts.join(" ");
      return { kind: "ask", say: rmT("tmAskGapSay") + " " + text.replace("_____", "…"), units: [],
               q: { text: text, options: [c.word].concat(others), answer: 0, label: rmT("tmAskGap") } };
    }
    return null;
  }

  function sectionSteps(sec) {
    var steps = [];
    var h = sec.querySelector(".prose h1, .prose h2");
    var eb = sec.querySelector(".prose .eyebrow");
    if (h) steps.push({ say: h.textContent.trim(), units: charify(eb).concat(charify(h)), kind: "words", box: h, block: h.parentNode });
    sec.querySelectorAll("[data-tm-block]").forEach(function (b) { steps = steps.concat(blockSteps(b)); });
    if (!steps.some(function (x) { return x.kind === "ask" || x.wait; })) {
      var auto = autoAsk(steps);
      if (auto) steps.push(auto);
    }
    var test = sec.querySelector(".lesson-test");
    // Dars oqimi: usul va kirish savoli yechimi (data-tm-tail) — tushuntirish tugagach, tekshiruv bilan birga ochiladi
    var tail = Array.prototype.slice.call(sec.querySelectorAll("[data-tm-tail]"));
    steps.push({ say: rmT("tmCheck"), units: [test].concat(tail).filter(Boolean), kind: "check", block: test, section: sec });
    return steps;
  }

  // Ovozlarni oldindan tayyorlash (admin «Dars ovozlari», 09.12): pleyer aytadigan matnlar aynan shu bo'laklash bilan
  // olinadi — server ovoz faylini matn xeshi bo'yicha topadi, bo'laklash bir xil bo'lmasa fayl ishlatilmay qolardi.
  // Avtomatik diqqat savoli (ask) tasodifiy — u tinglash paytida yaratiladi.
  if (root.hasAttribute("data-tm-collect")) {
    window.rmTmCollect = function (sec) {
      return sectionSteps(sec).filter(function (x) { return x.kind !== "ask"; })
        .map(function (x) { return (x.say || "").replace(/\s+/g, " ").trim(); }).filter(Boolean);
    };
    return;
  }

  // ---------------- Ovoz manbalari ----------------

  var pickVoice = window.rmTm.voice;               // tm-script.js

  // Gapdagi c-belgi turgan so'zning boshi (pauzadan keyin ovoz shu so'zdan davom etadi)
  function wordStart(text, c) {
    if (c <= 0) return 0;
    if (c >= text.length) return text.length;
    return text.lastIndexOf(" ", c - 1) + 1;
  }

  // Server ovozi (3-bosqich, services/tts.py): qurilmada o'zbekcha ovoz bo'lmasa. Har matn uchun bir marta URL so'raladi
  // (ovoz serverda bir marta yaratiladi, fayl brauzer keshida qoladi). Ulanmagan bo'lsa — butun dars ovozsiz davom etadi.
  var probe = document.createElement("audio");
  var FMT = probe.canPlayType && probe.canPlayType('audio/webm; codecs="opus"') ? "webm"
          : (probe.canPlayType && probe.canPlayType("audio/mpeg") ? "mp3" : "");
  var urls = {}, serverDown = false;
  function voiceUrl(text, block) {
    text = (text || "").replace(/\s+/g, " ").trim();
    if (!text || serverDown || !FMT || !root.dataset.ttsUrl) return Promise.resolve(null);
    var key = FMT + "|" + text;
    if (!urls[key]) {
      urls[key] = fetch(root.dataset.ttsUrl, {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json",
                   "X-CSRFToken": (document.querySelector('meta[name="csrf-token"]') || {}).content || "" },
        body: JSON.stringify({ topic: Number(root.dataset.topicId), block: block ? Number(block) : null, text: text, fmt: FMT })
      }).then(function (r) { return r.json().catch(function () { return {}; }); })
        .then(function (j) {
          if (j.ok) return j.url;
          if (j.error === "off" || j.error === "auth") serverDown = true;     // Azure ulanmagan: boshqa so'ramaymiz
          if (j.error !== "text") delete urls[key];                         // band yoki limit — keyinroq yana urinadi
          return null;
        })
        .catch(function () { delete urls[key]; return null; });
    }
    return urls[key];
  }
  function blockId(st) { return st && st.block && st.block.dataset ? st.block.dataset.tmId : null; }
  function prefetch(from) {             // keyingi ikki bo'lak oldindan tayyorlanadi: gaplar orasida pauza bo'lmasin
    if (!engine().server) return;
    for (var k = from; k < Math.min(state.steps.length, from + 2); k++) {
      var st = state.steps[k];
      if (st && st.say) voiceUrl(st.say, blockId(st)).then(function (u) { if (u) fetch(u).catch(function () {}); });
    }
  }

  // Matnni from-belgidan aytadi; onProgress(0..1 — butun matnga nisbatan), onEnd().
  // Qaytaradi: {stop(), pos() — aytilayotgan so'zning boshi (belgi)}
  function speak(engine, text, rate, from, onProgress, onEnd) {
    var len = text.length, rest = text.slice(from), base = len ? from / len : 1, at = from;
    var start = performance.now(), est = Math.max(rest ? 600 : 0, rest.length / (CPS * rate) * 1000), raf = 0, ended = false, gotBoundary = false;
    function frac() { return Math.min(0.97, (performance.now() - start) / (est || 1)); }
    function tick() {
      if (ended) return;
      if (!gotBoundary) { var p = frac(); onProgress(base + (1 - base) * p); at = from + Math.floor(rest.length * p); }
      raf = requestAnimationFrame(tick);
    }
    function finish() { if (ended) return; ended = true; at = len; cancelAnimationFrame(raf); onProgress(1); onEnd(); }
    function pos() { return at; }
    if (!rest.trim()) { var t0 = setTimeout(finish, 0); return { stop: function () { ended = true; clearTimeout(t0); }, pos: pos }; }
    if (engine.voice) {
      var u = new SpeechSynthesisUtterance(rest);
      u.voice = engine.voice; u.lang = engine.voice.lang; u.rate = rate;
      u.onboundary = function (e) {
        if (e.name === "word" || e.charIndex) {
          gotBoundary = true;
          at = from + e.charIndex;
          onProgress(Math.min(0.99, (from + e.charIndex + (e.charLength || 1)) / len));
        }
      };
      u.onend = finish;
      u.onerror = function (e) { if (e.error !== "interrupted" && e.error !== "canceled") finish(); };
      window.speechSynthesis.cancel();
      window.speechSynthesis.speak(u);
      raf = requestAnimationFrame(tick);
      return { stop: function () { ended = true; cancelAnimationFrame(raf); u.onend = u.onerror = u.onboundary = null; window.speechSynthesis.cancel(); }, pos: pos };
    }
    if (engine.server) {
      var audio = null, fallback = 0;
      gotBoundary = true;                                                    // ovoz yuklanguncha yozuv ham kutadi
      var silent = function () {                                             // fayl yo'q yoki o'ynamadi: vaqt bo'yicha
        if (ended) return;
        audio = null; gotBoundary = false; start = performance.now();
        fallback = setTimeout(finish, est);
      };
      var drive = function () {
        if (ended) return;
        if (audio && audio.duration && isFinite(audio.duration)) {
          var p = Math.min(0.99, audio.currentTime / audio.duration);
          onProgress(p); at = Math.floor(p * len);
        }
        raf = requestAnimationFrame(drive);
      };
      voiceUrl(text, engine.block).then(function (url) {
        if (ended) return;
        if (!url) { silent(); raf = requestAnimationFrame(tick); return; }
        audio = new Audio(url);
        audio.preservesPitch = true;
        audio.playbackRate = rate;
        audio.onloadedmetadata = function () { if (from && isFinite(audio.duration)) audio.currentTime = audio.duration * from / len; };
        audio.onended = finish;
        audio.onerror = function () { if (!ended) { silent(); raf = requestAnimationFrame(tick); } };
        var pr = audio.play();
        if (pr && pr.catch) pr.catch(function () { if (!ended && audio) { audio.onerror = null; silent(); raf = requestAnimationFrame(tick); } });
        raf = requestAnimationFrame(drive);
      });
      return { stop: function () {
        ended = true; clearTimeout(fallback); cancelAnimationFrame(raf);
        if (audio) { audio.onended = audio.onerror = null; audio.pause(); audio.removeAttribute("src"); audio.load(); audio = null; }
      }, pos: pos };
    }
    var timer = setTimeout(finish, est);                                     // ovozsiz: matn uzunligiga qarab
    raf = requestAnimationFrame(tick);
    return { stop: function () { ended = true; clearTimeout(timer); cancelAnimationFrame(raf); }, pos: pos };
  }

  // ---------------- Ko'rsatish ----------------

  function hideAll(steps) {
    steps.forEach(function (s) {
      s.units.forEach(function (u) { if (u) u.classList.add("tm-pending"); });
      if (s.block && s.block.classList) s.block.classList.add("tm-pending-block");
    });
  }

  function showUnit(u, kind) {
    if (!u || !u.classList.contains("tm-pending")) return;
    u.classList.remove("tm-pending");
    if (REDUCED) return;
    if (kind === "draw" && u instanceof SVGGeometryElement && u.nodeName !== "text") {
      var len = 0;
      try { len = u.getTotalLength(); } catch (e) {}
      if (len > 0) {
        if (getComputedStyle(u).stroke === "none") u.classList.add("tm-outline");   // chizig'i yo'q shakl: avval qalam izi
        u.style.strokeDasharray = len;
        u.style.strokeDashoffset = len;
        u.classList.add("tm-drawing");
        u.getBoundingClientRect();
        u.style.strokeDashoffset = "0";
        setTimeout(function () { u.classList.add("tm-filled"); }, 500);
        setTimeout(function () { u.style.strokeDasharray = u.style.strokeDashoffset = ""; u.classList.remove("tm-drawing", "tm-outline", "tm-filled"); }, 950);
        return;
      }
    }
    u.classList.add(kind === "type" ? "tm-typing" : "tm-in");
  }

  // Matn qadami: harflar t (0..1) ulushigacha yoziladi, aytilayotgan so'z (spoken) ajratiladi
  function typeStep(step, t, spoken) {
    if (step.block && step.block.classList) step.block.classList.remove("tm-pending-block");
    var chars = step.units, n = t >= 1 ? chars.length : Math.floor(t * chars.length);
    for (var i = step.shown || 0; i < n; i++) chars[i].classList.remove("tm-pending");
    if (n !== step.shown) {
      if (step.caret) step.caret.classList.remove("tm-caret");
      step.caret = n && n < chars.length ? chars[n - 1] : null;
      if (step.caret) step.caret.classList.add("tm-caret");
      step.shown = n;
    }
    if (!step.words) return;
    var at = spoken >= 1 ? -1 : Math.floor(spoken * chars.length), now = null;
    for (var k = 0; at >= 0 && k < step.words.length; k++) { if (at < step.words[k]._tmEnd) { now = step.words[k]; break; } }
    if (now !== step.now) {
      if (step.now) step.now.classList.remove("tm-now");
      if (now && now._tmEnd <= n) now.classList.add("tm-now"); else now = null;
      step.now = now;
    }
  }

  function showStepAt(step, p) {
    if (step.kind === "words") { typeStep(step, p, 1); return; }
    if (step.block && step.block.classList) step.block.classList.remove("tm-pending-block");
    var units = step.units.filter(Boolean);
    if (!units.length) return;
    var total = 0, w = units.map(function (u) { var n = (u.textContent || "").length || 8; total += n; return n; });
    var acc = 0, last = null;
    units.forEach(function (u, i) {
      if (step.kind === "draw" && !(u instanceof SVGElement)) { showUnit(u, "fade"); return; }
      if (p >= 1 || acc / total <= p) { showUnit(u, step.kind); last = u; }
      acc += w[i];
    });
  }

  function inView(el) {
    var r = el.getBoundingClientRect();
    return r.top >= 70 && r.bottom <= window.innerHeight - 110;
  }

  // ---------------- Pleyer ----------------

  var bar = document.querySelector("[data-tm-bar]");
  if (!bar) return;
  var btnPlay = bar.querySelector("[data-tm-play]");
  var btnSpeed = bar.querySelector("[data-tm-speed]");
  var prog = bar.querySelector("[data-tm-progress]");
  var checkCard = document.querySelector("[data-tm-checkcard]");

  var state = { steps: [], i: 0, playing: false, run: null, engine: { voice: null }, rate: parseFloat(store.get("rate")) || 1, active: false };

  function setPlayIcon() {
    btnPlay.setAttribute("aria-label", state.playing ? rmT("tmPause") : rmT("tmPlay"));
    btnPlay.querySelector("use").setAttribute("href", state.playing ? "#i-pause" : "#i-play");
  }

  function stopRun() { if (state.run) { state.run.stop(); state.run = null; } }

  // Joriy qadam qayerda to'xtaganini eslab qoladi (pauza, tezlik, ovozni o'chirish) — keyin shu joydan davom etadi
  function hold() {
    if (state.run && state.run.snap) state.steps[state.i].at = state.run.snap();
    stopRun();
  }

  // Qadamni yana yashiradi (orqaga o'tilganda qayta yoziladi, yozilgan matn ustidan yurmaydi)
  function rehide(st) {
    st.units.forEach(function (u) {
      if (!u || !u.classList) return;
      u.classList.remove("tm-in", "tm-typing", "tm-caret", "tm-now");
      u.classList.add("tm-pending");
    });
    if (st.words) st.words.forEach(function (w) { w.classList.remove("tm-now"); });
    st.done = false; st.shown = 0; st.now = st.caret = null; st.at = null;
  }

  function engine() {
    if (state.muted) return { voice: null };
    return state.engine.server ? { server: true, block: blockId(state.steps[state.i]) } : state.engine;
  }

  function play(i, resume) {
    stopRun();
    if (i >= state.steps.length) { finish(); return; }
    state.i = Math.max(0, i);
    for (var k = 0; k < state.i; k++) {                 // o'tkazib yuborilgan va tugagan qadamlar to'liq ko'rinadi
      if (!state.steps[k].done) { showStepAt(state.steps[k], 1); state.steps[k].done = true; }
    }
    var step = state.steps[state.i];
    // Mashq (dars oqimi): oyna qadam boshlanishi bilan ochiladi — sahifada oldin ko'rinib, keyin oynaga o'tmasin
    if (step.wait && !step.wait.dataset.solved && step.wait.closest("[data-practice-gate]") && window.rmPractice) {
      showStepAt(step, 1);
      window.rmPractice.open(step.wait);
    }
    prog.style.width = Math.round(100 * state.i / state.steps.length) + "%";
    var focus = step.box || step.units.filter(Boolean)[0] || step.block;
    if (focus && focus.scrollIntoView && !inView(focus)) {
      focus.scrollIntoView({ behavior: REDUCED ? "auto" : "smooth", block: "center" });
    }
    if (step.kind === "check") { showStepAt(step, 1); checkpoint(step); return; }
    if (step.kind === "ask") { ask(step); return; }
    var r = resume ? step.at : null, text = step.say || "", rate0 = state.rate;
    step.at = null;
    var min = (step.min || 0) / state.rate, spoken = r ? r.spoken : 0, said = false;
    var t0 = performance.now() - (r ? r.elapsed * r.rate / state.rate : 0);    // davom: o'tgan vaqt saqlanadi, yozuv o'sha harfdan davom etadi
    if (step.kind === "words") {                         // harflar o'qish tezligida yoziladi; ovozdan orqada qolmaydi
      if (!r) step.shown = 0;
      min = Math.max(min, step.units.length / (READ_CPS * state.rate) * 1000);
    }
    function upd() {
      var el = performance.now() - t0;
      if (step.kind === "words") typeStep(step, REDUCED ? 1 : Math.max(spoken, Math.min(1, el / min)), spoken);
      else showStepAt(step, Math.min(spoken, min ? el / min : 1));
    }
    var loop = function () { if (state.run === run) { upd(); if (!(said && performance.now() - t0 >= min)) requestAnimationFrame(loop); } };
    var from = r ? wordStart(text, r.char) : 0;          // ovoz to'xtagan so'zning boshidan
    if (r && text.length) spoken = Math.min(spoken, from / text.length);
    var run = speak(engine(), text, state.rate, from, function (p) { spoken = p; }, function () {
      said = true; spoken = 1;
      var wait = Math.max(0, min - (performance.now() - t0));
      setTimeout(function () {
        if (state.run !== run || !state.playing) return;
        showStepAt(step, 1);
        if (step.look) { look(step); return; }           // vizual blok: o'quvchi o'zi davom ettiradi
        if (step.wait && !step.wait.dataset.solved) {    // mashq: javob berilgach davom etadi
          if (step.wait.closest("[data-practice-gate]") && window.rmPractice) window.rmPractice.open(step.wait);   // oynada
          step.wait.addEventListener("rm-practice", function () {
            if (state.run === run && state.playing && state.steps[state.i] === step) play(state.i + 1);
          }, { once: true });
          return;
        }
        play(state.i + 1);
      }, wait + (step.kind === "words" ? 120 : 260));
    });
    run.snap = function () { return { elapsed: performance.now() - t0, spoken: spoken, char: run.pos(), rate: rate0 }; };
    prefetch(state.i + 1);
    state.run = run;
    requestAnimationFrame(loop);
  }

  // ---------------- Nazorat savoli ----------------

  var askCard = document.querySelector("[data-tm-ask]");
  var asking = null;                   // {step, timer, voice, done}

  function closeAsk(now) {
    if (!asking || !askCard) return;
    clearTimeout(asking.timer);
    if (asking.voice) asking.voice.stop();
    asking = null;
    if (now || REDUCED) { askCard.hidden = true; askCard.classList.remove("tm-ask-out"); return; }
    askCard.classList.add("tm-ask-out");
    setTimeout(function () { if (!asking) { askCard.hidden = true; askCard.classList.remove("tm-ask-out"); } }, 340);
  }

  function ask(step) {
    if (!askCard) { play(state.i + 1); return; }
    closeAsk(true);
    closeLook(true);
    var q = step.q, cur = { step: step, timer: 0, voice: null, done: false };
    asking = cur;
    askCard.querySelector("[data-tm-ask-label]").textContent = q.label;
    var qEl = askCard.querySelector("[data-tm-ask-q]");
    qEl.textContent = "";
    q.text.split("_____").forEach(function (part, k) {
      if (k) { var g = document.createElement("span"); g.className = "tm-gap"; qEl.appendChild(g); }
      qEl.appendChild(document.createTextNode(part));
    });
    askCard.querySelector("[data-tm-ask-msg]").textContent = "";
    var box = askCard.querySelector("[data-tm-ask-opts]"), buttons = [];
    box.textContent = "";
    shuffle(q.options.map(function (x, k) { return k; })).forEach(function (k, n) {
      var b = document.createElement("button"), key = document.createElement("span");
      b.type = "button";
      b.className = "btn btn-outline btn-block tm-opt";
      key.className = "tm-opt-key";
      key.textContent = String(n + 1);
      b.appendChild(key);
      b.appendChild(document.createTextNode(q.options[k]));
      b._tmK = k;
      b.addEventListener("click", function () { answer(cur, k, buttons); });
      buttons.push(b);
      box.appendChild(b);
    });
    askCard.classList.remove("tm-ask-out");
    askCard.hidden = false;
    if (engine().voice && step.say) cur.voice = speak(engine(), step.say, state.rate, 0, function () {}, function () {});
    buttons[0].focus({ preventScroll: true });
  }

  function answer(cur, k, buttons) {
    if (asking !== cur || cur.done) return;
    cur.done = true;
    if (cur.voice) cur.voice.stop();
    var q = cur.step.q, ok = k === q.answer;
    buttons.forEach(function (b) {
      b.disabled = true;
      if (b._tmK === q.answer) b.classList.add("is-right");
      else if (b._tmK === k) b.classList.add("is-wrong");
    });
    var text = ok ? rmT("tmRight") : rmT("tmWrong", { a: q.options[q.answer] });
    askCard.querySelector("[data-tm-ask-msg]").textContent = text;
    if (engine().voice) cur.voice = speak(engine(), text, state.rate, 0, function () {}, function () {});
    // Javobdan keyin karta yo'qoladi va dars o'zi davom etadi (xato bo'lsa — to'g'ri javobni o'qishga ko'proq vaqt)
    cur.timer = setTimeout(function () {
      if (asking !== cur) return;
      closeAsk();
      state.playing = true;
      setPlayIcon();
      play(state.i + 1);
    }, ok ? 1300 : 2600);
  }

  // ---------------- «Tushunarli bo'ldimi?» (vizual blokdan keyin) ----------------

  var lookCard = document.querySelector("[data-tm-look]");
  var looking = null;                  // {step, n — nechta tushuntirish olindi, ctl — fetch, voice}

  function lookEl(sel) { return lookCard.querySelector(sel); }

  function closeLook(now) {
    if (!looking || !lookCard) return;
    if (looking.ctl) looking.ctl.abort();
    if (looking.voice) looking.voice.stop();
    looking = null;
    if (now || REDUCED) { lookCard.hidden = true; lookCard.classList.remove("tm-ask-out"); return; }
    lookCard.classList.add("tm-ask-out");
    setTimeout(function () { if (!looking) { lookCard.hidden = true; lookCard.classList.remove("tm-ask-out"); } }, 340);
  }

  // Blok karta ostida qolmasin: karta ochilgach (oldingi silliq aylantirish tugagach) va tushuntirish chiqqach tekshiriladi
  function keepAbove(el) {
    if (!el || !el.getBoundingClientRect) return;
    setTimeout(function () {
      if (!looking || lookCard.hidden) return;
      var c = lookCard.getBoundingClientRect(), b = el.getBoundingClientRect();
      var over = b.bottom - (c.top - 12);
      if (over > 0) window.scrollTo({ top: window.scrollY + Math.max(0, Math.min(over, b.top - 70)), behavior: REDUCED ? "auto" : "smooth" });
    }, REDUCED ? 0 : 450);
  }

  function look(step) {
    if (!lookCard || !step.look.id) { play(state.i + 1); return; }
    closeLook(true);
    looking = { step: step, n: 0, ctl: null, voice: null };
    var q = rmT("tmLook", { k: rmT("tmK_" + step.look.kind) });
    lookEl("[data-tm-look-q]").textContent = q;
    lookEl("[data-tm-look-ai]").hidden = true;
    lookEl("[data-tm-look-text]").textContent = "";
    lookEl("[data-tm-look-ok-t]").textContent = rmT("tmLookOk");
    lookEl("[data-tm-look-no-t]").textContent = rmT("tmLookNo");
    lookEl("[data-tm-look-no]").hidden = false;
    lookEl("[data-tm-look-no]").disabled = false;
    lookEl("[data-tm-look-tutor]").hidden = true;
    lookCard.classList.remove("tm-ask-out");
    lookCard.hidden = false;
    keepAbove(step.look.el);
    if (engine().voice) looking.voice = speak(engine(), q, state.rate, 0, function () {}, function () {});
    lookEl("[data-tm-look-ok]").focus({ preventScroll: true });
  }

  function lookOk() {
    if (!looking) return;
    closeLook();
    state.playing = true;
    setPlayIcon();
    play(state.i + 1);
  }

  function paragraphsInto(box, text) {
    box.textContent = "";
    text.replace(/\*\*|__|`|^#+\s*/gm, "").split(/\n\s*\n|\n(?=[-•*]\s)/).forEach(function (p) {
      p = p.trim();
      if (!p) return;
      var el = document.createElement("p");
      el.textContent = p;
      box.appendChild(el);
    });
  }

  function lookNo() {
    var cur = looking;
    if (!cur || cur.ctl) return;
    if (cur.voice) cur.voice.stop();
    var n = cur.n + 1, ai = lookEl("[data-tm-look-ai]"), box = lookEl("[data-tm-look-text]"), no = lookEl("[data-tm-look-no]");
    var tutor = lookEl("[data-tm-look-tutor]");
    ai.hidden = false;
    box.textContent = rmT("tmLookWait");
    no.disabled = true;
    cur.ctl = window.AbortController ? new AbortController() : null;
    fetch(root.dataset.explainUrl, {
      method: "POST", signal: cur.ctl ? cur.ctl.signal : undefined,
      headers: { "Content-Type": "application/json", Accept: "application/json",
                 "X-CSRFToken": (document.querySelector('meta[name="csrf-token"]') || {}).content || "" },
      // Dars bloki — son (content_blocks.id); dars oqimi nazariyasi bloki — «t<tur>-<n>» (lesson_flow.html)
      body: JSON.stringify({ block: /^\d+$/.test(cur.step.look.id || "") ? Number(cur.step.look.id) : cur.step.look.id, n: n })
    }).then(function (r) { return r.json().catch(function () { return { ok: false, error: rmT("badServer") }; }); })
      .then(function (j) {
        if (looking !== cur) return;
        cur.ctl = null;
        if (j.tutor) tutor.href = j.tutor;
        if (!j.ok) {                                   // AI ishlamayapti: suhbat sahifasini taklif qilamiz
          box.textContent = j.error || rmT("badServer");
          tutor.hidden = false;
          no.disabled = false;
          return;
        }
        cur.n = n;
        paragraphsInto(box, j.text);
        lookEl("[data-tm-look-q]").textContent = rmT("tmLookAgain");
        lookEl("[data-tm-look-ok-t]").textContent = rmT("tmLookOk2");
        lookEl("[data-tm-look-no-t]").textContent = rmT("tmLookNo2");
        no.disabled = false;
        no.hidden = !!j.last;
        tutor.hidden = !j.last;
        ai.scrollTop = 0;
        keepAbove(cur.step.look.el);
        if (engine().voice) cur.voice = speak(engine(), j.text.replace(/[*#_`]/g, ""), state.rate, 0, function () {}, function () {});
        lookEl("[data-tm-look-ok]").focus({ preventScroll: true });
      })
      .catch(function (e) {
        if (looking !== cur || (e && e.name === "AbortError")) return;
        cur.ctl = null;
        box.textContent = rmT("offlineShort");
        tutor.hidden = false;
        no.disabled = false;
      });
  }

  if (lookCard) {
    lookEl("[data-tm-look-ok]").addEventListener("click", lookOk);
    lookEl("[data-tm-look-no]").addEventListener("click", lookNo);
  }

  function checkpoint(step) {
    state.playing = false;
    setPlayIcon();
    if (engine().voice && step.say) speak(engine(), step.say, state.rate, 0, function () {}, function () {});
    var test = step.section && step.section.querySelector(".lesson-test, [data-tm-end]");
    if (test) test.before(checkCard);                   // kichik mavzu oxirida, dars testi oldida
    checkCard.hidden = false;
    if (!inView(checkCard)) checkCard.scrollIntoView({ behavior: REDUCED ? "auto" : "smooth", block: "center" });
    var tutor = checkCard.querySelector("[data-tm-tutor]");
    var name = step.section && step.section.querySelector(".prose h1, .prose h2");
    tutor.href = root.dataset.tutorUrl + (name ? "&q=" + encodeURIComponent(rmT("explain", { t: name.textContent.trim() })) : "");
    checkCard.querySelector("[data-tm-continue]").focus({ preventScroll: true });
  }

  function cont() {
    checkCard.hidden = true;
    // Dars oqimi: nazariya tugadi — «Davom etish» keyingi bosqichga o'tkazadi (forma serverga yuboriladi)
    var nextForm = root.dataset.tmNext && document.querySelector(root.dataset.tmNext);
    if (nextForm && state.i + 1 >= state.steps.length) { finish(); nextForm.requestSubmit ? nextForm.requestSubmit() : nextForm.submit(); return; }
    state.playing = true;
    setPlayIcon();
    play(state.i + 1);
  }

  function pause() {
    state.playing = false;
    hold();
    if ("speechSynthesis" in window) window.speechSynthesis.cancel();
    setPlayIcon();
  }

  function resume() {
    if (asking) { var f = askCard.querySelector(".tm-opt:not(:disabled)"); if (f) f.focus(); return; }   // avval javob
    if (looking) { lookOk(); return; }                   // «davom et» bilan bir xil
    if (!checkCard.hidden) { cont(); return; }
    state.playing = true;
    setPlayIcon();
    // To'xtagan joydan: yozuv o'sha harfdan, ovoz o'sha so'zdan (brauzerning pause()/resume() ishonchsiz — qayta aytiladi)
    play(state.i, true);
  }

  function jump(d) {                   // o'tkazish ijroni ham boshlaydi (savolni o'tkazib yuborish ham)
    closeAsk(true);
    closeLook(true);
    checkCard.hidden = true;
    stopRun();
    var next = Math.max(0, Math.min(state.steps.length - 1, state.i + d));
    if (d > 0) showStepAt(state.steps[state.i], 1);
    else for (var k = state.i; k >= next; k--) rehide(state.steps[k]);
    state.playing = true;
    setPlayIcon();
    play(next);
  }

  // Ovozni o'chirish/yoqish: faqat ovoz; ijro o'sha joydan davom etadi (ovozsiz — vaqt bo'yicha)
  var btnMute = document.querySelector("[data-tm-mute]");
  state.muted = store.get("muted") === "1";
  function setMuteIcon() {
    if (!btnMute) return;
    var label = rmT(state.muted ? "tmUnmute" : "tmMute");
    btnMute.setAttribute("aria-pressed", state.muted ? "true" : "false");
    btnMute.setAttribute("aria-label", label);
    btnMute.title = label;
    var use = btnMute.querySelector("use");
    if (use) use.setAttribute("href", state.muted ? "#i-volume-off" : "#i-volume");
  }
  function toggleMute() {
    state.muted = !state.muted;
    store.set("muted", state.muted ? "1" : "0");
    setMuteIcon();
    if (state.active && state.playing) { hold(); play(state.i, true); }
    else if (state.muted && "speechSynthesis" in window) window.speechSynthesis.cancel();
  }
  setMuteIcon();
  if (btnMute) btnMute.addEventListener("click", toggleMute);

  function revealAll() {
    document.querySelectorAll(".tm-pending, .tm-pending-block, .tm-now, .tm-caret").forEach(function (el) {
      el.classList.remove("tm-pending", "tm-pending-block", "tm-now", "tm-caret");
    });
    state.steps.forEach(function (st) { st.shown = 0; st.now = st.caret = null; });
  }

  function finish() {
    closeAsk(true);
    closeLook(true);
    pause();
    revealAll();
    prog.style.width = "100%";
    if (window.rmToast) window.rmToast(rmT("tmDone"));
  }

  function exit() {
    closeAsk(true);
    closeLook(true);
    pause();
    revealAll();
    checkCard.hidden = true;
    bar.hidden = true;
    state.active = false;
    document.body.classList.remove("tm-on");
    // Inline SVG joyida qoladi (tozalangan, to'liq ko'rinadi): qayta yoqilganda qadamlar o'sha elementlarga tayanadi
    store.set("mode", "read");
  }

  var prepared = false;
  function start() {
    var sections = Array.prototype.slice.call(root.querySelectorAll("[data-toc-section]"));
    if (!sections.length) return;
    // Joriy bo'limdan (ekranda turganidan) boshlanadi; oldingilari ochiq qoladi
    var from = 0;
    sections.forEach(function (s, k) { if (s.getBoundingClientRect().top < window.innerHeight * 0.4) from = k; });
    if (!prepared) {
      state.all = sections.map(sectionSteps);
      prepared = true;
    }
    state.steps = [].concat.apply([], state.all.slice(from));
    revealAll();
    hideAll(state.steps);
    state.steps.forEach(function (st) { st.done = false; });
    state.active = true;
    document.body.classList.add("tm-on");
    bar.hidden = false;
    btnSpeed.textContent = state.rate + "×";
    store.set("mode", "teacher");
    pickVoice().then(function (v) {
      // Qurilma ovozi (bepul) → server ovozi (ulangan bo'lsa) → ovozsiz
      state.engine = v ? { voice: v } : (root.dataset.ttsUrl && FMT && !serverDown ? { server: true } : { voice: null });
      if (!v && !state.engine.server && !state.muted && window.rmToast) window.rmToast(rmT("tmNoVoice"));
      state.playing = true;
      setPlayIcon();
      play(0);
    });
  }

  document.querySelectorAll("[data-tm-start]").forEach(function (b) { b.addEventListener("click", function () { if (!state.active) start(); }); });

  // Yangi dars (birorta dars testi topshirilmagan) birinchi ochilganda — rejimni so'raydi; javob shu qurilmada eslab qolinadi
  var chooser = document.querySelector("[data-tm-choose]");
  // Qayta o'zlashtirishda kalitga sabab bo'lgan test belgisi qo'shiladi: har yangi qaytishda yana so'raladi
  var askKey = "asked:" + (root.dataset.resume || "") + (root.dataset.tmRound ? ":" + root.dataset.tmRound : "");
  var layout = document.querySelector("[data-tm-layout]");
  function unveil() { if (layout) layout.classList.remove("tm-veil", "tm-hold"); }
  // Dars oqimi (data-tm-again): o'qituvchi rejimidagi o'quvchidan har nazariyada yana so'raladi — tanlov bosilishi ovozga
  // ruxsat beradi (brauzer sahifa ochilishi bilan ovoz chiqarishga yo'l qo'ymaydi); o'quvchi rejimidagini qayta bezovta qilmaydi
  var asked = store.get(askKey);
  if (asked && root.hasAttribute("data-tm-again") && store.get("mode") === "teacher") asked = null;
  if (!(chooser && root.hasAttribute("data-tm-new") && !asked)) unveil();
  else {
    var pick = function (mode) {
      store.set(askKey, mode);
      chooser.hidden = true;
      unveil();                                         // mazmun rejim tanlangach paydo bo'ladi
      document.removeEventListener("keydown", onKey, true);
      if (mode === "teacher") start();
    };
    var onKey = function (e) { if (e.key === "Escape") { e.stopPropagation(); pick("student"); } };
    chooser.querySelectorAll("[data-tm-pick]").forEach(function (b) { b.addEventListener("click", function () { pick(b.dataset.tmPick); }); });
    chooser.addEventListener("click", function (e) { if (e.target === chooser) pick("student"); });
    document.addEventListener("keydown", onKey, true);
    if (layout) layout.classList.add("tm-hold");       // oyna ochiq ekan — zaxira (4 s) ochilish o'chiq
    chooser.hidden = false;
    chooser.querySelector("[data-tm-pick]").focus({ preventScroll: true });
  }
  btnPlay.addEventListener("click", function () { if (state.playing) pause(); else resume(); });
  bar.querySelector("[data-tm-prev]").addEventListener("click", function () { jump(-1); });
  bar.querySelector("[data-tm-next]").addEventListener("click", function () { jump(1); });
  document.querySelectorAll("[data-tm-exit]").forEach(function (b) { b.addEventListener("click", exit); });
  btnSpeed.addEventListener("click", function () {
    state.rate = SPEEDS[(SPEEDS.indexOf(state.rate) + 1) % SPEEDS.length] || 1;
    btnSpeed.textContent = state.rate + "×";
    store.set("rate", state.rate);
    if (state.playing) { var old = state.run && state.run.snap ? state.run.snap() : null; stopRun(); state.steps[state.i].at = old; play(state.i, true); }
  });
  checkCard.querySelector("[data-tm-continue]").addEventListener("click", cont);
  document.addEventListener("keydown", function (e) {
    if (!state.active || e.target.closest("input, textarea, select, [contenteditable]") || e.ctrlKey || e.metaKey || e.altKey) return;
    if (asking && /^[1-4]$/.test(e.key)) {                     // savolga raqam bilan javob
      var opt = askCard.querySelectorAll(".tm-opt")[Number(e.key) - 1];
      if (opt && !opt.disabled) { e.preventDefault(); opt.click(); }
      return;
    }
    if (e.key === " " && !e.target.closest("button, a")) { e.preventDefault(); if (asking || !state.playing) resume(); else pause(); }
    else if (e.key === "ArrowRight") jump(1);
    else if (e.key === "ArrowLeft") jump(-1);
    else if (e.key === "Escape") exit();
  });
  window.addEventListener("pagehide", function () { if ("speechSynthesis" in window) window.speechSynthesis.cancel(); });
})();
