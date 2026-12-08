/* raqamliMuallim — darsdagi interaktiv mashqlar (quiz bloki, «dars reja.docx» 2026-12-05).
   Turlari (data.type): choice — variantli savol (izohlar, «Bilmayman», javobi keyin ochiladigan bashorat);
   fill — bo'sh joy [[javob|muqobil]] (variantdan tanlash yoki yozish); order — qatorlarni tartiblash (Parsons);
   self — o'z javobini namunaviy javob bilan solishtirish; task — mustaqil masala (maslahatlar, xato sababi, yechim).
   Javob faqat qurilmada tekshiriladi, serverga yuborilmaydi va saqlanmaydi. Mashq bajarilgach blokda «rm-practice»
   hodisasi chiqadi — o'qituvchi rejimi (teacher.js) shundan keyin davom etadi.
   Oyna (08.12, foydalanuvchi so'rovi): data-practice-gate bor sahifada (dars oqimi nazariyasi) mashq faqat oynada chiqadi —
   mashq va undan keyingi qism yashirin, o'quvchi rejimida matn oxiridagi «Davom etish» bilan, o'qituvchi rejimida mashq
   qadami boshlanishi bilan oyna ochiladi; javobdan keyin
   natija oynada ko'rinadi, «Davom etish» bilan oyna yopiladi, mashq o'z joyiga qaytadi va dars keyingi qismdan davom etadi. */
(function () {
  "use strict";
  var BLANK = /\[\[([^\[\]\n]{1,200})\]\]/g;

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function btn(text, cls) { var b = el("button", "btn btn-sm " + (cls || "btn-outline"), text); b.type = "button"; return b; }
  function shuffle(a) {
    a = a.slice();
    for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; }
    return a;
  }
  // Javoblarni solishtirish: katta-kichik harf, bo'shliqlar, tutuq belgisi yozilishi, oxirgi nuqta, sanoq asosi farqlanmaydi;
  // sonlar qiymati bo'yicha (0,5 = 0.5); kodda bo'shliqlar umuman e'tiborsiz.
  function norm(s, code) {
    s = String(s == null ? "" : s).toLowerCase().replace(/[‘’ʻʼ`´]/g, "'").replace(/\s+/g, " ").trim().replace(/\.$/, "")
      .replace(/([0-9a-f])[₀-₉]+$/, "$1");               // sanoq asosi: 1010₂ = 1010 (services/typed_answer.py kabi)
    if (code) s = s.replace(/\s+/g, "");
    var n = s.replace(",", ".");
    return /^-?\d+(\.\d+)?$/.test(n) ? String(parseFloat(n)) : s;
  }
  function same(a, list, code) {
    var x = norm(a, code);
    return list.some(function (y) { return x && norm(y, code) === x; });
  }

  function done(box) {
    box.dataset.solved = "1";
    if (box.dataset.modal === "1") { nextBtn(box); return; }       // oynada: «Davom etish» bosilganda davom etadi
    box.dispatchEvent(new CustomEvent("rm-practice", { bubbles: true }));
  }
  function say(box, text, tone) {
    var m = box.querySelector("[data-practice-msg]");
    m.textContent = text || "";
    m.className = "small practice-msg" + (tone ? " t-" + tone : "");
  }
  function note(parent, text, cls) {
    if (!text) return null;
    var p = el("div", "practice-note " + (cls || ""), text);
    parent.appendChild(p);
    return p;
  }

  // ---------------- choice ----------------
  function choice(box, q, body) {
    var order = shuffle(q.options.map(function (_, i) { return i; })), buttons = [];
    var why = Array.isArray(q.why) ? q.why : [];
    function finish(pick) {
      buttons.forEach(function (b) { b.disabled = true; });
      if (q.later) {
        if (pick >= 0) buttons[order.indexOf(pick)].classList.add("is-picked");
        say(box, rmT("pLater"));
        done(box); return;
      }
      buttons.forEach(function (b, k) {
        var i = order[k];
        if (i === q.answer) b.classList.add("is-right");
        else if (i === pick) b.classList.add("is-wrong");
        var w = why[i];
        if (w && (i === q.answer || i === pick)) note(b.parentNode, w, i === q.answer ? "is-right" : "is-wrong");
      });
      if (pick === q.answer) say(box, rmT("pRight"), "green");
      else say(box, rmT("pAnswerIs", { a: q.options[q.answer] }), pick < 0 ? "" : "red");
      done(box);
    }
    order.forEach(function (i) {
      var wrap = el("div", "stack stack-xs");
      var b = el("button", "practice-opt", q.options[i]);
      b.type = "button";
      b.addEventListener("click", function () { finish(i); });
      wrap.appendChild(b);
      body.appendChild(wrap);
      buttons.push(b);
    });
    if (q.idk) {
      var k = btn(rmT("pIdk"), "btn-ghost self-start");
      k.addEventListener("click", function () { k.disabled = true; finish(-1); });
      body.appendChild(k);
      buttons.push(k);
      order.push(-2);
    }
  }

  // ---------------- fill ----------------
  function fill(box, q, body) {
    var code = !!q.lang, host = el(code ? "pre" : "div", code ? "code practice-code" : "practice-fill"), fields = [];
    var text = String(q.text || ""), last = 0, m, n = 0;
    BLANK.lastIndex = 0;
    while ((m = BLANK.exec(text))) {
      host.appendChild(document.createTextNode(text.slice(last, m.index)));
      var ok = m[1].split("|").map(function (x) { return x.trim(); }).filter(Boolean), f;
      var ch = Array.isArray(q.choices) ? q.choices[n] : null;
      if (ch && ch.length) {
        f = el("select", "practice-blank");
        f.appendChild(el("option", "", rmT("pChoose"))).value = "";
        shuffle(ch).forEach(function (o) { f.appendChild(el("option", "", o)).value = o; });
      } else {
        f = el("input", "practice-blank");
        f.size = Math.max(3, Math.min(30, ok[0].length + 2));
        f.autocomplete = "off"; f.spellcheck = false;
      }
      f.setAttribute("aria-label", rmT("pBlank", { n: n + 1 }));
      f._ok = ok;
      fields.push(f);
      host.appendChild(f);
      last = m.index + m[0].length; n++;
    }
    host.appendChild(document.createTextNode(text.slice(last)));
    body.appendChild(host);
    var row = el("div", "row wrap row-sm"), check = btn(rmT("pCheck"), "btn-primary"), show = btn(rmT("pShowAnswer"), "btn-ghost");
    show.hidden = true;
    row.appendChild(check); row.appendChild(show);
    body.appendChild(row);
    check.addEventListener("click", function () {
      var bad = 0;
      fields.forEach(function (f) {
        var good = same(f.value, f._ok, code);
        f.classList.toggle("is-right", good);
        f.classList.toggle("is-wrong", !good);
        if (!good) bad++;
      });
      if (!bad) { say(box, rmT("pRight"), "green"); check.disabled = true; show.hidden = true; fields.forEach(function (f) { f.disabled = true; }); done(box); }
      else { say(box, rmT("pBlanksBad", { n: bad }), "red"); show.hidden = false; }
    });
    show.addEventListener("click", function () {
      fields.forEach(function (f) {
        if (f.tagName === "SELECT") f.value = f._ok[0]; else f.value = f._ok[0];
        f.classList.remove("is-wrong"); f.classList.add("is-right"); f.disabled = true;
      });
      check.disabled = true; show.hidden = true;
      say(box, rmT("pShown"));
      done(box);
    });
  }

  // ---------------- order (Parsons) ----------------
  function order(box, q, body) {
    var lines = q.lines || [], idx = lines.map(function (_, i) { return i; }), list = el("ol", "list-reset practice-order" + (q.lang ? " is-code" : ""));
    do { idx = shuffle(idx); } while (lines.length > 1 && idx.every(function (v, i) { return v === i; }));
    function draw() {
      list.textContent = "";
      idx.forEach(function (li, k) {
        var row = el("li", "practice-line");
        var up = el("button", "icon-btn", "↑"), dn = el("button", "icon-btn", "↓");
        up.type = dn.type = "button";
        up.setAttribute("aria-label", rmT("pUp")); dn.setAttribute("aria-label", rmT("pDown"));
        up.disabled = k === 0; dn.disabled = k === idx.length - 1;
        up.addEventListener("click", function () { move(k, -1); });
        dn.addEventListener("click", function () { move(k, 1); });
        var t = el(q.lang ? "code" : "span", "grow", lines[li]);
        row.appendChild(t); row.appendChild(up); row.appendChild(dn);
        list.appendChild(row);
      });
    }
    function move(k, d) { var t = idx[k]; idx[k] = idx[k + d]; idx[k + d] = t; draw(); say(box, ""); }
    draw();
    body.appendChild(list);
    var row = el("div", "row wrap row-sm"), check = btn(rmT("pCheck"), "btn-primary"), show = btn(rmT("pShowAnswer"), "btn-ghost");
    show.hidden = true;
    row.appendChild(check); row.appendChild(show);
    body.appendChild(row);
    function lock(text, tone) {
      list.querySelectorAll("button").forEach(function (b) { b.disabled = true; });
      check.disabled = true; show.hidden = true; say(box, text, tone); done(box);
    }
    check.addEventListener("click", function () {
      var bad = 0;
      Array.prototype.forEach.call(list.children, function (r, k) {
        var good = lines[idx[k]] === lines[k];
        r.classList.toggle("is-wrong", !good);
        r.classList.toggle("is-right", good);
        if (!good) bad++;
      });
      if (!bad) lock(rmT("pOrderOk"), "green");
      else { say(box, rmT("pOrderBad", { n: bad }), "red"); show.hidden = false; }
    });
    show.addEventListener("click", function () {
      idx = lines.map(function (_, i) { return i; }); draw();
      Array.prototype.forEach.call(list.children, function (r) { r.classList.add("is-right"); });
      lock(rmT("pShown"));
    });
  }

  // ---------------- self ----------------
  function self(box, q, body) {
    var ta = el("textarea", "textarea");
    ta.rows = 3; ta.placeholder = rmT("pYour");
    ta.setAttribute("aria-label", rmT("pYour"));
    var show = btn(rmT("pShowModel"), "btn-outline self-start");
    body.appendChild(ta); body.appendChild(show);
    show.addEventListener("click", function () {
      show.hidden = true;
      var a = el("div", "practice-model");
      a.appendChild(el("div", "xs strong", rmT("pModel")));
      a.appendChild(el("div", "pre-wrap", q.answer || ""));
      body.appendChild(a);
      say(box, ta.value.trim() ? rmT("pCompare") : "");
      done(box);
    });
  }

  // ---------------- task ----------------
  function task(box, q, body) {
    var row = el("div", "row wrap row-sm"), inp = el("input", "input grow practice-answer");
    inp.placeholder = rmT("pAnswer"); inp.autocomplete = "off";
    inp.setAttribute("aria-label", rmT("pAnswer"));
    var check = btn(rmT("pCheck"), "btn-primary");
    row.appendChild(inp); row.appendChild(check);
    body.appendChild(row);
    var hints = Array.isArray(q.hints) ? q.hints : [], shown = 0, tries = 0;
    var tools = el("div", "row wrap row-sm"), hintBtn = btn(rmT("pHint", { n: 1 }), "btn-ghost"), solBtn = btn(rmT("pSolution"), "btn-ghost");
    hintBtn.hidden = !hints.length; solBtn.hidden = true;
    tools.appendChild(hintBtn); tools.appendChild(solBtn);
    body.appendChild(tools);
    var box2 = el("div", "stack stack-sm");
    body.appendChild(box2);
    var accept = [q.answer].concat(Array.isArray(q.accept) ? q.accept : []), finished = false;
    function finish() { if (!finished) { finished = true; done(box); } }
    hintBtn.addEventListener("click", function () {
      note(box2, rmT("pHint", { n: shown + 1 }) + ": " + hints[shown], "is-hint");
      shown++;
      if (shown >= hints.length) { hintBtn.hidden = true; solBtn.hidden = !q.solution; }
      else hintBtn.textContent = rmT("pHint", { n: shown + 1 });
    });
    solBtn.addEventListener("click", function () {
      solBtn.hidden = true;
      var a = el("div", "practice-model");
      a.appendChild(el("div", "xs strong", rmT("pSolution")));
      a.appendChild(el("div", "pre-wrap", q.solution + "\n" + rmT("pAnswerIs", { a: q.answer })));
      box2.appendChild(a);
      finish();
    });
    function go() {
      var v = inp.value;
      if (!v.trim()) { inp.focus(); return; }
      tries++;
      if (same(v, accept)) {
        inp.classList.add("is-right"); inp.classList.remove("is-wrong");
        inp.disabled = check.disabled = true; hintBtn.hidden = true;
        solBtn.hidden = !q.solution;
        say(box, rmT("pRight"), "green");
        finish(); return;
      }
      inp.classList.add("is-wrong");
      var known = (q.errors || []).filter(function (e) { return same(v, [e.answer]); })[0];
      say(box, known ? "❌ " + known.why : rmT("pTry"), "red");
      if (tries >= 2 && q.solution) solBtn.hidden = false;
    }
    check.addEventListener("click", go);
    inp.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); go(); } });
  }

  var KINDS = { choice: choice, fill: fill, order: order, self: self, task: task };
  function init(box) {
    if (box.dataset.ready) return;
    var q;
    try { q = JSON.parse(box.dataset.practice || "null"); } catch (e) { q = null; }
    var body = box.querySelector("[data-practice-body]"), fn = q && KINDS[box.dataset.type];
    if (!fn || !body) return;
    box.dataset.ready = "1";
    if (fn === choice && (!Array.isArray(q.options) || q.options[q.answer] == null)) return;
    fn(box, q, body);
  }
  // ---------------- Oyna (modal) ----------------
  var sheet = null;
  function nextBtn(box) {
    var b = btn(rmT("pNext"), "btn-primary practice-next");
    b.addEventListener("click", function () { close(box); box.dispatchEvent(new CustomEvent("rm-practice", { bubbles: true })); });
    box.appendChild(b);
    b.focus({ preventScroll: true });
  }
  function open(box) {
    if (sheet || box.dataset.solved || box.dataset.modal === "1") return;
    var home = document.createComment("practice");
    box.parentNode.insertBefore(home, box);
    box.rmHome = home;
    box.dataset.modal = "1";
    sheet = el("div", "sheet-backdrop practice-modal no-print");
    var card = el("div", "sheet stack stack-sm");
    card.setAttribute("role", "dialog");
    card.setAttribute("aria-modal", "true");
    card.appendChild(el("div", "sheet-grip"));
    card.appendChild(box);
    sheet.appendChild(card);
    document.body.appendChild(sheet);
    document.body.classList.add("practice-open");
    var first = box.querySelector("button:not(:disabled), input, textarea");
    if (first) first.focus({ preventScroll: true });
  }
  function close(box) {
    if (box.dataset.modal !== "1") return;
    delete box.dataset.modal;
    var nb = box.querySelector(".practice-next");
    if (nb) nb.remove();
    if (box.rmHome) { box.rmHome.parentNode.insertBefore(box, box.rmHome); box.rmHome.remove(); box.rmHome = null; }
    if (sheet) { sheet.remove(); sheet = null; }
    document.body.classList.remove("practice-open");
  }

  // Mashqdan keyingi qism yashirin (o'quvchi rejimi); o'qituvchi rejimida ko'rinishni teacher.js boshqaradi
  function gate(root) {
    // O'quvchi rejimi: matn tugagan joyda «Davom etish» — bosilganda mashq oynada chiqadi (o'zi ochilmaydi: o'quvchi
    // matnni o'qib ulgursin; sahifada mashq ko'rinib, keyin oynaga «sakramaydi»)
    var wraps = Array.prototype.slice.call(root.querySelectorAll("[data-tm-block='quiz']"));
    function after(w) { var out = [], n = w.nextElementSibling; while (n) { out.push(n); n = n.nextElementSibling; } return out; }
    function apply() {
      if (sheet) return;                       // oyna ochiq — mashq bloki joyida emas, holat o'zgarmaydi
      root.querySelectorAll(".practice-gated, .practice-pending").forEach(function (x) { x.classList.remove("practice-gated", "practice-pending"); });
      if (document.body.classList.contains("tm-on")) return;
      var w = wraps.filter(function (x) { var b = x.querySelector("[data-practice]"); return b && !b.dataset.solved; })[0];
      if (!w) return;
      after(w).forEach(function (x) { x.classList.add("practice-gated"); });
      w.classList.add("practice-pending");          // mashq sahifada ko'rinmaydi — faqat oynada chiqadi
      if (!w.querySelector(".practice-go")) {
        var go = btn(rmT("pNext"), "btn-primary practice-go");
        go.addEventListener("click", function () { open(w.querySelector("[data-practice]")); });
        w.appendChild(go);
      }
    }
    wraps.forEach(function (w) {
      w.addEventListener("rm-practice", function () {
        var go = w.querySelector(".practice-go");
        if (go) go.remove();
        var hidden = after(w).filter(function (x) { return x.classList.contains("practice-gated"); });
        apply();
        // Oyna yopilib, sahifa aylanishi qaytgach — dars keyingi qismidan davom etadi
        if (hidden[0] && !document.body.classList.contains("tm-on")) {
          setTimeout(function () { hidden[0].scrollIntoView({ behavior: "smooth", block: "start" }); }, 60);
        }
      });
    });
    // O'qituvchi rejimi yoqilsa — hammasi ochiq (teacher.js qadamlarni o'zi ko'rsatadi), o'chsa — qayta yashiriladi
    new MutationObserver(apply).observe(document.body, { attributes: true, attributeFilter: ["class"] });
    apply();
  }

  function all() {
    document.querySelectorAll("[data-practice]").forEach(init);
    document.querySelectorAll("[data-practice-gate]").forEach(gate);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", all); else all();
  window.rmPractice = { init: init, open: open };
})();
