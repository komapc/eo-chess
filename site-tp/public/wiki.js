'use strict';
// Antaŭrigardo de Vikipedio-artikoloj ĉe musumo aŭ fokuso (kiel Page Previews en Vikipedio mem).
// Sama dosiero en site/public kaj site-tp/public. Datumoj: REST API /page/summary (CORS *).
// Nur por aparatoj kun musumo; en telefono la ligilo simple malfermiĝas.
(() => {
  if (!matchMedia('(hover: hover) and (pointer: fine)').matches) return;
  const SEL = 'a[href*=".wikipedia.org/wiki/"]';
  const cache = new Map(); // url -> Promise<summary|null>
  let card = null, cur = null, showT = 0, hideT = 0;

  const css = document.createElement('style');
  css.textContent = `
.wp-card{position:absolute;z-index:50;width:min(340px,calc(100vw - 16px));box-sizing:border-box;
 padding:12px 14px;background:var(--panel,#1b241f);color:var(--text,#f0f4f1);border:1px solid var(--line,#2b3832);
 border-radius:10px;box-shadow:0 8px 28px rgba(0,0,0,.45);font-size:14px;line-height:1.45;pointer-events:none}
.wp-card img{float:right;max-width:96px;max-height:96px;margin:2px 0 6px 12px;border-radius:4px;background:#fff}
.wp-card b{display:block;margin-bottom:4px;font-size:15px}
.wp-card p{margin:0}
.wp-card small{display:block;clear:both;margin-top:8px;color:var(--muted,#a0b0a7)}`;
  document.head.append(css);

  function load(a) {
    const u = new URL(a.href);
    const title = u.pathname.slice('/wiki/'.length);
    const api = `https://${u.host}/api/rest_v1/page/summary/${encodeURIComponent(decodeURIComponent(title))}`;
    if (!cache.has(api)) {
      cache.set(api, fetch(api).then((r) => (r.ok ? r.json() : null))
        .then((d) => (d && d.type === 'standard' && d.extract ? d : null)).catch(() => null));
    }
    return cache.get(api);
  }

  function cut(s, n) {
    if (s.length <= n) return s;
    const i = s.lastIndexOf(' ', n);
    return s.slice(0, i > n * 0.6 ? i : n) + '…';
  }

  function show(a, d) {
    hide();
    card = document.createElement('div');
    card.className = 'wp-card';
    card.id = 'wp-card';
    card.setAttribute('role', 'tooltip');
    if (d.thumbnail && d.thumbnail.source) {
      const img = document.createElement('img');
      img.src = d.thumbnail.source; img.alt = ''; img.decoding = 'async';
      card.append(img);
    }
    const b = document.createElement('b');
    b.textContent = (d.titles && d.titles.normalized) || d.title;
    const p = document.createElement('p');
    p.textContent = cut(d.extract, 360);
    const s = document.createElement('small');
    s.textContent = new URL(a.href).host;
    card.append(b, p, s);
    document.body.append(card);
    a.setAttribute('aria-describedby', 'wp-card');
    cur = a;
    place(a);
  }

  function place(a) {
    const r = a.getBoundingClientRect();
    const w = card.offsetWidth, h = card.offsetHeight;
    const left = Math.max(8, Math.min(r.left, innerWidth - w - 8));
    const below = r.bottom + 8 + h <= innerHeight || r.top - 8 - h < 0;
    card.style.left = `${left + scrollX}px`;
    card.style.top = `${(below ? r.bottom + 8 : r.top - 8 - h) + scrollY}px`;
  }

  function hide() {
    clearTimeout(hideT);
    if (card) card.remove();
    if (cur) cur.removeAttribute('aria-describedby');
    card = null; cur = null;
  }

  function enter(e) {
    const a = e.target.closest && e.target.closest(SEL);
    if (!a) return;
    if (a === cur) { clearTimeout(hideT); return; }
    clearTimeout(showT);
    showT = setTimeout(() => {
      load(a).then((d) => {
        if (d && (a.matches(':hover') || a === document.activeElement)) show(a, d);
      });
    }, 350);
  }

  function leave(e) {
    const a = e.target.closest && e.target.closest(SEL);
    if (!a) return;
    clearTimeout(showT);
    if (a === cur) hideT = setTimeout(hide, 150);
  }

  document.addEventListener('mouseover', enter);
  document.addEventListener('mouseout', leave);
  document.addEventListener('focusin', enter);
  document.addEventListener('focusout', leave);
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') hide(); });
  addEventListener('scroll', () => { if (cur) place(cur); }, { passive: true });
})();
