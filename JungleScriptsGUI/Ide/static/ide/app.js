(() => {
  const cfg = window.IDE_CONFIG;
  const $ = (id) => document.getElementById(id);
  const el = {
    list: $("file-list"), empty: $("file-empty"), code: $("code"), gutter: $("gutter"),
    name: $("current-name"), dirty: $("dirty-dot"), save: $("save-btn"), run: $("run-btn"),
    out: $("output"), clear: $("clear-btn"), newBtn: $("new-file-btn"),
    dialog: $("new-dialog"), form: $("new-form"), newName: $("new-name"),
    newErr: $("new-error"), newCancel: $("new-cancel"),
    splitter: $("splitter"), terminal: $("terminal-pane")
  };

  const state = { current: null, dirty: false };

  /* ---------- helpers ---------- */
  const fileUrl = (name) => cfg.api.file.replace("FILENAME", encodeURIComponent(name));

  async function api(url, method = "GET", body) {
    const res = await fetch(url, {
      method,
      headers: { "Content-Type": "application/json", "X-CSRFToken": cfg.csrfToken },
      body: body ? JSON.stringify(body) : undefined
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || "Request failed");
    return data;
  }

  function log(text, cls) {
    const span = document.createElement("span");
    if (cls) span.className = cls;
    span.textContent = text;
    el.out.appendChild(span);
    el.out.scrollTop = el.out.scrollHeight;
  }

  function setDirty(v) {
    state.dirty = v;
    el.dirty.hidden = !v;
  }

  function updateGutter() {
    const lines = el.code.value.split("\n").length;
    let s = "";
    for (let i = 1; i <= lines; i++) s += i + "\n";
    el.gutter.textContent = s;
    el.gutter.scrollTop = el.code.scrollTop;
  }

  function setEditorEnabled(on) {
    el.code.disabled = !on;
    el.save.disabled = !on;
    el.run.disabled = !on;
  }

  /* ---------- files ---------- */
  async function loadList() {
    const { files } = await api(cfg.api.list);
    el.list.innerHTML = "";
    el.empty.hidden = files.length > 0;
    files.forEach((name) => {
      const li = document.createElement("li");
      li.textContent = name;
      li.title = name;
      if (name === state.current) li.classList.add("active");
      li.addEventListener("click", () => openFile(name));
      el.list.appendChild(li);
    });
  }

  async function openFile(name) {
    if (state.dirty && !confirm("You have unsaved changes. Discard them?")) return;
    try {
      const { content } = await api(fileUrl(name));
      state.current = name;
      el.code.value = content;
      el.name.textContent = name;
      setEditorEnabled(true);
      setDirty(false);
      updateGutter();
      el.code.focus();
      await loadList();
    } catch (e) {
      log(e.message + "\n", "err");
    }
  }

  async function save() {
    if (!state.current) return true;
    try {
      await api(fileUrl(state.current), "POST", { content: el.code.value });
      setDirty(false);
      return true;
    } catch (e) {
      log("Could not save: " + e.message + "\n", "err");
      return false;
    }
  }

  async function run() {
    if (!state.current) return;
    el.run.disabled = true;
    if (!(await save())) { el.run.disabled = false; return; }
    log(`$ run ${state.current}\n`, "info");
    try {
      const r = await api(cfg.api.run, "POST", { name: state.current });
      if (r.stdout) log(r.stdout);
      if (r.stderr) log(r.stderr, "err");
      log(`\n[finished with exit code ${r.returncode}]\n\n`, "info");
    } catch (e) {
      log(e.message + "\n", "err");
    } finally {
      el.run.disabled = false;
    }
  }

  /* ---------- new file dialog ---------- */
  el.newBtn.addEventListener("click", () => {
    el.newName.value = "";
    el.newErr.hidden = true;
    el.dialog.showModal();
    el.newName.focus();
  });
  el.newCancel.addEventListener("click", () => el.dialog.close());
  el.form.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    try {
      const { name } = await api(cfg.api.create, "POST", { name: el.newName.value.trim() });
      el.dialog.close();
      state.dirty = false;           // creating a file shouldn't prompt about the old one twice
      await openFile(name);
    } catch (e) {
      el.newErr.textContent = e.message;
      el.newErr.hidden = false;
    }
  });

  /* ---------- editor behaviour ---------- */
  el.code.addEventListener("input", () => { setDirty(true); updateGutter(); });
  el.code.addEventListener("scroll", () => { el.gutter.scrollTop = el.code.scrollTop; });
  el.code.addEventListener("keydown", (e) => {
    if (e.key === "Tab") {                       // insert 4 spaces instead of leaving the field
      e.preventDefault();
      const { selectionStart: s, selectionEnd: en, value } = el.code;
      el.code.value = value.slice(0, s) + "    " + value.slice(en);
      el.code.selectionStart = el.code.selectionEnd = s + 4;
      el.code.dispatchEvent(new Event("input"));
    }
  });
  document.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s") { e.preventDefault(); save(); }
    if (e.key === "F5") { e.preventDefault(); run(); }
  });
  window.addEventListener("beforeunload", (e) => { if (state.dirty) { e.preventDefault(); e.returnValue = ""; } });

  el.save.addEventListener("click", save);
  el.run.addEventListener("click", run);
  el.clear.addEventListener("click", () => { el.out.textContent = ""; });

  /* ---------- resizable terminal ---------- */
  el.splitter.addEventListener("pointerdown", (e) => {
    el.splitter.setPointerCapture(e.pointerId);
    el.splitter.classList.add("dragging");
    const move = (ev) => {
      const main = el.terminal.parentElement.getBoundingClientRect();
      const h = Math.min(Math.max(main.bottom - ev.clientY, 80), main.height - 200);
      el.terminal.style.flex = `0 0 ${h}px`;
    };
    const up = () => {
      el.splitter.classList.remove("dragging");
      el.splitter.removeEventListener("pointermove", move);
      el.splitter.removeEventListener("pointerup", up);
    };
    el.splitter.addEventListener("pointermove", move);
    el.splitter.addEventListener("pointerup", up);
  });

  /* ---------- init ---------- */
  loadList().catch((e) => log(e.message + "\n", "err"));
})();
