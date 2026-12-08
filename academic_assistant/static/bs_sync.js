/* Sync Brightspace content: syllabi, decks, PDFs, assignment instructions and announcements.
   The student's own signed-in Brightspace tab reads course content with their session (the
   "Send to Academic Weapon" bookmark) and posts each item to this app tab, which saved it via
   /api/brightspace/item. Nothing is sent to an AI provider during sync. */
(function () {
  const BS = "https://brightspace.nyu.edu";

  // ---- Runs inside Brightspace when the student clicks the bookmark (must be self-contained). ----
  function awBrightspaceSync() {
    const BS = "https://brightspace.nyu.edu";
    if (location.origin !== BS) { alert("Open NYU Brightspace first, then click this bookmark."); return; }
    const app = window.opener;
    if (!app) { alert("Start from Academic Weapon: click Sync Brightspace there. It opens this tab; then click this bookmark again."); return; }
    const box = document.createElement("div");
    box.textContent = "Academic Weapon: connecting…";
    Object.assign(box.style, {position: "fixed", right: "16px", bottom: "16px", zIndex: 99999, background: "#10203a", color: "#fff", padding: "14px 18px", borderRadius: "10px", font: "14px system-ui", maxWidth: "360px", boxShadow: "0 8px 30px #0006"});
    document.body.appendChild(box);
    const say = t => { box.textContent = "Academic Weapon: " + t; };
    let appOrigin = null, sessionNonce = null, seq = 0;
    const waits = {};
    window.addEventListener("message", e => {
      const d = e.data || {};
      if (e.source !== app) return;
      if (d.aw === "bs-ready" && /^[a-f0-9]{32}$/.test(d.nonce||"") && /^http:\/\/(127\.0\.0\.1|localhost):\d+$/.test(e.origin)) { appOrigin = e.origin; sessionNonce=d.nonce; if (waits.ready) waits.ready(); }
      if (e.origin !== appOrigin || d.nonce !== sessionNonce) return;
      if (d.aw === "bs-plan" && waits.plan) waits.plan(d);
      if (d.aw === "bs-ack" && waits[d.n]) { waits[d.n](d); delete waits[d.n]; }
    });
    const post = m => app.postMessage(Object.assign({nonce:sessionNonce},m), appOrigin);
    const send = m => new Promise(res => { const n = ++seq; waits[n] = res; post(Object.assign({aw: "bs-item", n}, m)); setTimeout(() => { if (waits[n]) { delete waits[n]; res({ok: false, error: "No reply from the app"}); } }, 120000); });
    const api = async p => { const r = await fetch(p, {credentials: "same-origin"}); if (!r.ok) throw new Error("HTTP " + r.status); return r; };
    const b64 = buf => { const u = new Uint8Array(buf); let s = ""; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(s); };
    const extOf = name => ((String(name || "").split("?")[0].match(/\.([a-z0-9]+)$/i) || [])[1] || "").toLowerCase();
    const OK = ["pdf", "docx", "pptx", "xlsx", "txt", "md", "html", "htm"];
    const termRank = code => { const m = /^(JA|SP|SU|FA)(\d\d)/.exec(code || ""); return m ? Number(m[2]) * 10 + {JA: 0, SP: 1, SU: 2, FA: 3}[m[1]] : -1; };
    (async () => {
      app.postMessage({aw: "bs-hello"}, "*");  // no course data in the handshake
      await new Promise((res, rej) => { waits.ready = res; setTimeout(() => rej(new Error("The Academic Weapon tab did not answer. Is the app open?")), 8000); });
      say("reading your courses…");
      const en = await (await api("/d2l/api/lp/1.30/enrollments/myenrollments/?orgUnitTypeId=3&pageSize=200")).json();
      const all = (en.Items || []).map(i => ({id: i.OrgUnit.Id, name: i.OrgUnit.Name, code: i.OrgUnit.Code}));
      const now=new Date(),month=now.getMonth(),currentRank=(now.getFullYear()%100)*10+(month<5?1:month<8?2:3);
      const ranks=all.map(c=>termRank(c.code)).filter(r=>r>=0&&r<=currentRank);
      const latest=ranks.length?Math.max(...ranks):-1;
      const courses = all.filter(c => termRank(c.code) === latest);
      post({aw: "bs-courses", courses});
      say("choose classes in the Academic Weapon tab.");
      const plan = await new Promise(res => { waits.plan = res; });
      let saved = 0, skipped = 0, seen = 0;
      const push = async item => { seen++; const r = await send(item); if (r.ok) saved++; else skipped++; say(item.course_name + ": " + saved + " saved, " + skipped + " skipped…"); };
      for (const c of courses.filter(c => plan.ids.includes(c.id))) {
        const ou = c.id, base = {course_name: c.name};
        say(c.name + ": reading content…");
        try {
          const toc = await (await api("/d2l/api/le/1.75/" + ou + "/content/toc")).json();
          const topics = [];
          (function walk(mods, path) { for (const m of mods || []) { const p = path ? path + " / " + m.Title : m.Title; for (const t of m.Topics || []) topics.push([t, p]); walk(m.Modules, p); } })(toc.Modules, "");
          for (const [t, path] of topics) {
            const ext = extOf(t.Url);
            if (t.TypeIdentifier !== "File" || !OK.includes(ext)) { skipped++; continue; }
            try {
              const r = await api("/d2l/api/le/1.75/" + ou + "/content/topics/" + t.TopicId + "/file");
              const buf = await r.arrayBuffer();
              if (buf.byteLength > 20000000) { skipped++; continue; }
              await push(Object.assign({item_type: "file", title: t.Title, filename: t.Title + "." + ext, data: b64(buf), context: path, external_id: ou + ":topic:" + t.TopicId, source_url: BS + "/d2l/le/content/" + ou + "/viewContent/" + t.TopicId + "/View"}, base));
            } catch (e) { skipped++; }
          }
        } catch (e) { skipped++; }
        try {
          const folders = await (await api("/d2l/api/le/1.75/" + ou + "/dropbox/folders/")).json();
          for (const f of folders) {
            const instr = (f.CustomInstructions && (f.CustomInstructions.Html || f.CustomInstructions.Text)) || "";
            const due = f.DueDate ? "Due (from Brightspace): " + new Date(f.DueDate).toString() + "\n" : "";
            const url = BS + "/d2l/lms/dropbox/user/folder_submit_files.d2l?db=" + f.Id + "&ou=" + ou;
            await push(Object.assign({item_type: "text", category: "assignment", title: "Assignment: " + f.Name, text: "<p>Assignment: " + f.Name + "</p><p>" + due + "</p>" + (instr || "<p>No written instructions in Brightspace.</p>"), external_id: ou + ":drop:" + f.Id, source_url: url, context: "Assignments"}, base));
            for (const a of f.Attachments || []) {
              const ext = extOf(a.FileName);
              if (!OK.includes(ext) || a.Size > 20000000) { skipped++; continue; }
              try { const r = await api("/d2l/api/le/1.75/" + ou + "/dropbox/folders/" + f.Id + "/attachments/" + a.FileId); await push(Object.assign({item_type: "file", category: "assignment", title: f.Name + " — " + a.FileName, filename: a.FileName, data: b64(await r.arrayBuffer()), external_id: ou + ":drop:" + f.Id + ":att:" + a.FileId, source_url: url, context: "Assignments / " + f.Name}, base)); } catch (e) { skipped++; }
            }
          }
        } catch (e) { skipped++; }
        try {
          const news = await (await api("/d2l/api/le/1.75/" + ou + "/news/")).json();
          const url = BS + "/d2l/lms/news/main.d2l?ou=" + ou;
          for (const n of news) {
            const body = (n.Body && (n.Body.Html || n.Body.Text)) || "";
            const when = n.StartDate ? "Posted: " + new Date(n.StartDate).toString() : "";
            await push(Object.assign({item_type: "text", category: "announcement", title: "Announcement: " + n.Title, text: "<p>Announcement: " + n.Title + "</p><p>" + when + "</p>" + body, external_id: ou + ":news:" + n.Id, source_url: url, context: "Announcements"}, base));
            for (const a of n.Attachments || []) {
              const ext = extOf(a.FileName);
              if (!OK.includes(ext) || a.Size > 20000000) { skipped++; continue; }
              try { const r = await api("/d2l/api/le/1.75/" + ou + "/news/" + n.Id + "/attachments/" + a.FileId); await push(Object.assign({item_type: "file", title: n.Title + " — " + a.FileName, filename: a.FileName, data: b64(await r.arrayBuffer()), external_id: ou + ":news:" + n.Id + ":att:" + a.FileId, source_url: url, context: "Announcements / " + n.Title}, base)); } catch (e) { skipped++; }
            }
          }
        } catch (e) { skipped++; }
      }
      post({aw: "bs-done", saved, skipped});
      say("done: " + saved + " items saved, " + skipped + " skipped (videos, links, tools). Go back to the Academic Weapon tab.");
    })().catch(e => say("stopped: " + e.message));
  }

  // ---- App side ----
  const $ = id => document.getElementById(id);
  const norm = s => String(s || "").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
  let bsTab = null, bsNonce = "", allowedCourseNames = new Set(), bsCourses = [], stats = {saved: 0, skipped: 0, errors: []}, queue = Promise.resolve();

  function node(tag, cls, text) { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; }

  function buildDialog() {
    if ($("bs-dialog")) return $("bs-dialog");
    const d = node("dialog", "bs-dialog"); d.id = "bs-dialog";
    d.append(node("h2", null, "Sync course materials from Brightspace"));
    d.append(node("p", "bs-lead", "Imports syllabi, lecture decks, PDFs, spreadsheets, assignment instructions and announcements for the classes you choose. It uses your own Brightspace sign-in in Chrome. Nothing is sent to an AI provider."));
    const one = node("div", "bs-step");
    one.append(node("strong", null, "One-time setup: "), document.createTextNode("drag this button onto your bookmarks bar (Cmd+Shift+B shows the bar)."));
    const mark = node("a", "bs-bookmarklet", "Send to Academic Weapon");
    mark.href = "javascript:(" + encodeURIComponent(awBrightspaceSync.toString()) + ")()";
    mark.addEventListener("click", e => { e.preventDefault(); $("bs-status").textContent = "Drag this button to your bookmarks bar instead of clicking it."; });
    one.append(mark);
    const two = node("div", "bs-step");
    two.append(node("strong", null, "Each sync: "), document.createTextNode("open Brightspace from here, then click the bookmark in that tab."));
    const open = node("button", "dark", "Open Brightspace →"); open.type = "button";
    open.onclick = () => { bsNonce=crypto.randomUUID().replaceAll("-","");allowedCourseNames=new Set();bsTab = window.open(BS + "/d2l/home", "aw-brightspace"); $("bs-status").textContent = "In the Brightspace tab, sign in if asked, then click “Send to Academic Weapon” in your bookmarks bar."; };
    two.append(open);
    const list = node("div", "bs-courses"); list.id = "bs-courses";
    const status = node("p", "bs-status"); status.id = "bs-status"; status.setAttribute("role", "status");
    const close = node("button", null, "Close"); close.type = "button"; close.onclick = () => d.close();
    d.append(one, two, list, status, close);
    document.body.append(d);
    return d;
  }

  function openDialog() { buildDialog().showModal(); }
  window.openBrightspaceSync = openDialog;

  function renderCourseChoice(source) {
    const list = $("bs-courses"); list.replaceChildren();
    const lib = (typeof libraryData !== "undefined" && libraryData && libraryData.courses) || [];
    const selected = new Set(lib.map(c => norm(c.name)));
    list.append(node("h3", null, "Which classes should be imported?"));
    bsCourses.forEach(c => {
      const label = node("label", "bs-course"); const box = document.createElement("input");
      box.type = "checkbox"; box.value = String(c.id); box.checked = selected.has(norm(c.name));
      label.append(box, document.createTextNode(" " + c.name));
      list.append(label);
    });
    list.append(node("p", "small", "Checked classes match your semester classes. Checking another class adds it to your semester."));
    const go = node("button", "dark", "Import selected classes"); go.type = "button";
    go.onclick = () => {
      const ids = [...list.querySelectorAll("input:checked")].map(x => Number(x.value));
      if (!ids.length) { $("bs-status").textContent = "Choose at least one class."; return; }
      stats = {saved: 0, skipped: 0, errors: []};
      allowedCourseNames=new Set(bsCourses.filter(c=>ids.includes(c.id)).map(c=>norm(c.name)));
      source.postMessage({aw: "bs-plan", ids, nonce:bsNonce}, BS);
      list.replaceChildren(node("p", null, "Importing… keep both tabs open. Big decks take a few seconds each."));
    };
    list.append(go);
  }

  window.addEventListener("message", e => {
    if (e.origin !== BS || e.source !== bsTab || !bsTab) return;
    const d = e.data || {};
    if (!$("bs-dialog")) buildDialog();
    if (!$("bs-dialog").open) $("bs-dialog").showModal();
    if (d.aw === "bs-hello") { e.source.postMessage({aw: "bs-ready",nonce:bsNonce}, BS); $("bs-status").textContent = "Connected to Brightspace."; return; }
    if (d.nonce !== bsNonce) return;
    if (d.aw === "bs-courses" && Array.isArray(d.courses)) { bsCourses = d.courses.slice(0, 30); renderCourseChoice(e.source); return; }
    if (d.aw === "bs-item") {
      if(!allowedCourseNames.has(norm(d.course_name)))return;
      const source = e.source, n = d.n;
      const payload = {course_name: d.course_name, item_type: d.item_type, category: d.category, title: d.title, filename: d.filename, data: d.data, text: d.text, context: d.context, external_id: d.external_id, source_url: d.source_url};
      queue = queue.then(async () => {
        try { await api("/api/brightspace/item", payload); stats.saved++; source.postMessage({aw: "bs-ack", n, nonce:bsNonce, ok: true}, BS); }
        catch (err) { stats.skipped++; stats.errors.push(d.title + ": " + err.message); source.postMessage({aw: "bs-ack", n, nonce:bsNonce, ok: false, error: err.message}, BS); }
        $("bs-status").textContent = stats.saved + " items saved · " + stats.skipped + " skipped · latest: " + (d.course_name || "") + " — " + (d.title || "");
      });
      return;
    }
    if (d.aw === "bs-done") {
      queue.then(async () => {
        try { if (typeof loadLibrary === "function") await loadLibrary(); } catch (err) {}
        $("bs-courses").replaceChildren(node("p", null, "Done. " + stats.saved + " items saved to your classes." + (stats.errors.length ? " Not imported: " + stats.errors.slice(0, 6).join(" · ") : "")));
        $("bs-status").textContent = "Sync finished. Ask the study partner about any of it; answers can cite saved source passages; review important claims in Brightspace.";
      });
    }
  });

  function hook(id) {
    const b = $(id); if (!b) return;
    const previous = b.onclick;
    b.onclick = async ev => { try { if (previous) await previous.call(b, ev); } catch (err) {} openDialog(); };
  }
  hook("home-sync"); hook("cal-sync");
  window.awBrightspaceSync = awBrightspaceSync;
})();
