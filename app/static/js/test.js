/* raqamliMuallim — test va attestatsiya sahifalari: savol, moslashtirish, to'liq ekran, sahifadan chiqish ogohlantirishi */

/* Test pleyeri: hamma savol sahifada ([data-q] bo'limlari), bittadan ko'rsatiladi. Javob avtomatik saqlanadi (RMPlayer),
   taymer tugash vaqtidan hisoblanadi; chiqib ketilsa to'xtaydi, qaytilganda davom etadi, tugasa test o'zi yakunlanadi.
   Savollar paneli: javob berilgan va «Bilmayman» belgilangan savollar boshqa rangda; hamma savol belgilanmaguncha yakunlanmaydi
   (vaqt tugasa — baribir yakunlanadi). «Testni to'xtatish» vaqtni to'xtatadi, savollar yopiladi.
   cfg: { id, uuid, kind, stage, questions: [{ pos, mode }], answers ({pos: {v, at, dk}} — serverdagi), duration, sample, nextUrl, offline } */
window.rmTestPlayer = function (cfg) {
  return {
    cfg: cfg, s: null, cur: 0, st: "idle", pending: 0, online: navigator.onLine, left: null, shownAt: Date.now(), finishing: false,
    marks: {}, paused: false, missing: 0,
    init: function () {
      var self = this;
      if (cfg.offline) RMPlayer.setForceOffline(true);
      RMPlayer.on(function (p) { self.st = p.state; self.pending = p.pending; self.online = p.online && !cfg.offline; });
      RMPlayer.open({ id: cfg.id, uuid: cfg.uuid, stage: cfg.stage, kind: cfg.kind, total: cfg.questions.length, duration: cfg.duration,
                      server: cfg.answers, local: cfg.sample, restart: cfg.sample }).then(function (s) {
        self.s = s;
        cfg.questions.forEach(function (q, i) {
          var a = s.answers[q.pos];
          if (a) RMPlayer.writeForm(self.section(i), q.mode, a.v);
        });
        window.dispatchEvent(new CustomEvent("rm-q-restored"));
        self.mark();
        if (s.finished) { self.finish(); return; }        // avval yakunlangan, lekin hali yuborilmagan
        s.resume();
        self.cur = Math.min(s.pos || 0, cfg.questions.length - 1);
        self.left = s.remaining();
        setInterval(function () {
          self.left = s.remaining();
          if (self.left === 0 && !self.paused && !self.finishing && !s.finished) self.finish();     // vaqt tugadi
        }, 1000);
      });
      document.addEventListener("click", function (e) {
        if (e.target.closest("[data-safe-leave]") && self.s && !self.s.finished) self.s.pause();
      });
      window.addEventListener("rm-q-retry", function () { self.finish(); });
      window.addEventListener("rm-q-pause", function () { self.togglePause(); });
      window.addEventListener("online", function () { if (self.s && self.s.finished) self.finish(); });
    },
    section: function (i) { return this.$root.querySelector('[data-q="' + i + '"]'); },
    /* Savollar paneli holati: {tartib: "ans" | "dk"} */
    mark: function () {
      var m = {}, a = this.s ? this.s.answers : {};
      cfg.questions.forEach(function (q, i) { var x = a[q.pos]; if (x) m[i] = x.dk ? "dk" : "ans"; });
      this.marks = m;
      this.missing = cfg.questions.length - Object.keys(m).length;
    },
    save: function () {
      if (!this.s || this.s.finished || this.paused) return;
      var q = cfg.questions[this.cur], v = RMPlayer.readForm(this.section(this.cur), q.mode), old = this.s.answers[q.pos];
      var empty = v === null || v === "" || (Array.isArray(v) && !v.length);
      if (empty && old && old.dk) return;                    // «Bilmayman» belgilangan, forma bo'sh — o'zgarmaydi
      if (JSON.stringify(old ? old.v : null) === JSON.stringify(empty ? null : v) && !(old && old.dk)) return;
      var self = this;
      return Promise.resolve(this.s.answer(q.pos, v, Date.now() - this.shownAt)).then(function () { self.mark(); });
    },
    /* «Bilmayman»: tanlov tozalanadi, savol belgilanadi (0 ball); keyin javob berilsa — o'sha javob qoladi */
    dontKnow: function () {
      if (!this.s || this.s.finished || this.paused) return;
      var sec = this.section(this.cur), self = this, q = cfg.questions[this.cur];
      sec.querySelectorAll("input[type=radio], input[type=checkbox]").forEach(function (i) { i.checked = false; });
      sec.querySelectorAll("select").forEach(function (x) { x.value = ""; x.dispatchEvent(new Event("change", { bubbles: false })); });
      sec.querySelectorAll("input[data-answer]").forEach(function (x) { x.value = ""; x.dispatchEvent(new Event("input")); });
      Promise.resolve(this.s.answer(q.pos, null, Date.now() - this.shownAt, true)).then(function () {
        self.mark();
        if (self.cur < cfg.questions.length - 1) self.go(self.cur + 1);
      });
    },
    togglePause: function () {
      if (!this.s || this.s.finished || this.finishing) return;
      var self = this;
      if (this.paused) { this.s.resume().then(function () { self.paused = false; self.shownAt = Date.now(); self.left = self.s.remaining(); }); }
      else { this.save(); this.s.pause().then(function () { self.paused = true; }); }
    },
    go: function (i) {
      if (i < 0 || i >= cfg.questions.length || this.paused) return;
      this.save();
      this.cur = i; this.shownAt = Date.now();
      if (this.s) this.s.setPos(i);
      window.scrollTo({ top: 0 });
    },
    next: function () {
      if (this.cur < cfg.questions.length - 1) { this.go(this.cur + 1); return; }
      var saving = this.save(), s = this.s, self = this;
      if (!s || this.finishing || this.paused) return;
      Promise.resolve(saving).then(function () {
        self.mark();
        var first = cfg.questions.findIndex(function (q) { return !s.answers[q.pos]; });
        if (first !== -1) {                                // hamma savol belgilanmaguncha yakunlanmaydi
          rmToast(rmT("markAll", { n: self.missing }));
          self.go(first);
          return;
        }
        self.finish();
      });
    },
    finish: function () {
      var self = this;
      if (!this.s || this.finishing) return;
      this.finishing = true;
      this.s.finish().then(function (r) {
        if (r.synced) {
          var g = document.querySelector("[data-leave-guard]"); if (g) g.removeAttribute("data-leave-guard");
          // result_url yo'q: urinish serverda allaqachon yopilgan — sahifa uni o'zi to'g'ri joyga yo'naltiradi
          if (r.result_url || cfg.nextUrl) location.href = r.result_url || cfg.nextUrl;
          else location.reload();
        } else { self.finishing = false; window.dispatchEvent(new CustomEvent("rm-q-queued", { detail: true })); }
      }).catch(function () { self.finishing = false; window.dispatchEvent(new CustomEvent("rm-q-queued", { detail: true })); });
    },
    fmt: function (x) {
      if (x === null) return "--:--";
      var p = function (n) { return String(n).padStart(2, "0"); };
      return (x >= 3600 ? Math.floor(x / 3600) + ":" : "") + p(Math.floor(x % 3600 / 60)) + ":" + p(x % 60);
    },
    label: function () {
      if (this.st === "saving") return rmT("saving");
      if (this.st === "local" || (this.st !== "idle" && !this.online)) return rmT("savedLocal");
      if (this.st === "synced") return rmT("saved");
      if (this.st === "error") return rmT("notSaved");
      return "";
    }
  };
};

/* Moslashtirish savoli: bitta javob faqat bitta atamaga. Biror atamaga tanlangan ta'rif boshqa atamalarning
   ro'yxatidan olib tashlanadi (yashiriladi va o'chiriladi); tanlov bekor qilinsa yana paydo bo'ladi.
   Javob tanlanganda faqat bitta bo'sh atama va bitta bo'sh javob qolsa — u o'zi qo'yiladi (Tuzatish 02.12).
   Tanlov bekor qilinganda qo'yilmaydi (aks holda javobni almashtirib bo'lmasdi). */
window.rmMatch = function () {
  return {
    init: function () {
      var self = this;
      this.sync();
      window.addEventListener("rm-q-restored", function () { self.sync(); });
    },
    sync: function (ev) {
      var sels = Array.prototype.slice.call(this.$el.querySelectorAll("select"));
      var taken = sels.map(function (s) { return s.value; });
      var empty = sels.filter(function (s) { return !s.value; });
      if (ev && ev.target && ev.target.value && empty.length === 1) {
        var free = Array.prototype.filter.call(empty[0].options, function (o) { return o.value && taken.indexOf(o.value) === -1; });
        if (free.length === 1) {
          empty[0].value = free[0].value;
          empty[0].dispatchEvent(new Event("change", { bubbles: true }));   // javob saqlanadi (player.js), sync qayta ishlaydi
          return;
        }
      }
      sels.forEach(function (s, i) {
        Array.prototype.forEach.call(s.options, function (o) {
          if (!o.value) return;
          var used = taken.some(function (v, j) { return j !== i && v === o.value; });
          o.hidden = used; o.disabled = used;
        });
      });
    }
  };
};

(function () {
  "use strict";

  // Test rejimi: test sahifasida ([data-leave-guard]) ekranda faqat test qolsin — to'liq ekran.
  // Brauzer to'liq ekranni faqat foydalanuvchi harakatidan keyin ruxsat beradi, shuning uchun birinchi
  // bosishda yoqiladi. Test to'xtatilsa yoki yakunlansa (data-safe-leave / sahifadan chiqish) o'chadi.
  // Foydalanuvchi o'zi o'chirsa (Esc yoki tugma), shu test davomida qayta yoqilmaydi.
  (function () {
    if (!document.querySelector("[data-leave-guard]")) return;
    var root = document.documentElement, optedOut = false;
    document.body.classList.add("test-mode");
    function canFs() { return root.requestFullscreen && document.fullscreenEnabled; }
    function enter() {
      if (optedOut || !canFs() || document.fullscreenElement) return;
      root.requestFullscreen({ navigationUI: "hide" }).catch(function () {});
    }
    window.rmToggleFullscreen = function () {
      if (document.fullscreenElement) { optedOut = true; document.exitFullscreen().catch(function () {}); }
      else { optedOut = false; enter(); }
    };
    document.addEventListener("pointerdown", function once(e) {
      if (e.target.closest("[data-safe-leave], [data-fs-toggle]")) return;
      enter(); document.removeEventListener("pointerdown", once, true);
    }, true);
    document.addEventListener("fullscreenchange", function () {
      document.body.classList.toggle("is-fullscreen", !!document.fullscreenElement);
    });
    document.addEventListener("click", function (e) {
      if (e.target.closest("[data-fs-toggle]")) { window.rmToggleFullscreen(); return; }
      if (e.target.closest("[data-safe-leave]") && document.fullscreenElement) document.exitFullscreen().catch(function () {});
    });
    if (!canFs()) document.querySelectorAll("[data-fs-toggle]").forEach(function (b) { b.hidden = true; });
  })();

  // Sahifadan chiqib ketishdan ogohlantirish (test va sinov sahifalari)
  var safeLeave = false;
  document.addEventListener("click", function (e) { if (e.target.closest("[data-safe-leave]")) safeLeave = true; });
  // Faqat haqiqiy (sahifani almashtiradigan) yuborish: fetch orqali yuborilgan formalar (@submit.prevent) himoyani o'chirmasin
  document.addEventListener("submit", function (e) { if (!e.defaultPrevented) safeLeave = true; });
  window.addEventListener("beforeunload", function (e) {
    if (safeLeave || !document.querySelector("[data-leave-guard]")) return;
    e.preventDefault();
    e.returnValue = "";
  });
})();

/* Sodda kalkulyator (test/question.html, savollar paneli ostida). Ifoda eval'siz hisoblanadi: + - * / ^, qavslar, unar minus.
   Natija keyingi ifodaning boshi bo'ladi; «=» dan keyin raqam bosilsa — yangi ifoda. Yopilmagan qavslar avtomatik yopiladi.
   Kasr natija 12 ta muhim raqamgacha yaxlitlanadi (0.1+0.2 = 0.3). Karta ochiq/yopiqligi qurilmada eslab qolinadi. */
window.rmCalcEval = function (src) {
  var s = String(src).replace(/\s+/g, ""), i = 0, depth = 0;
  for (var k = 0; k < s.length; k++) depth += s[k] === "(" ? 1 : s[k] === ")" ? -1 : 0;
  while (depth-- > 0) s += ")";
  function fail() { throw new Error("calc"); }
  function num() {
    var m = /^\d*\.?\d+(?:e[+-]?\d+)?|^\d+\./.exec(s.slice(i));
    if (!m) fail();
    i += m[0].length;
    return parseFloat(m[0]);
  }
  function primary() {
    if (s[i] === "(") { i++; var v = expr(); if (s[i] !== ")") fail(); i++; return v; }
    return num();
  }
  function unary() {
    if (s[i] === "-") { i++; return -unary(); }
    if (s[i] === "+") { i++; return unary(); }
    return power();
  }
  function power() {
    var b = primary();
    if (s[i] === "^") { i++; return Math.pow(b, unary()); }   // o'ngdan: 2^3^2 = 2^9
    return b;
  }
  function term() {
    var v = unary();
    while (s[i] === "*" || s[i] === "/") {
      var op = s[i++], r = unary();
      if (op === "/" && r === 0) fail();
      v = op === "*" ? v * r : v / r;
    }
    return v;
  }
  function expr() {
    var v = term();
    while (s[i] === "+" || s[i] === "-") { var op = s[i++], r = term(); v = op === "+" ? v + r : v - r; }
    return v;
  }
  if (!s) return null;
  var v = expr();
  if (i !== s.length || !isFinite(v)) fail();
  return parseFloat(v.toPrecision(12));
};

window.rmCalc = function () {
  var KEY = "rm-calc-open", OPS = "+-*/^";
  return {
    expr: "", out: "0", err: false, done: false, open: localStorage.getItem(KEY) !== "0",
    toggle: function () { this.open = !this.open; localStorage.setItem(KEY, this.open ? "1" : "0"); },
    put: function (c) {
      var digit = /[\d.(]/.test(c);
      if (this.done) { this.expr = digit ? "" : this.out; this.done = false; }
      this.err = false;
      var last = this.expr.slice(-1);
      if (OPS.indexOf(c) >= 0 && OPS.indexOf(last) >= 0 && !(c === "-" && last !== "-")) this.expr = this.expr.slice(0, -1);
      if (c === "." && /[\d.]*$/.exec(this.expr)[0].indexOf(".") >= 0) return;          // sonda bitta nuqta
      if (!this.expr && "+*/^".indexOf(c) >= 0) this.expr = this.out;                   // amal bilan boshlansa — natijadan
      if (this.expr.length < 80) this.expr += c;
      this.preview();
    },
    preview: function () {
      try { var v = rmCalcEval(this.expr); if (v !== null) this.out = String(v); } catch (e) { /* chala ifoda — oldingi natija qoladi */ }
    },
    back: function () { this.done = false; this.err = false; this.expr = this.expr.slice(0, -1); this.out = "0"; this.preview(); },
    clear: function () { this.expr = ""; this.out = "0"; this.err = false; this.done = false; },
    equals: function () {
      if (!this.expr) return;
      try { var v = rmCalcEval(this.expr); this.out = String(v); this.err = false; this.done = true; }
      catch (e) { this.err = true; }
    },
    key: function (e) {
      if (e.ctrlKey || e.metaKey || e.altKey || !this.open) return;
      var k = e.key, map = { "x": "*", "X": "*", ":": "/", ",": "." };
      if (map[k]) k = map[k];
      if (/^[\d.+\-*/^()]$/.test(k)) this.put(k);
      else if (k === "Enter" || k === "=") this.equals();
      else if (k === "Backspace") this.back();
      else if (k === "Escape" || k === "Delete") this.clear();
      else return;
      e.preventDefault();
      e.stopPropagation();
    }
  };
};
