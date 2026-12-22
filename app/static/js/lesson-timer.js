/* Dars testi vaqti (20.12, user/lesson_flow.html): qolgan vaqtni soniyama-soniya ko'rsatadi. Vaqtni server yuritadi —
   bu faqat ko'rinish: 0 ga yetganda sahifa yangilanadi va server testni yakunlaydi (javobsiz savollar xato). Oxirgi
   daqiqada belgi qizil. Brauzer yorlig'i yashirin turganda ham to'g'ri: qolgan vaqt boshlang'ich nuqtadan hisoblanadi. */
(function () {
  "use strict";
  var box = document.querySelector("[data-timer]");
  if (!box) return;
  var text = box.querySelector("[data-timer-text]");
  var end = Date.now() + (parseInt(box.dataset.left, 10) || 0) * 1000;
  var done = false;

  function tick() {
    var left = Math.max(0, Math.round((end - Date.now()) / 1000));
    text.textContent = Math.floor(left / 60) + ":" + ("0" + (left % 60)).slice(-2);
    box.classList.toggle("is-low", left <= 60);
    if (left === 0 && !done) {
      done = true;
      setTimeout(function () { location.reload(); }, 1000);
    }
  }
  tick();
  setInterval(tick, 1000);
})();
