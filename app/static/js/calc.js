/* Sodda kalkulyator (partials/calculator.html: test va dars oqimidagi hisob savollari). Ifoda eval'siz hisoblanadi: + - * / ^, qavslar, unar minus.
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
