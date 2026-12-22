/* Dars videosi (20.12): YouTube pleyeri tugaganini bilib, «Testni boshlash» tugmasini ochadi.
   Tashqi skript (iframe_api) yuklanmaydi: iframe enablejsapi=1 bilan, pleyerga «listening» yuboriladi, u postMessage bilan
   holatini qaytaradi (playerState 0 — tugadi) — «Testni boshlash» ochiladi. Pleyer xabar bermasa (blok, eski brauzer) — 20 soniyadan keyin tugma ochiladi,
   o'quvchi to'xtab qolmasin. */
(function () {
  "use strict";
  var frame = document.getElementById("fl-video");
  var btn = document.querySelector("[data-video-done]");
  if (!frame || !btn) return;
  var wait = document.querySelector("[data-video-wait]");
  var origin = "https://www.youtube-nocookie.com";
  var heard = false;

  function open() {
    btn.disabled = false;
    if (wait) wait.hidden = true;
  }

  function hello() {
    try { frame.contentWindow.postMessage(JSON.stringify({ event: "listening", id: "fl-video", channel: "widget" }), origin); } catch (e) { /* pleyer hali yuklanmagan */ }
  }

  window.addEventListener("message", function (e) {
    if (e.origin !== origin || e.source !== frame.contentWindow) return;
    var d;
    try { d = typeof e.data === "string" ? JSON.parse(e.data) : e.data; } catch (err) { return; }
    if (!d) return;
    heard = true;
    var info = d.info || {};
    if ((d.event === "onStateChange" && d.info === 0) || (d.event === "infoDelivery" && info.playerState === 0)) open();
  });

  frame.addEventListener("load", function () {
    hello();
    var n = 0;
    var t = setInterval(function () { if (heard || ++n > 10) clearInterval(t); else hello(); }, 500);
  });
  setTimeout(function () { if (!heard) open(); }, 20000);
})();
