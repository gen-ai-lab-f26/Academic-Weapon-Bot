/* One-click study tools above the chat box. Each sets a server mode with its own retrieval
   and output format (see tutor.MODES), so students do not need to know how to prompt. */
(function () {
  const $ = id => document.getElementById(id);
  const form = $("chat-form"), box = $("chat-question");
  if (!form || !box) return;
  const tools = [
    {mode: "assignment", label: "Prep an assignment", hint: "What to submit, which lectures it uses, a step plan"},
    {mode: "guide", label: "Exam study guide", hint: "Topics in lecture order with cited key ideas and practice questions", text: "Make me a study guide for the final exam."},
    {mode: "quiz", label: "Quiz me", hint: "One question at a time from your slides", text: "Quiz me on "},
    {mode: "explain", label: "Explain a lecture idea", hint: "Plain explanation with an example, cited", text: "Explain this idea from the lectures: "}
  ];
  const bar = document.createElement("div"); bar.className = "study-tools"; bar.setAttribute("role", "toolbar"); bar.setAttribute("aria-label", "Study tools");
  const picker = document.createElement("select"); picker.className = "study-tool-picker"; picker.hidden = true; picker.setAttribute("aria-label", "Choose an assignment");
  const note = document.createElement("p"); note.className = "study-tool-note";
  const buttons = tools.map(t => {
    const b = document.createElement("button"); b.type = "button"; b.className = "study-tool"; b.textContent = t.label; b.title = t.hint;
    b.onclick = () => choose(t); bar.append(b); return [t, b];
  });
  function assignmentsForClass() {
    const lib = (typeof libraryData !== "undefined" && libraryData) || {};
    const cls = (typeof currentClass !== "undefined" && currentClass) || "";
    return (lib.materials || []).filter(m => m.course_id === cls && m.kind === "assignment").map(m => m.title.replace(/^Assignment:\s*/, "")).filter((v, i, a) => a.indexOf(v) === i).slice(0, 40);
  }
  function choose(t) {
    window.awNextMode = t.mode;
    buttons.forEach(([x, b]) => b.classList.toggle("active", x === t));
    note.textContent = t.hint + ". Tick “Allow AI” and press Send.";
    picker.hidden = t.mode !== "assignment";
    if (t.mode === "assignment") {
      const list = assignmentsForClass();
      picker.replaceChildren(new Option(list.length ? "Choose an assignment…" : "No saved assignments yet: sync Brightspace or type one", ""));
      list.forEach(a => picker.append(new Option(a, a)));
      box.value = "Prep me for the assignment ";
    } else box.value = t.text;
    window.awDraftText=box.value;window.awAssignmentTitle="";
    box.focus(); box.setSelectionRange(box.value.length, box.value.length);
  }
  picker.onchange = () => { if (picker.value) { box.value = "Prep me for the assignment “" + picker.value + "”."; window.awDraftText=box.value;window.awAssignmentTitle=picker.value;box.focus(); } };
  window.awToolReset = mode => {
    const t = tools.find(x => x.mode === mode);
    buttons.forEach(([x, b]) => b.classList.toggle("active", !!t && x === t));
    picker.hidden = true; note.textContent = t ? t.hint + ". Tick “Allow AI” and press Send." : "";
  };
  box.addEventListener("input", () => { if (!box.value.trim()) { window.awNextMode = "auto"; window.awToolReset(); } });
  form.insertBefore(bar, form.firstChild);
  bar.after(picker); picker.after(note);
})();
