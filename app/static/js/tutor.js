/* raqamliMuallim — AI tutor sahifasi */

/* AI tutor sahifasi: suhbatni tiklash, savol yuborish, javobni oqim bilan ko'rsatish va saqlash.
   msgs — [{ role: "user" | "ai", html, text }] (namunadagi boshlang'ich suhbat serverdan keladi).
   Javob: POST /app/tutor/savol → {answer} (savollar bankidan, modelsiz) yoki {stream} → EventSource: delta (matn bo'lagi), reset (boshidan), bloklar (yakuniy
   ko'rinish: AI xizmati Markdown'ni bloklarga aylantirgan), xato (AI ishlamasa — darslik parchalari). */
window.rmTutor = function () {
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  // **qalin** va `kod` — matn avval tozalanadi, keyin faqat shu ikki belgi tegga aylanadi
  function inline(s) {
    return esc(s).replace(/`([^`]+)`/g, "<code>$1</code>").replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>");
  }
  function plain(s) { return "<p>" + esc(s).replace(/\n{2,}/g, "</p><p>").replace(/\n/g, "<br>") + "</p>"; }
  function icon(name) { return '<svg class="ico ico-sm" aria-hidden="true"><use href="#i-' + name + '"/></svg>'; }
  function block(b) {
    if (b.t === "p") return "<p>" + inline(b.text) + "</p>";
    if (b.t === "h") return "<h3>" + inline(b.text) + "</h3>";
    if (b.t === "list") {
      var tag = b.ordered ? "ol" : "ul";
      // start — kod bloki bilan bo'lingan raqamli ro'yxat davomi (3., 4., …)
      return "<" + tag + (b.start ? ' start="' + (b.start | 0) + '"' : "") + ">" + b.items.map(function (i) { return "<li>" + inline(i) + "</li>"; }).join("") + "</" + tag + ">";
    }
    // Sayt kod bloki ko'rinishida (_ui.html code makrosi; ranglash — serverdagi bloklarda, bu yerda oddiy matn)
    if (b.t === "code") return '<div class="code"><div class="code-head"><span>' + esc(b.lang || "Kod") + "</span></div><pre><code>" + esc(b.code) + "</code></pre></div>";
    if (b.t === "table") {
      return '<div class="table-wrap"><table class="table"><thead><tr>' +
        b.head.map(function (c) { return "<th>" + inline(c) + "</th>"; }).join("") + "</tr></thead><tbody>" +
        b.rows.map(function (r) { return "<tr>" + r.map(function (c) { return "<td>" + inline(c) + "</td>"; }).join("") + "</tr>"; }).join("") +
        "</tbody></table></div>";
    }
    return "";
  }
  function sources(list) {
    return (list || []).map(function (s) {
      var pages = s.betlar && s.betlar.length ? ", " + s.betlar.join(", ") + "-bet" : "";
      return '<span class="source">' + icon("book") + esc(rmT("tutorSource") + " " + s.nom + pages) + "</span>";
    }).join(" ");
  }
  function excerpts(list) {
    return (list || []).map(function (p) {
      return '<blockquote class="muted">' + esc(p.text) + "</blockquote>" +
        '<span class="source">' + icon("book") + esc(rmT("tutorSource") + " " + p.nom + (p.bet ? ", " + p.bet + "-bet" : "")) + "</span>";
    }).join("");
  }
  // Yakuniy javob: bloklar va manbalar. tayyor — RAG-first (20.12): "bank" | "darslik", model chaqirilmagan
  function answerHtml(d) {
    var note = d.tayyor ? '<p class="xs muted">' + icon("check") + esc(rmT(d.tayyor === "bank" ? "tutorBank" : "tutorBook")) + "</p>" : "";
    return d.bloklar.map(block).join("") + (d.manbalar && d.manbalar.length ? '<div class="row wrap row-sm u-mt-8">' + sources(d.manbalar) + "</div>" : "") + note;
  }
  // Bloklardan oddiy matn (suhbat tarixi uchun — AI xizmatiga keyingi savolda ketadi)
  function answerText(d) {
    return d.bloklar.map(function (b) { return b.text || (b.items || []).join("\n") || b.code || ""; }).join("\n").replace(/\*\*/g, "");
  }
  // Brauzerdan ketadigan suhbat: faqat matn, oxirgi xabarlar (server ham qisqartiradi)
  function pastMsgs(msgs) {
    return msgs.filter(function (m) { return !m.seed && m.text; }).slice(-6)
      .map(function (m) { return { role: m.role, text: m.text.slice(0, 1500) }; });
  }
  return {
    msgs: [], restored: false, typing: false, startedAt: null, busy: false,
    init: function () {
      var self = this, saved = rmTutorStore.load();
      if (saved && saved.msgs.length) { this.msgs = saved.msgs; this.startedAt = saved.savedAt; this.restored = true; }
      else {
        // Namunaviy suhbat (faqat ishlab chiqishda, saqlanmaydi) — shablondagi elementlardan
        this.msgs = Array.prototype.map.call(this.$refs.seed.children, function (el) {
          return { role: el.dataset.role, html: el.innerHTML, seed: true };
        });
      }
      // 24 soat o'tdi yoki keyingi mavzuga o'tildi: ochiq turgan sahifadagi suhbat ham tozalanadi
      document.addEventListener("rm-tutor-cleared", function () { self.msgs = []; self.startedAt = null; self.restored = false; });
      var params = new URLSearchParams(location.search), q = params.get("q"), ref = params.get("savol");
      if (q || ref) {
        if (ref) this.solve(ref); else this.ask(q);
        // URL'dan savolni olib tashlaymiz: sahifa yangilansa savol qayta qo'shilmasin
        params.delete("q"); params.delete("savol");
        history.replaceState(null, "", location.pathname + (params.toString() ? "?" + params : ""));
      }
      this.$nextTick(function () { self.scroll(); });
    },
    /* llm — «AI bilan batafsil»: bazadan qidirilmaydi, savol oldingi suhbatsiz to'g'ridan-to'g'ri modelga */
    ask: function (text, llm, short) {
      var self = this;
      text = (text || "").trim();
      if (!text || this.busy) return;
      var past = llm ? [] : pastMsgs(this.msgs);
      var shown = llm ? rmT("tutorDeep", { q: short || text }) : text;
      this.msgs.push({ role: "user", html: esc(shown), text: shown });
      this.persist(); this.typing = true; this.busy = true; this.scroll();
      fetch("/app/tutor/savol", {
        method: "POST",
        headers: { "Content-Type": "application/json", "Accept": "application/json",
                   "X-CSRFToken": (document.querySelector('meta[name="csrf-token"]') || {}).content || "" },
        body: JSON.stringify(llm ? { q: text, tarix: past, llm: true } : { q: text, tarix: past })
      })
        .then(function (r) { return r.json().catch(function () { return { ok: false }; }); })
        .then(function (d) {
          if (d.ok && d.answer) return self.ready(d.answer, text);
          if (d.ok && d.stream) return self.listen(d.stream, text);
          self.fail(d.error || rmT("tutorOff"));
        })
        .catch(function () { self.fail(rmT("offlineShort")); });
    },
    /* Savollar bankidan tayyor javob (sayt o'zi topdi, oqimsiz) */
    ready: function (d, q) {
      this.typing = false; this.busy = false;
      this.msgs.push({ role: "ai", html: answerHtml(d), text: answerText(d), deep: q });
      this.persist(); this.scroll();
    },
    deeper: function (m) {
      var q = m.deep;
      m.deep = null;                       // tugma bir marta
      this.ask(q, true, m.short);
    },
    /* Oqim: javob kelishi bilan yoziladi, oxirida bloklar bilan almashtiriladi */
    listen: function (url, q) {
      var self = this, raw = "", msg = null, done = false;
      var es = new EventSource(url);
      function current() {
        if (!msg) {
          self.typing = false;
          self.msgs.push({ role: "ai", html: "", text: "" });
          msg = self.msgs[self.msgs.length - 1];
        }
        return msg;
      }
      function finish() { done = true; es.close(); self.busy = false; self.typing = false; self.persist(); self.scroll(); }
      es.addEventListener("delta", function (e) {
        raw += JSON.parse(e.data).t;
        current().html = plain(raw);
        self.scroll();
      });
      es.addEventListener("reset", function () { raw = ""; if (msg) msg.html = ""; });
      es.addEventListener("bloklar", function (e) {
        var d = JSON.parse(e.data), m = current();
        m.html = answerHtml(d);
        m.text = raw || answerText(d);
        if (d.tayyor) m.deep = q;            // darslikdan (modelsiz) — «AI bilan batafsil» tugmasi
        finish();
      });
      es.addEventListener("xato", function (e) {
        var d = JSON.parse(e.data), m = current();
        var text = d.kod === "user_limit" ? rmT("tutorLimit", { n: d.limit }) : d.kod === "busy" ? rmT("tutorBusy") : rmT("tutorOff");
        m.html = "<p>" + esc(text) + "</p>" + (d.parchalar && d.parchalar.length ? "<p>" + esc(rmT("tutorExcerpts")) + "</p>" + excerpts(d.parchalar) : "");
        m.text = "";
        finish();
      });
      // Ulanish uzildi (tarmoq, token eskirgan): EventSource o'zi qayta ulanmasin
      es.onerror = function () {
        if (done) return;
        var m = current();
        m.html = (raw ? plain(raw) : "") + "<p class=\"muted\">" + esc(rmT("tutorCut")) + "</p>";
        m.text = raw;
        finish();
      };
    },
    fail: function (text) {
      this.typing = false; this.busy = false;
      this.msgs.push({ role: "ai", html: "<p>" + esc(text) + "</p>", text: "" });
      this.persist(); this.scroll();
    },
    /* Test natijasidagi «Yechimini ko'rish»: savol va yechimi serverdan (shablonda tozalangan HTML) */
    solve: function (ref) {
      var self = this;
      this.typing = true;
      fetch("/app/tutor/yechim/" + encodeURIComponent(ref), { headers: { Accept: "application/json" } })
        .then(function (r) { return r.ok ? r.json() : Promise.reject(r.status); })
        .then(function (d) {
          self.typing = false;
          ref = d.key || ref;
          // Shu savol yechimi suhbatda bo'lsa, takrorlanmaydi (oxiriga ko'chadi)
          self.msgs = self.msgs.filter(function (m) { return m.ref !== ref; });
          self.msgs.push({ role: "user", html: d.ask, ref: ref }, { role: "ai", html: d.html, ref: ref, deep: d.deep, short: d.short });
          self.persist(); self.scroll();
          // Bazada yechish qadamlari yo'q — AI darhol tushuntiradi (tugma qoladi: xizmat band bo'lsa qayta so'rash uchun)
          if (d.auto && d.deep) self.ask(d.deep, true, d.short);
        })
        .catch(function (e) {
          self.typing = false;
          rmToast(rmT(e === 404 ? "solveMissing" : "solveFailed"));
        });
    },
    send: function (ev) {
      var ta = ev.target.querySelector("textarea");
      if (this.busy) return;
      this.ask(ta.value); ta.value = ""; ta.style.height = "auto";
    },
    reset: function () {
      rmTutorStore.clear();     // msgs "rm-tutor-cleared" hodisasida bo'shatiladi
    },
    persist: function () {
      var own = this.msgs.filter(function (m) { return !m.seed; });
      if (!own.length) return;
      if (this.startedAt === null) this.startedAt = Date.now();
      rmTutorStore.save(own, this.startedAt);
    },
    scroll: function () {
      this.$nextTick(function () { window.scrollTo({ top: document.body.scrollHeight, behavior: "smooth" }); });
    }
  };
};
