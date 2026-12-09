/* raqamliMuallim — darsdagi «Kod muhiti» bloki (09.12). [data-sandbox] ichida: kod maydoni, «Ishga tushirish», natija.
   Kod sayt sahifasida emas, sandbox iframe (allow-scripts, opaque origin) ichidagi ishlovchida bajariladi
   (meta/sandbox_runner.html, static/js/sandbox-runner.js). Iframe birinchi bosilganda yaratiladi — sahifa yengil qoladi. */
(function () {
  "use strict";
  var seq = 0;

  function setup(box) {
    var area = box.querySelector("[data-sandbox-code]");
    var out = box.querySelector("[data-sandbox-out]");
    var run = box.querySelector("[data-sandbox-run]");
    var reset = box.querySelector("[data-sandbox-reset]");
    var lang = box.dataset.lang, original = area.value, frame = null, ready = null, waiting = null;

    function ensureFrame() {
      if (frame) return ready;
      frame = document.createElement("iframe");
      frame.setAttribute("sandbox", "allow-scripts");
      frame.setAttribute("title", box.dataset.title || "Kod muhiti");
      frame.className = "sandbox-frame";
      frame.hidden = lang !== "html";
      frame.src = box.dataset.runner;
      box.appendChild(frame);
      ready = new Promise(function (resolve) {
        window.addEventListener("message", function onReady(e) {
          if (e.source === frame.contentWindow && e.data && e.data.sandboxReady) {
            window.removeEventListener("message", onReady);
            resolve();
          }
        });
      });
      return ready;
    }

    window.addEventListener("message", function (e) {
      if (!frame || e.source !== frame.contentWindow || !e.data || e.data.sandbox !== waiting) return;
      waiting = null;
      run.disabled = false;
      run.classList.remove("is-busy");
      if (e.data.html) { out.hidden = true; frame.hidden = false; return; }
      out.hidden = false;
      out.classList.toggle("is-error", !e.data.ok);
      out.textContent = e.data.out || (e.data.ok ? "(chiqish bo‘sh — console.log yoki print bilan natija chiqaring)" : "Xato");
    });

    run.addEventListener("click", function () {
      run.disabled = true;
      run.classList.add("is-busy");
      if (lang !== "html") {
        out.hidden = false;
        out.classList.remove("is-error");
        out.textContent = lang === "python" || lang === "sql" ? "Bajarilmoqda… (birinchi marta muhit yuklanadi)" : "Bajarilmoqda…";
      }
      ensureFrame().then(function () {
        waiting = "s" + (++seq);
        frame.contentWindow.postMessage({sandbox: waiting, lang: lang, code: area.value}, "*");
      });
    });
    if (reset) reset.addEventListener("click", function () { area.value = original; area.focus(); });
    // Tab — kod ichida bo'shliq (fokus chiqib ketmasin); Ctrl+Enter — ishga tushirish
    area.addEventListener("keydown", function (e) {
      if (e.key === "Tab" && !e.shiftKey) {
        e.preventDefault();
        var s = area.selectionStart;
        area.setRangeText("    ", s, area.selectionEnd, "end");
      } else if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
        e.preventDefault();
        run.click();
      }
    });
  }

  function init() { document.querySelectorAll("[data-sandbox]").forEach(setup); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
