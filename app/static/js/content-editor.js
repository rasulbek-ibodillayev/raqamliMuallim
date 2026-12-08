/* raqamliMuallim — ekspert: «Mavzular va darslar» muharriri (templates/expert/topics.html).
   Daraxt har amaldan keyin serverdan yangilanadi; dars butunlay saqlanadi (rev — bir vaqtda tahrirlashdan himoya). */
window.rmContentEditor = function (cfg) {
  var T = cfg.t;
  /* Blok muharrirga tayyorlanadi: ssenariy ro'yxati; chizma — SVG qaysi matndan chizilgani (matn o'zgarsa ko'rinmaydi) */
  function prep(b) {
    if (rmTm.kinds.indexOf(b.kind) !== -1 && !Array.isArray(b.data.say)) b.data.say = [];
    if (b.kind === "mermaid") b.svgCode = b.data.code;
  }
  function token() { var m = document.querySelector('meta[name="csrf-token"]'); return m ? m.content : ""; }
  function call(url, body, form) {
    var h = { Accept: "application/json", "X-CSRFToken": token() };
    if (body && !form) h["Content-Type"] = "application/json";
    return fetch(url, { method: body ? "POST" : "GET", headers: h, body: body ? (form ? body : JSON.stringify(body)) : undefined })
      .catch(function () { throw new Error(rmT("offlineShort")); })
      .then(function (r) {
        return r.json().catch(function () { throw new Error(rmT("badServer")); }).then(function (j) {
          if (!r.ok || !j.ok) throw new Error(j.error || rmT("notSaved"));
          return j;
        });
      });
  }
  return {
    T: T, queueUrl: cfg.urls.queue, topics: cfg.tree, sel: null, lesson: null, q: "", kinds: cfg.kinds, templates: cfg.templates,
    mode: "", value: "", target: null, err: "", busy: false, clean: "", lessonErr: "", ai: null,
    init: function () {
      var self = this, p = new URLSearchParams(location.search), l = Number(p.get("dars"));
      var hit = this.topics.find(function (t) { return t.lessons.some(function (x) { return x.id === l; }); });
      this.sel = hit ? hit.id : (this.topics[0] && this.topics[0].id);
      if (hit) this.openLesson(l);
      window.addEventListener("beforeunload", function (e) { if (self.dirty()) { e.preventDefault(); e.returnValue = ""; } });
    },
    filtered: function () {
      var q = this.q.toLowerCase();
      return this.topics.filter(function (t) { return !q || (t.name + " " + t.lessons.map(function (l) { return l.name; }).join(" ")).toLowerCase().indexOf(q) !== -1; });
    },
    topic: function () { var id = this.sel; return this.topics.find(function (t) { return t.id === id; }); },
    body: function () {
      var l = this.lesson;
      return { rev: l.rev, name: l.name, minutes: Number(l.minutes) || null, published: !!l.published, subs: l.subs.map(function (s) {
        return { id: s.id, code: s.code || null, name: s.name, weight: Number(s.weight), generators: s.generators,
                 blocks: s.blocks.map(function (b) { return { id: b.id, kind: b.kind, data: b.data }; }) };
      }) };
    },
    dirty: function () { return !!this.lesson && JSON.stringify(this.body()) !== this.clean; },
    leave: function () { return !this.dirty() || confirm(T.unsaved); },
    setLesson: function (l) {
      var n = 0;
      l.subs.forEach(function (s) {
        s.key = ++n; s.open = l.subs.length < 4;
        s.blocks.forEach(function (b) { b.key = ++n; prep(b); });
      });
      this.nextKey = n; this.lesson = l; this.lessonErr = ""; this.clean = JSON.stringify(this.body());
    },
    key: function () { return ++this.nextKey; },
    pick: function (id) { if (!this.leave()) return; this.sel = id; this.lesson = null; this.close(); },
    closeLesson: function () { if (this.leave()) this.lesson = null; },
    openLesson: function (id) {
      var self = this;
      call(cfg.urls.lesson.replace("/0", "/" + id)).then(function (j) {
        self.setLesson(j.lesson); self.close(); window.scrollTo({ top: 0 }); self.loadAi();
      }).catch(function (e) { rmToast(e.message); });
    },

    /* ---- AI qoralamalari (services/ai_drafts.py): dars qoralamasi, mavzu konspekti, AI savollari soni ---- */
    loadAi: function () {
      var self = this, l = this.lesson;
      this.ai = null;
      if (!l || !l.code) return;
      this.ai = { loading: true, err: "" };
      call(cfg.urls.ai.replace("/0/", "/" + l.id + "/")).then(function (j) {
        if (self.lesson === l) self.ai = { loading: false, err: "", lessons: j.lessons, konspekt: j.konspekt, questions: j.questions, missing: j.missing };
      }).catch(function (e) { if (self.lesson === l) self.ai = { loading: false, err: e.message }; });
    },
    draft: function (s) { return this.ai && this.ai.lessons && s.id ? this.ai.lessons[s.id] : null; },
    sourcesText: function (d) {
      return d.sources.map(function (x) { return x.nom + (x.betlar.length ? " (" + x.betlar.join(", ") + ")" : ""); }).join("; ");
    },
    draftCount: function () { return this.ai && this.ai.lessons ? Object.keys(this.ai.lessons).length : 0; },
    copyBlocks: function (list) {
      var self = this;
      return JSON.parse(JSON.stringify(list)).map(function (b) { b.id = null; b.key = self.key(); prep(b); return b; });
    },
    useDraft: function (s) {
      var d = this.draft(s);
      if (!d || (s.blocks.length && !confirm(T.aiReplace))) return;
      s.blocks = this.copyBlocks(d.blocks); s.open = true;
      rmToast(T.aiPlaced);
    },
    hasKonspekt: function () {
      var k = this.ai && this.ai.konspekt;
      return !!k && (!!k.sub_id || this.lesson.subs.some(function (s) { return s.code === k.code; }));
    },
    addKonspekt: function () {
      var k = this.ai && this.ai.konspekt;
      if (!k || this.hasKonspekt()) return;
      this.lesson.subs.push({ id: null, code: k.code, key: this.key(), name: T.konspekt, weight: 0, generators: [],
                              questions: 0, blocks: this.copyBlocks(k.blocks), open: true });
      rmToast(T.aiPlaced);
    },
    isKonspekt: function (s) { return !!s.code && /\.K$/.test(s.code); },
    svgUrl: function (b) {
      var svg = b.svg || b.data.svg;
      if (!svg || b.data.code !== b.svgCode) return "";
      return "data:image/svg+xml;base64," + btoa(unescape(encodeURIComponent(svg)));
    },
    /* Ichki kartalar: topic-new | topic-edit | topic-delete | lesson-new | lesson-delete */
    open: function (mode, arg) {
      var self = this, ref = { "topic-new": "newTopic", "topic-edit": "editTopic", "lesson-new": "newLesson" }[mode];
      this.mode = mode; this.err = ""; this.target = mode === "lesson-delete" ? arg : null;
      this.value = mode === "topic-edit" ? arg : "";
      if (ref) this.$nextTick(function () { self.$refs[ref] && self.$refs[ref].focus(); });
    },
    close: function () { this.mode = ""; this.value = ""; this.err = ""; this.target = null; },
    op: function (data, msg) {
      var self = this;
      if (this.busy) return Promise.resolve(null);
      this.busy = true;
      return call(cfg.urls.api, data).then(function (j) { self.topics = j.tree; self.close(); if (msg) rmToast(msg); return j; })
        .catch(function (e) { self.err = e.message; if (!self.mode) rmToast(e.message); return null; })
        .finally(function () { self.busy = false; });
    },
    saveTopic: function () {
      var self = this, editing = this.mode === "topic-edit";
      this.op({ op: "section_save", id: editing ? this.sel : null, name: this.value }, T.savedTopic)
        .then(function (j) { if (j && !editing) { self.sel = j.id; self.lesson = null; } });
    },
    deleteTopic: function () {
      var self = this;
      this.op({ op: "section_delete", id: this.sel }, T.deleted)
        .then(function (j) { if (j) { self.sel = self.topics[0] && self.topics[0].id; self.lesson = null; } });
    },
    addLesson: function () {
      var self = this;
      this.op({ op: "lesson_add", section_id: this.sel, name: this.value }, T.savedLesson).then(function (j) { if (j) self.openLesson(j.id); });
    },
    deleteLesson: function (l) { this.op({ op: "lesson_delete", id: l.id }, T.deleted); },
    move: function (kind, id, step) { this.op({ op: "move", kind: kind, id: id, step: step }); },

    /* ---- Dars ---- */
    save: function () {
      var self = this;
      if (this.busy) return;
      this.busy = true; this.lessonErr = "";
      call(cfg.urls.lesson.replace("/0", "/" + this.lesson.id), this.body()).then(function (j) {
        var opened = {}; self.lesson.subs.forEach(function (s) { opened[s.name.trim()] = s.open; });
        self.setLesson(j.lesson); self.topics = j.tree;
        self.lesson.subs.forEach(function (s) { if (s.name in opened) s.open = opened[s.name]; });
        rmToast(T.saved);
      }).catch(function (e) { self.lessonErr = e.message; })
        .finally(function () { self.busy = false; });
    },
    addSub: function () { this.lesson.subs.push({ id: null, key: this.key(), name: "", weight: 1, generators: [], questions: 0, blocks: [], open: true }); },
    removeSub: function (i) {
      var s = this.lesson.subs[i];
      if (s.questions) { rmToast(T.hasQuestions); return; }
      if (!s.blocks.length || confirm(T.confirmSub)) this.lesson.subs.splice(i, 1);
    },
    swap: function (list, i, d) { if (list[i + d]) list.splice(i + d, 0, list.splice(i, 1)[0]); },
    addBlock: function (s, kind) {
      var empty = { text: { title: "", body: "" }, code: { title: "", code: "", lang: "" }, image: { src: "", alt: "", caption: "" },
                    table: { title: "", body: "", head: true }, mermaid: { title: "", code: "", alt: "" }, formula: { title: "", tex: "" },
                    video: { title: "", url: "" }, callout: { title: "", body: "" }, links: { links: [{ title: "", url: "" }] },
                    quiz: { type: "choice", title: "", question: "", options: ["", "", ""], answer: 0, why: ["", "", ""], idk: false,
                            later: false, text: "", lang: "", code: "", choices_t: "", lines_t: "", reply: "", level: 1,
                            accept_t: "", hints_t: "", errors_t: "", solution: "" } };
      var data = JSON.parse(JSON.stringify(empty[kind]));
      if (rmTm.kinds.indexOf(kind) !== -1) data.say = [];
      s.blocks.push({ id: null, key: this.key(), kind: kind, data: data });
    },

    /* ---- O'qituvchi rejimi ssenariysi (data.say; bo'laklash — tm-script.js) ---- */
    tmOn: function (b) { return rmTm.kinds.indexOf(b.kind) !== -1 && Array.isArray(b.data.say); },
    tmUnits: function (b) { return rmTm.units(b.kind, b.data); },
    tmFilled: function (b) { return b.data.say.filter(function (x) { return x && String(x).trim(); }).length; },
    tmCount: function (b) {
      var f = this.tmFilled(b);
      return b.kind === "mermaid" ? (b.data.say.length || "") : (f ? f + " / " + this.tmUnits(b).length : "");
    },
    tmExtra: function (b) {                 // matn qisqarib, hech qaysi bo'lakka tushmay qolgan izohlar
      if (b.kind === "mermaid") return 0;
      return b.data.say.slice(this.tmUnits(b).length).filter(function (x) { return x && String(x).trim(); }).length;
    },
    tmListen: function (b) {
      var parts = b.kind === "mermaid"
        ? (this.tmFilled(b) ? b.data.say : [b.data.alt])
        : this.tmUnits(b).map(function (u, i) { var x = b.data.say[i]; return x && String(x).trim() ? x : u.auto; });
      var text = parts.filter(function (x) { return x && String(x).trim(); }).join(" ");
      if (!text) return;
      rmTm.voice().then(function (v) {
        if (!v) { rmToast(T.tmNoVoice); return; }
        speechSynthesis.cancel();
        var u = new SpeechSynthesisUtterance(text);
        u.voice = v; u.lang = v.lang;
        speechSynthesis.speak(u);
      });
    },
    /* ---- Nazorat savoli (quiz): o'qituvchi rejimida dars davomida beriladi ---- */
    quizDrop: function (b, oi) {
      b.data.options.splice(oi, 1);
      if (Array.isArray(b.data.why)) b.data.why.splice(oi, 1);
      if (b.data.answer === oi) b.data.answer = 0; else if (b.data.answer > oi) b.data.answer--;
    },
    known: function (k) { return this.kinds.some(function (x) { return x[0] === k; }); },
    icon: function (k) { var x = this.kinds.find(function (y) { return y[0] === k; }); return x ? x[1] : "note"; },
    label: function (k) { var x = this.kinds.find(function (y) { return y[0] === k; }); return x ? x[2] : k; },
    rows: function (body) { return (body || "").split("\n").filter(function (r) { return r.trim(); }).map(function (r) { return r.split("|").map(function (c) { return c.trim(); }); }); },
    upload: function (b, ev) {
      var f = ev.target.files[0], form = new FormData();
      if (!f) return;
      if (f.size > 2 * 1048576) { rmToast(rmT("bigImage")); ev.target.value = ""; return; }
      form.append("image", f);
      call(cfg.urls.image, form, true).then(function (j) { b.data.src = j.src; }).catch(function (e) { rmToast(e.message); ev.target.value = ""; });
    },
    src: function (s) { return cfg.urls.static + s; }
  };
};
