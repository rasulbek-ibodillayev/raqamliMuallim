/* raqamliMuallim — kod muhiti ishlovchisi (09.12). Sandbox iframe ichida (opaque origin) ishlaydi:
   - js: Web Worker'da new Function bilan; console.log natijasi qaytariladi;
   - python: Pyodide (WebAssembly) Worker'da, CDN dan birinchi marta yuklanadi;
   - sql: sql.js (SQLite WebAssembly) Worker'da, har ishga tushirishda yangi bo'sh baza;
   - html: natija shu sahifada ichki iframe'da (skriptlarsiz) ko'rsatiladi.
   Cheksiz sikl sahifani qotirmaydi: vaqt tugasa Worker to'xtatiladi va yangisi yaratiladi. */
(function () {
  "use strict";
  var me = document.currentScript || document.querySelector("script[data-cdn]");
  var CDN = (me && me.dataset.cdn) || "https://cdn.jsdelivr.net";
  var PY = CDN + "/pyodide/v0.26.4/full/";
  var SQLJS = CDN + "/npm/sql.js@1.10.3/dist/";
  var LIMIT = 5000, LOAD_LIMIT = 90000;

  var WORKER = [
    "var py = null, SQL = null;",
    "function fmt(x){ if (typeof x === 'string') return x; try { return JSON.stringify(x); } catch (e) { return String(x); } }",
    "self.onmessage = async function (e) {",
    "  var lang = e.data.lang, code = e.data.code, out = [];",
    "  var log = function () { out.push(Array.prototype.map.call(arguments, fmt).join(' ')); };",
    "  try {",
    "    if (lang === 'js') {",
    "      self.postMessage({type: 'ready'});",
    "      var r = new Function('console', 'alert', 'prompt', code)({log: log, info: log, warn: log, error: log}, log, function () { return null; });",
    "      if (r && typeof r.then === 'function') await r;",
    "    } else if (lang === 'python') {",
    "      if (!py) { importScripts(" + JSON.stringify(PY + "pyodide.js") + "); py = await loadPyodide({indexURL: " + JSON.stringify(PY) + "}); }",
    "      self.postMessage({type: 'ready'});",
    "      py.setStdout({batched: function (s) { out.push(s); }}); py.setStderr({batched: function (s) { out.push(s); }});",
    "      py.setStdin({stdin: function () { return null; }});",
    "      await py.runPythonAsync(code);",
    "    } else if (lang === 'sql') {",
    "      if (!SQL) { importScripts(" + JSON.stringify(SQLJS + "sql-wasm.js") + "); SQL = await initSqlJs({locateFile: function (f) { return " + JSON.stringify(SQLJS) + " + f; }}); }",
    "      self.postMessage({type: 'ready'});",
    "      var db = new SQL.Database(), res = db.exec(code);",
    "      res.forEach(function (t, k) { if (k) out.push(''); out.push(t.columns.join(' | ')); t.values.forEach(function (v) { out.push(v.join(' | ')); }); });",
    "      if (!res.length) out.push('(so‘rov bajarildi, chiqariladigan natija yo‘q)');",
    "      db.close();",
    "    }",
    "    self.postMessage({type: 'done', ok: true, out: out.join('\\n')});",
    "  } catch (err) {",
    "    out.push(String(err && err.message || err));",
    "    self.postMessage({type: 'done', ok: false, out: out.join('\\n')});",
    "  }",
    "};"
  ].join("\n");

  var worker = null;
  function fresh() {
    if (worker) worker.terminate();
    worker = new Worker(URL.createObjectURL(new Blob([WORKER], {type: "text/javascript"})));
    return worker;
  }

  function reply(src, id, msg) { src.postMessage(Object.assign({sandbox: id}, msg), "*"); }

  function showHtml(code) {
    document.body.textContent = "";
    var f = document.createElement("iframe");
    f.setAttribute("sandbox", "");                 // HTML/CSS natijasi: skriptlar, formalar, navigatsiya — yo'q
    f.setAttribute("title", "Natija");
    f.srcdoc = code;
    document.body.appendChild(f);
  }

  window.addEventListener("message", function (e) {
    var d = e.data || {};
    if (!d.sandbox || typeof d.code !== "string") return;
    var src = e.source;
    if (d.lang === "html") { showHtml(d.code); reply(src, d.sandbox, {ok: true, html: true}); return; }
    if (["js", "python", "sql"].indexOf(d.lang) < 0) return;
    var w = worker || fresh(), finished = false;
    var stop = function (ms, text) {
      return setTimeout(function () {
        if (finished) return;
        finished = true;
        fresh();                                     // qotib qolgan Worker to'xtatiladi
        reply(src, d.sandbox, {ok: false, out: text});
      }, ms);
    };
    var timer = stop(d.lang === "js" ? LIMIT : LOAD_LIMIT, "Muhit yuklanmadi (internetni tekshiring)");
    w.onmessage = function (m) {
      if (finished) return;
      if (m.data.type === "ready") {               // yuklandi — endi dasturning o'ziga vaqt
        clearTimeout(timer);
        timer = stop(LIMIT, "Vaqt tugadi: dastur 5 soniyadan uzoq ishladi (cheksiz sikl bo‘lishi mumkin)");
        return;
      }
      finished = true;
      clearTimeout(timer);
      reply(src, d.sandbox, {ok: m.data.ok, out: m.data.out});
    };
    w.onerror = function (err) {
      if (finished) return;
      finished = true;
      clearTimeout(timer);
      fresh();
      reply(src, d.sandbox, {ok: false, out: String(err.message || err)});
    };
    w.postMessage({lang: d.lang, code: d.code});
  });
  if (window.parent !== window) window.parent.postMessage({sandboxReady: true}, "*");
})();
