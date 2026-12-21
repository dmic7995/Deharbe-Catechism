(function () {
  "use strict";

  var STORAGE_KEY = "deharbe-catechism-progress-v1";
  var STATUS_LABELS = {
    "": "Not Started",
    "prog": "In Progress",
    "studied": "Studied / Taught",
    "done": "Mastered"
  };

  var UNIT_META = [
    { group: "Front Matter", ord: "0", subtitle: "Preface, Teaching Method & Abbreviations" },
    { group: "History of Revealed Religion", ord: "I", subtitle: "Adam to Christ & History of the Church" },
    { group: "Part I — On Faith", ord: "II", subtitle: "Faith in General & The Twelve Articles of the Creed" },
    { group: "Part II — The Commandments", ord: "III", subtitle: "Charity, Ten Commandments, Church Precepts, Sin & Virtue" },
    { group: "Part III — The Means of Grace", ord: "IV", subtitle: "Grace, Seven Sacraments, Prayer & Sacramentals" },
    { group: "Recapitulation", ord: "V", subtitle: "Synthesis of Christian Doctrine" }
  ];

  var sections = [];
  var chunkCache = {};
  var state = loadState();
  var activeLessonId = null;
  var lastUndoSnapshot = null;
  var undoTimer = null;

  function loadState() {
    try {
      var raw = localStorage.getItem(STORAGE_KEY);
      return raw ? JSON.parse(raw) : { statuses: {}, notes: {} };
    } catch (e) {
      return { statuses: {}, notes: {} };
    }
  }

  function saveState() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch (e) {}
  }

  function getStatus(id) {
    return (state.statuses && state.statuses[id]) || "";
  }

  function setStatus(id, val) {
    if (!state.statuses) state.statuses = {};
    if (!val) delete state.statuses[id];
    else state.statuses[id] = val;
    saveState();
  }

  function getNote(id) {
    return (state.notes && state.notes[id]) || "";
  }

  function setNote(id, txt) {
    if (!state.notes) state.notes = {};
    if (!txt.trim()) delete state.notes[id];
    else state.notes[id] = txt.trim();
    saveState();
  }

  /* ---------- Theme Management ---------- */
  var themeBtn = document.getElementById("btn-theme");
  function applyTheme(t) {
    var mode = t === "dark" ? "dark" : "light";
    document.documentElement.setAttribute("data-theme", mode);
    try { localStorage.setItem("cursus-theme", mode); } catch (e) {}
    if (themeBtn) themeBtn.textContent = mode === "dark" ? "Theme: Candlelit" : "Theme: Parchment";
    var iframe = document.getElementById("anatomy-frame");
    if (iframe && iframe.contentWindow) {
      try {
        iframe.contentWindow.postMessage({ __cursus: 1, op: "theme", theme: mode }, "*");
      } catch (e) {}
    }
  }
  applyTheme(document.documentElement.getAttribute("data-theme") || "light");
  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      var cur = document.documentElement.getAttribute("data-theme");
      applyTheme(cur === "dark" ? "light" : "dark");
    });
  }

  /* ---------- View Tabs ---------- */
  var tabs = document.querySelectorAll(".nav-tab");
  var views = {
    planner: document.getElementById("view-planner"),
    reader: document.getElementById("view-reader"),
    orgchart: document.getElementById("view-orgchart"),
    apparatus: document.getElementById("view-apparatus")
  };

  var orgLoaded = false;
  function loadOrgChart() {
    if (orgLoaded) return;
    orgLoaded = true;
    fetch("data/org_chart.json")
      .then(function (r) { return r.json(); })
      .then(function (org) {
        var sumEl = document.getElementById("org-summary");
        var rs = org.recertification_summary || {};
        sumEl.innerHTML =
          '<div class="overall-head">' +
            '<strong>Folder-Structure Organizational Chart &amp; Disconnecting-Paragraph Audit</strong>' +
            '<span>' + org.total_sections + ' sections · clean: ' + rs.clean + ' · minor: ' + rs.minor + ' · restructure: ' + rs.restructure + ' (' + rs.total_flags + ' flags queued post-Einstein)</span>' +
          '</div>';
        var treeEl = document.getElementById("org-tree");
        treeEl.innerHTML = "";
        (org.groups || []).forEach(function (g) {
          var folder = g.sections[0] ? g.sections[0].corpus_path.split("/").slice(0, 2).join("/") : "corpus/";
          var secEl = document.createElement("section");
          secEl.className = "cx-nat-sec";
          var rows = g.sections.map(function (s) {
            var gradeColor = s.grade === "clean" ? "var(--done)" : (s.grade === "minor" ? "var(--gilt)" : "var(--rubric)");
            return '<li class="lesson-row">' +
              '<span class="lesson-badge">' + escapeHtml(s.id) + '</span>' +
              '<div class="lesson-info">' +
                '<p class="lesson-name">' + escapeHtml(s.title) + '</p>' +
                '<div class="lesson-sub"><code>' + escapeHtml(s.corpus_path) + '</code> · pp. ' + escapeHtml(s.pages) + ' · Regions: ' + escapeHtml((s.page_layout_regions || []).join(", ")) + '</div>' +
              '</div>' +
              '<span class="lesson-badge" style="color:' + gradeColor + ';border-color:' + gradeColor + ';">' + escapeHtml(s.grade.toUpperCase()) + ' (' + s.flag_count + ')</span>' +
            '</li>';
          }).join("");
          secEl.innerHTML =
            '<div class="cx-sec-head">' +
              '<div class="unit-title">' + escapeHtml(g.group) + ' <code style="font-size:0.82rem;color:var(--mute);">' + escapeHtml(folder) + '/</code></div>' +
              '<span class="unit-stats">' + g.sections.length + ' files</span>' +
            '</div>' +
            '<ul class="lesson-list">' + rows + '</ul>';
          treeEl.appendChild(secEl);
        });
      });
  }

  function switchView(name) {
    tabs.forEach(function (t) {
      t.setAttribute("aria-selected", t.getAttribute("data-view") === name ? "true" : "false");
    });
    Object.keys(views).forEach(function (k) {
      if (views[k]) views[k].hidden = k !== name;
    });
    if (name === "reader" && !activeLessonId && sections.length) {
      openLessonInReader(sections[0].id);
    }
    if (name === "orgchart") {
      loadOrgChart();
    }
  }

  tabs.forEach(function (t) {
    t.addEventListener("click", function () {
      switchView(t.getAttribute("data-view"));
    });
  });

  /* ---------- Undo Toast ---------- */
  var undoToast = document.getElementById("undo-toast");
  var undoMsg = document.getElementById("undo-msg");
  var undoBtn = document.getElementById("btn-undo");

  function showUndo(message, snapshot) {
    lastUndoSnapshot = snapshot;
    undoMsg.textContent = message;
    undoToast.hidden = false;
    clearTimeout(undoTimer);
    undoTimer = setTimeout(function () {
      undoToast.hidden = true;
    }, 6500);
  }

  if (undoBtn) {
    undoBtn.addEventListener("click", function () {
      if (!lastUndoSnapshot) return;
      state = JSON.parse(lastUndoSnapshot);
      saveState();
      undoToast.hidden = true;
      renderAll();
    });
  }

  /* ---------- Export / Import ---------- */
  var exportBtn = document.getElementById("btn-export");
  if (exportBtn) {
    exportBtn.addEventListener("click", function () {
      var blob = new Blob([JSON.stringify(state, null, 2)], { type: "application/json" });
      var url = URL.createObjectURL(blob);
      var a = document.createElement("a");
      a.href = url;
      a.download = "deharbe-catechism-progress.json";
      a.click();
      URL.revokeObjectURL(url);
    });
  }

  var importInput = document.getElementById("input-import");
  if (importInput) {
    importInput.addEventListener("change", function (e) {
      var file = e.target.files && e.target.files[0];
      if (!file) return;
      var reader = new FileReader();
      reader.onload = function () {
        try {
          var parsed = JSON.parse(reader.result);
          if (parsed && typeof parsed === "object") {
            state = { statuses: parsed.statuses || {}, notes: parsed.notes || {} };
            saveState();
            renderAll();
          }
        } catch (err) {
          alert("Could not parse JSON progress file.");
        }
      };
      reader.readAsText(file);
    });
  }

  /* ---------- Render Planner ---------- */
  function computeCounts(list) {
    var total = list.length;
    var done = 0, studied = 0, prog = 0, qs = 0, mins = 0, words = 0;
    list.forEach(function (s) {
      var st = getStatus(s.id);
      if (st === "done") done++;
      else if (st === "studied") studied++;
      else if (st === "prog") prog++;
      qs += s.questions_count || 0;
      mins += s.est_minutes || 0;
      words += s.words || 0;
    });
    return { total: total, done: done, studied: studied, prog: prog, qs: qs, mins: mins, words: words };
  }

  function renderOverall() {
    var c = computeCounts(sections);
    var pctDone = c.total ? (c.done / c.total) * 100 : 0;
    var pctStudied = c.total ? (c.studied / c.total) * 100 : 0;
    var pctProg = c.total ? (c.prog / c.total) * 100 : 0;
    document.getElementById("m-done").style.width = pctDone.toFixed(1) + "%";
    document.getElementById("m-studied").style.width = pctStudied.toFixed(1) + "%";
    document.getElementById("m-prog").style.width = pctProg.toFixed(1) + "%";
    var completed = c.done + c.studied;
    var pct = c.total ? Math.round((completed / c.total) * 100) : 0;
    document.getElementById("overall-meter").setAttribute("aria-valuenow", String(pct));
    document.getElementById("overall-stats").textContent =
      completed + " / " + c.total + " lessons completed (" + pct + "%) · " +
      c.done + " mastered · " + c.prog + " in progress · " + c.qs + " Q&As";
  }

  function renderUnitCards() {
    var ul = document.getElementById("unit-cards");
    ul.innerHTML = "";
    UNIT_META.forEach(function (um) {
      var list = sections.filter(function (s) { return s.group === um.group; });
      if (!list.length) return;
      var c = computeCounts(list);
      var pDone = (c.done / c.total) * 100;
      var pStudied = (c.studied / c.total) * 100;
      var pProg = (c.prog / c.total) * 100;

      var li = document.createElement("li");
      li.className = "vol";
      li.innerHTML =
        '<div class="ord">' + um.ord + '</div>' +
        '<div class="body">' +
          '<h2>' + escapeHtml(um.group) + '</h2>' +
          '<p class="meta" style="margin:0">' + escapeHtml(um.subtitle) + '</p>' +
          '<div class="meter">' +
            '<span class="m-done" style="width:' + pDone.toFixed(1) + '%"></span>' +
            '<span class="m-studied" style="width:' + pStudied.toFixed(1) + '%"></span>' +
            '<span class="m-prog" style="width:' + pProg.toFixed(1) + '%"></span>' +
          '</div>' +
          '<div class="meta">' + (c.done + c.studied) + '/' + c.total + ' lessons · ' + c.qs + ' Q&amp;As · ~' + Math.round(c.mins / 60) + 'h study</div>' +
          '<div class="row">' +
            '<button type="button" class="btn-primary js-jump-unit" data-group="' + escapeAttr(um.group) + '">Open Unit</button>' +
            '<button type="button" class="btn-secondary js-read-first" data-id="' + escapeAttr(list[0].id) + '">Read First</button>' +
          '</div>' +
        '</div>';
      ul.appendChild(li);
    });

    ul.querySelectorAll(".js-jump-unit").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var grp = btn.getAttribute("data-group");
        document.getElementById("filter-group").value = grp;
        renderAccordion();
        document.getElementById("units-accordion").scrollIntoView({ behavior: "smooth" });
      });
    });

    ul.querySelectorAll(".js-read-first").forEach(function (btn) {
      btn.addEventListener("click", function () {
        openLessonInReader(btn.getAttribute("data-id"));
        switchView("reader");
      });
    });
  }

  var openStageByGroup = {};

  function renderAccordion() {
    var container = document.getElementById("units-accordion");
    var q = (document.getElementById("search-lessons").value || "").toLowerCase().trim();
    var grpFilter = document.getElementById("filter-group").value;
    var stFilter = document.getElementById("filter-status").value;

    container.innerHTML = "";
    var anyRendered = false;

    UNIT_META.forEach(function (um) {
      if (grpFilter !== "all" && grpFilter !== um.group) return;
      var unitSections = sections.filter(function (s) {
        if (s.group !== um.group) return false;
        if (stFilter !== "all" && getStatus(s.id) !== stFilter) return false;
        if (q) {
          var hay = (s.id + " " + s.title + " " + s.pages + " " + getNote(s.id)).toLowerCase();
          if (hay.indexOf(q) === -1) return false;
        }
        return true;
      });
      if (!unitSections.length) return;
      anyRendered = true;

      var c = computeCounts(unitSections);
      var pDone = (c.done / c.total) * 100;
      var pStudied = (c.studied / c.total) * 100;
      var pProg = (c.prog / c.total) * 100;

      var card = document.createElement("section");
      card.className = "cx-nat-sec";

      var head = document.createElement("div");
      head.className = "cx-sec-head";
      head.innerHTML =
        '<div>' +
          '<div class="unit-title">' + escapeHtml(um.ord + ". " + um.group) + '</div>' +
          '<div class="unit-stats">' + (c.done + c.studied) + '/' + c.total + ' completed · ' + c.qs + ' Q&amp;As · ' + c.words.toLocaleString() + ' words · ~' + c.mins + ' min</div>' +
        '</div>' +
        '<div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;">' +
          '<button type="button" class="btn-secondary js-bulk" data-val="prog">Unit In Progress</button>' +
          '<button type="button" class="btn-secondary js-bulk" data-val="studied">Unit Studied</button>' +
          '<button type="button" class="btn-secondary js-bulk" data-val="done">Unit Mastered</button>' +
          '<button type="button" class="btn-secondary js-bulk" data-val="">Reset</button>' +
        '</div>';

      head.querySelectorAll(".js-bulk").forEach(function (b) {
        b.addEventListener("click", function () {
          var snap = JSON.stringify(state);
          var val = b.getAttribute("data-val");
          unitSections.forEach(function (s) { setStatus(s.id, val); });
          renderAll();
          showUndo("Updated " + unitSections.length + " lessons in " + um.group + ".", snap);
        });
      });

      var meter = document.createElement("div");
      meter.className = "meter";
      meter.style.height = "4px";
      meter.innerHTML =
        '<span class="m-done" style="width:' + pDone.toFixed(1) + '%"></span>' +
        '<span class="m-studied" style="width:' + pStudied.toFixed(1) + '%"></span>' +
        '<span class="m-prog" style="width:' + pProg.toFixed(1) + '%"></span>';

      var rail = document.createElement("div");
      rail.className = "cx-rail";
      rail.setAttribute("role", "listbox");
      rail.setAttribute("aria-label", um.group + " lessons");

      var stage = document.createElement("div");
      stage.className = "cx-stage";
      var activeId = openStageByGroup[um.group] || null;
      if (activeId && !unitSections.some(function (s) { return s.id === activeId; })) {
        activeId = null;
      }
      stage.hidden = !activeId;

      function renderStage(sec) {
        if (!sec) {
          stage.hidden = true;
          stage.innerHTML = "";
          return;
        }
        stage.hidden = false;
        var st = getStatus(sec.id);
        var note = getNote(sec.id);
        stage.innerHTML =
          '<div class="cx-stage-head">' +
            '<div>' +
              '<div style="font:600 0.76rem var(--sans);color:var(--rubric);text-transform:uppercase;letter-spacing:0.05em;">' + escapeHtml(sec.id) + ' · pp. ' + escapeHtml(sec.pages) + '</div>' +
              '<h3 style="margin:2px 0 0;font-size:1.25rem;">' + escapeHtml(sec.title) + '</h3>' +
              (note ? '<div style="font:400 0.82rem var(--sans);color:var(--mute);margin-top:3px;">Note: ' + escapeHtml(note) + '</div>' : '') +
            '</div>' +
            '<div class="lesson-controls">' +
              '<select class="status-select" aria-label="Status for ' + escapeAttr(sec.title) + '">' +
                '<option value=""' + (st === "" ? " selected" : "") + '>Not Started</option>' +
                '<option value="prog"' + (st === "prog" ? " selected" : "") + '>In Progress</option>' +
                '<option value="studied"' + (st === "studied" ? " selected" : "") + '>Studied / Taught</option>' +
                '<option value="done"' + (st === "done" ? " selected" : "") + '>Mastered</option>' +
              '</select>' +
              '<button type="button" class="btn-secondary js-note">Note</button>' +
              '<button type="button" class="btn-primary js-read">Open in Reader</button>' +
              '<button type="button" class="btn-secondary js-close-stage" aria-label="Close stage">Close</button>' +
            '</div>' +
          '</div>' +
          '<div class="cx-stage-preview">Loading lesson preview…</div>';

        stage.querySelector(".status-select").addEventListener("change", function (ev) {
          setStatus(sec.id, ev.target.value);
          renderAll();
        });
        stage.querySelector(".js-note").addEventListener("click", function () {
          var next = window.prompt("Lesson plan note / target date for " + sec.title + ":", getNote(sec.id));
          if (next !== null) {
            setNote(sec.id, next);
            renderStage(sec);
          }
        });
        stage.querySelector(".js-read").addEventListener("click", function () {
          openLessonInReader(sec.id);
          switchView("reader");
        });
        stage.querySelector(".js-close-stage").addEventListener("click", function () {
          openStageByGroup[um.group] = null;
          renderAccordion();
        });

        loadChunk(sec.chunk).then(function (chunkData) {
          var full = chunkData.find(function (item) { return item.id === sec.id; });
          var prevEl = stage.querySelector(".cx-stage-preview");
          if (!prevEl || !full) return;
          var snippet = full.items.slice(0, 6).map(function (it) {
            if (it.k === "q") return '<p style="margin:0.4rem 0;color:var(--rubric);font-weight:600;">' + escapeHtml(it.text) + '</p>';
            if (it.k === "a") return '<p style="margin:0.2rem 0 0.6rem;">' + escapeHtml(it.text) + '</p>';
            return '<p style="margin:0.3rem 0;">' + escapeHtml(it.text) + '</p>';
          }).join("");
          prevEl.innerHTML = snippet || '<p style="margin:0;color:var(--mute);">Open in Reader to view full text.</p>';
        });
      }

      unitSections.forEach(function (s) {
        var st = getStatus(s.id);
        var tile = document.createElement("button");
        tile.type = "button";
        tile.className = "cx-subtile";
        tile.setAttribute("data-status", st);
        tile.setAttribute("aria-selected", activeId === s.id ? "true" : "false");
        tile.innerHTML =
          '<span class="lesson-badge" style="align-self:flex-start;">' + escapeHtml(s.id) + '</span>' +
          '<span class="cx-subtile-title">' + escapeHtml(s.title) + '</span>' +
          '<span class="cx-subtile-meta">pp. ' + escapeHtml(s.pages) + ' · ' + s.questions_count + ' Qs · ' + escapeHtml(STATUS_LABELS[st]) + '</span>';

        tile.addEventListener("click", function () {
          openStageByGroup[um.group] = (openStageByGroup[um.group] === s.id) ? null : s.id;
          renderAccordion();
        });

        rail.appendChild(tile);
      });

      if (activeId) {
        var activeSec = unitSections.find(function (s) { return s.id === activeId; });
        if (activeSec) renderStage(activeSec);
      }

      card.appendChild(head);
      card.appendChild(meter);
      card.appendChild(rail);
      card.appendChild(stage);
      container.appendChild(card);
    });

    if (!anyRendered) {
      container.innerHTML = '<div class="overall-bar"><p style="margin:0;color:var(--mute);">No lessons match the current filter.</p></div>';
    }
  }

  /* ---------- Reader ---------- */
  function renderReaderToc() {
    var toc = document.getElementById("reader-toc");
    toc.innerHTML = "";
    sections.forEach(function (s) {
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "reader-nav-item";
      btn.textContent = s.id + " · " + s.title;
      btn.setAttribute("aria-current", s.id === activeLessonId ? "true" : "false");
      btn.addEventListener("click", function () {
        openLessonInReader(s.id);
      });
      toc.appendChild(btn);
    });
  }

  function loadChunk(chunkName) {
    if (chunkCache[chunkName]) return Promise.resolve(chunkCache[chunkName]);
    return fetch("data/content/" + chunkName + ".json")
      .then(function (r) { return r.json(); })
      .then(function (data) {
        chunkCache[chunkName] = data;
        return data;
      });
  }

  function openLessonInReader(id) {
    var sec = sections.find(function (s) { return s.id === id; });
    if (!sec) return;
    activeLessonId = id;
    renderReaderToc();
    var box = document.getElementById("reader-content");
    box.innerHTML = "<p>Loading lesson…</p>";

    loadChunk(sec.chunk).then(function (chunkData) {
      var full = chunkData.find(function (item) { return item.id === id; });
      if (!full) {
        box.innerHTML = "<p>Lesson content not found.</p>";
        return;
      }
      var idx = sections.findIndex(function (s) { return s.id === id; });
      var prevSec = idx > 0 ? sections[idx - 1] : null;
      var nextSec = idx < sections.length - 1 ? sections[idx + 1] : null;

      var html =
        '<div style="display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:8px;border-bottom:1px solid var(--line);padding-bottom:10px;margin-bottom:16px;">' +
          '<div>' +
            '<div style="font:600 0.78rem var(--sans);color:var(--rubric);text-transform:uppercase;letter-spacing:0.05em;">' + escapeHtml(sec.group) + ' · ' + escapeHtml(sec.id) + '</div>' +
            '<h2 style="margin:4px 0 0;font-size:1.65rem;">' + escapeHtml(sec.title) + '</h2>' +
            '<div style="font:400 0.8rem var(--sans);color:var(--mute);margin-top:4px;">Pages ' + escapeHtml(sec.pages) + ' · ' + sec.questions_count + ' Questions · ~' + sec.est_minutes + ' min</div>' +
          '</div>' +
          '<button type="button" class="btn-primary" id="reader-mark-done">Mark Mastered</button>' +
        '</div>';

      full.items.forEach(function (it) {
        if (it.k === "sh") html += '<h3 style="margin-top:1.5rem;color:var(--ink);">' + escapeHtml(it.text) + '</h3>';
        else if (it.k === "q") html += '<div class="qa-q">' + escapeHtml(it.text) + '</div>';
        else if (it.k === "a") html += '<div class="qa-a">' + escapeHtml(it.text) + '</div>';
        else if (it.k === "app") html += '<div class="qa-app">' + escapeHtml(it.text) + '</div>';
        else if (it.k === "exam") html += '<div class="qa-exam"><strong>Examination:</strong> ' + escapeHtml(it.text) + '</div>';
        else html += '<p>' + escapeHtml(it.text) + '</p>';
      });

      html += '<div style="display:flex;justify-content:space-between;gap:12px;margin-top:28px;padding-top:14px;border-top:1px solid var(--line);flex-wrap:wrap;">';
      if (prevSec) html += '<button type="button" class="btn-secondary" id="reader-prev">← ' + escapeHtml(prevSec.title) + '</button>';
      else html += '<span></span>';
      if (nextSec) html += '<button type="button" class="btn-primary" id="reader-next">' + escapeHtml(nextSec.title) + ' →</button>';
      html += '</div>';

      box.innerHTML = html;

      var doneBtn = document.getElementById("reader-mark-done");
      if (doneBtn) {
        doneBtn.addEventListener("click", function () {
          setStatus(sec.id, "done");
          renderAll();
          doneBtn.textContent = "Mastered ✓";
        });
      }
      var pBtn = document.getElementById("reader-prev");
      if (pBtn && prevSec) pBtn.addEventListener("click", function () { openLessonInReader(prevSec.id); window.scrollTo({ top: 0, behavior: "smooth" }); });
      var nBtn = document.getElementById("reader-next");
      if (nBtn && nextSec) nBtn.addEventListener("click", function () { openLessonInReader(nextSec.id); window.scrollTo({ top: 0, behavior: "smooth" }); });
    });
  }

  function escapeHtml(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }
  function escapeAttr(s) {
    return escapeHtml(s).replace(/'/g, "&#39;");
  }

  function renderAll() {
    renderOverall();
    renderUnitCards();
    renderAccordion();
  }

  /* ---------- Bootstrap ---------- */
  fetch("data/sections.json")
    .then(function (r) { return r.json(); })
    .then(function (data) {
      sections = data;
      var grpSel = document.getElementById("filter-group");
      UNIT_META.forEach(function (um) {
        var opt = document.createElement("option");
        opt.value = um.group;
        opt.textContent = um.ord + ". " + um.group;
        grpSel.appendChild(opt);
      });
      document.getElementById("search-lessons").addEventListener("input", renderAccordion);
      document.getElementById("filter-group").addEventListener("change", renderAccordion);
      document.getElementById("filter-status").addEventListener("change", renderAccordion);
      renderAll();
      renderReaderToc();
    });
})();
