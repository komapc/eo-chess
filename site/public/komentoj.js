// Komentoj sub blogaj afiŝoj: <section id="komentoj" data-afisxo="…" hidden> (tools/blogo_site.py).
// API: src/index.js. Ĉiu teksto de uzantoj iras en la paĝon nur per textContent.
(() => {
  "use strict";
  const sek = document.getElementById("komentoj");
  if (!sek) return;
  const afisxo = sek.dataset.afisxo;
  const MONATOJ = ["januaro", "februaro", "marto", "aprilo", "majo", "junio", "julio", "aŭgusto", "septembro",
                   "oktobro", "novembro", "decembro"];
  const MAKS = 2000;
  let stato = { mi: null, komentoj: [] };
  // Provreĝimo (KOMENTOJ = "provo"): la bloko videblas nur post ?provo en ĉi tiu retumilo; ?provo=ne forgesigas.
  const provo = new URLSearchParams(location.search).get("provo");
  try {
    if (provo === "ne") localStorage.removeItem("komentoj-provo");
    else if (provo !== null) localStorage.setItem("komentoj-provo", "1");
  } catch { /* sen localStorage */ }
  const provanto = () => { try { return localStorage.getItem("komentoj-provo") === "1"; } catch { return false; } };
  let mesagxo = location.hash === "#ensaluto-eraro" ? "La ensaluto ne sukcesis. Provu denove." : "";

  function el(etikedo, eco, ...idoj) {
    const e = document.createElement(etikedo);
    for (const [k, v] of Object.entries(eco || {})) {
      if (k === "klaso") e.className = v;
      else if (k === "teksto") e.textContent = v;
      else if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
      else if (v !== false && v != null) e.setAttribute(k, v === true ? "" : v);
    }
    for (const i of idoj) if (i != null) e.append(i);
    return e;
  }

  function dato(iso) {
    const d = new Date(iso);
    const h = String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0");
    return `${d.getDate()}-a de ${MONATOJ[d.getMonth()]} ${d.getFullYear()}, ${h}`;
  }

  async function api(metodo, vojo, korpo) {
    const r = await fetch(vojo, {
      method: metodo,
      credentials: "same-origin",
      headers: korpo ? { "Content-Type": "application/json" } : {},
      body: korpo ? JSON.stringify(korpo) : undefined,
    });
    let d = null;
    try { d = r.status === 204 ? null : await r.json(); } catch { d = null; }
    if (!r.ok) throw new Error((d && d.eraro) || `Eraro ${r.status}`);
    return d;
  }

  function komento(k) {
    const kapo = el("p", { klaso: "komento-kapo" },
      el("strong", { teksto: k.nomo }), " · ",
      el("time", { datetime: k.kreita, teksto: dato(k.kreita) }));
    if (k.forigebla) {
      kapo.append(" · ", el("button", { type: "button", klaso: "ligila", teksto: "Forigi", onclick: async (ev) => {
        const b = ev.currentTarget;
        if (b.dataset.certe !== "jes") { b.dataset.certe = "jes"; b.textContent = "Ĉu vere forigi?"; return; }
        try {
          await api("DELETE", `/api/komentoj/${k.id}`);
          stato.komentoj = stato.komentoj.filter((x) => x.id !== k.id);
        } catch (e) { mesagxo = e.message; }
        montri();
      } }));
    }
    return el("article", { klaso: "komento" + (k.mia ? " mia" : ""), id: `komento-${k.id}` },
      kapo, el("p", { klaso: "komento-teksto", teksto: k.teksto }));
  }

  function formularo() {
    const reveno = `/blogo/${afisxo}/`;
    if (!stato.mi) {
      return el("div", { klaso: "komento-ensaluto" },
        el("a", { klaso: "butono", href: `/api/auth/google?reveno=${encodeURIComponent(reveno)}`,
                  teksto: "Ensalutu per Google por komenti" }),
        el("p", { klaso: "muted" }, "Ni konservas nur la nomon, kiun vi elektas, kaj viajn komentojn — ne vian " +
           "retpoŝtadreson. ", el("a", { href: "/privateco/", teksto: "Privateco" })));
    }
    const kampo = el("textarea", { id: "komento-teksto", rows: 4, maxlength: MAKS, required: true,
                                   placeholder: "Via komento…", "aria-label": "Via komento" });
    const nombro = el("span", { klaso: "muted", "aria-live": "polite" });
    const sendi = el("button", { type: "submit", klaso: "butono", teksto: "Sendi" });
    kampo.addEventListener("input", () => {
      const n = [...kampo.value].length;
      nombro.textContent = n > MAKS - 200 ? `${n} / ${MAKS}` : "";
    });
    const f = el("form", { klaso: "komento-formo", onsubmit: async (ev) => {
      ev.preventDefault();
      if (!kampo.value.trim()) return;
      sendi.disabled = true;
      try {
        const d = await api("POST", "/api/komentoj", { afisxo, teksto: kampo.value });
        stato.komentoj.push(d.komento);
        mesagxo = "";
        montri();
        document.getElementById(`komento-${d.komento.id}`)?.scrollIntoView({ block: "nearest" });
      } catch (e) {
        mesagxo = e.message;
        sendi.disabled = false;
        montriMesagxon();
      }
    } }, kampo, el("div", { klaso: "komento-agoj" }, sendi, nombro));
    return el("div", null, f, konto());
  }

  function konto() {
    const linio = el("p", { klaso: "muted komento-konto" }, "Vi komentas kiel ", el("strong", { teksto: stato.mi.nomo }),
      " · ",
      el("button", { type: "button", klaso: "ligila", teksto: "ŝanĝi la nomon", onclick: () => {
        const kampo = el("input", { type: "text", maxlength: 40, value: stato.mi.nomo, "aria-label": "Nova nomo" });
        const konservi = el("button", { type: "submit", klaso: "butono", teksto: "Konservi" });
        linio.replaceWith(el("form", { klaso: "komento-nomo", onsubmit: async (ev) => {
          ev.preventDefault();
          try {
            const d = await api("PATCH", "/api/mi", { nomo: kampo.value });
            stato.mi = d.mi;
            for (const k of stato.komentoj) if (k.mia) k.nomo = d.mi.nomo;
            mesagxo = "";
          } catch (e) { mesagxo = e.message; }
          montri();
        } }, kampo, " ", konservi, " ",
          el("button", { type: "button", klaso: "ligila", teksto: "Nuligi", onclick: montri })));
        kampo.focus();
      } }),
      " · ",
      el("button", { type: "button", klaso: "ligila", teksto: "Elsaluti", onclick: async () => {
        try { await api("POST", "/api/elsaluti"); } catch (e) { mesagxo = e.message; }
        await sxargi();
      } }),
      " · ",
      el("button", { type: "button", klaso: "ligila", teksto: "Forigi mian konton", onclick: async (ev) => {
        const b = ev.currentTarget;
        if (b.dataset.certe !== "jes") {
          b.dataset.certe = "jes";
          b.textContent = "Ĉu vere? Ĉiuj viaj komentoj malaperos. Alklaku denove por forigi.";
          return;
        }
        try { await api("DELETE", "/api/mi"); mesagxo = "Via konto kaj ĉiuj viaj komentoj estas forigitaj."; }
        catch (e) { mesagxo = e.message; }
        await sxargi();
      } }));
    return linio;
  }

  function montriMesagxon() {
    const m = sek.querySelector(".komento-mesagxo");
    m.textContent = mesagxo;
    m.hidden = !mesagxo;
  }

  function montri() {
    const n = stato.komentoj.length;
    sek.querySelector("#komentoj-titolo").textContent = n ? `Komentoj (${n})` : "Komentoj";
    sek.querySelector(".komentoj-listo").replaceChildren(
      ...(n ? stato.komentoj.map(komento) : [el("p", { klaso: "muted", teksto: "Ankoraŭ neniu komento. Estu la unua!" })]));
    sek.querySelector(".komentoj-formo").replaceChildren(formularo());
    montriMesagxon();
  }

  async function sxargi() {
    let d;
    try { d = await api("GET", `/api/komentoj?afisxo=${encodeURIComponent(afisxo)}`); } catch { return; }
    if (!d || !d.sxaltita) return;
    if (d.provo && !provanto()) return;
    stato = { mi: d.mi, komentoj: d.komentoj };
    sek.hidden = false;
    montri();
    if (location.hash === "#komentoj" || location.hash === "#ensaluto-eraro") sek.scrollIntoView();
  }

  sxargi();
})();
