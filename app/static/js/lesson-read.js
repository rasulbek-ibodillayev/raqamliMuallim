/* Dars materiallari (22.12, user/lesson_flow.html): «O'qib chiqdim» sahifani yangilamasdan belgilanadi — yon paneldagi hisob
   o'sadi, hammasi o'qilgach «Testni boshlash» ochiladi. Hisobni server yuritadi; JS bo'lmasa forma oddiy yuboriladi. */
(function () {
  "use strict";
  var root = document.querySelector("[data-lesson-read]");
  if (!root) return;

  function show(res) {
    var count = root.querySelector("[data-read-count]"), bar = root.querySelector("[data-read-bar]");
    // Tez bosilganda javoblar tartibsiz kelishi mumkin — hisob orqaga qaytmasin
    if (!bar || res.read < bar.value) return;
    bar.value = res.read;
    if (count) count.textContent = res.read + "/" + res.total;
    if (res.read < res.total) return;
    var lock = root.querySelector("[data-read-lock]"), test = root.querySelector("[data-read-test]");
    if (lock) lock.hidden = true;
    if (test) test.disabled = false;
  }

  root.addEventListener("submit", function (e) {
    var form = e.target.closest("[data-read-form]");
    if (!form) return;
    e.preventDefault();
    var btn = form.querySelector("button"), done = form.parentNode.querySelector("[data-read-done]");
    if (btn.disabled) return;
    btn.disabled = true;
    fetch(form.getAttribute("action"), { method: "POST", body: new FormData(form), credentials: "same-origin", headers: { Accept: "application/json" } })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (res) {
        form.hidden = true;
        done.hidden = false;
        done.focus({ preventScroll: true });
        show(res);
      })
      .catch(function () {
        btn.disabled = false;
        if (window.rmToast) window.rmToast(window.rmT("offline"));
      });
  });
})();
