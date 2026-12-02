// La plej mallongaj partioj: alklako sur vico malfermas sub ĝi tabulon kun la fina pozicio.
// Datumoj: <script type="application/json" id="mallongaj-datumoj"> (faras tools/mallongaj_site.py)
// aŭ id="tcec-datumoj" (tools/tcec_site.py). Ligiloj: p.n — nia paĝo, p.x/p.xl — la tuta partio, p.w/p.wl — fonto.
(() => {
  'use strict';
  const D = JSON.parse((document.getElementById('mallongaj-datumoj') || document.getElementById('tcec-datumoj')).textContent);
  const PIECE = { K: 'king', Q: 'queen', R: 'rook', B: 'bishop', N: 'knight', P: 'pawn' };
  const defs = D.pieces.join('');
  const sq = (s) => [s.charCodeAt(0) - 97, s.charCodeAt(1) - 49];

  function svg(p) {
    const last = p.u ? [sq(p.u.slice(0, 2)), sq(p.u.slice(2, 4))] : [];
    let out = `<defs>${defs}</defs>`;
    for (let r = 0; r < 8; r++) {
      for (let f = 0; f < 8; f++) {
        const hl = last.some(([lf, lr]) => lf === f && lr === r);
        out += `<rect x="${f * 45}" y="${(7 - r) * 45}" width="45" height="45" class="${(f + r) % 2 ? 'sq-l' : 'sq-d'}${hl ? ' sq-h' : ''}"/>`;
      }
    }
    for (let i = 0; i < 8; i++) {
      out += `<text class="coord ${i % 2 ? 'on-l' : 'on-d'}" x="${i * 45 + 41}" y="${7 * 45 + 42}" text-anchor="end">${String.fromCharCode(97 + i)}</text>`;
      out += `<text class="coord ${i % 2 ? 'on-l' : 'on-d'}" x="3" y="${(7 - i) * 45 + 11}">${i + 1}</text>`;
    }
    p.f.split(' ')[0].split('/').forEach((row, ri) => {
      let f = 0;
      for (const ch of row) {
        if (/\d/.test(ch)) { f += Number(ch); continue; }
        const color = ch === ch.toUpperCase() ? 'white' : 'black';
        out += `<use href="#${color}-${PIECE[ch.toUpperCase()]}" transform="translate(${f * 45} ${ri * 45})"/>`;
        f++;
      }
    });
    return out;
  }

  const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  function close() {
    document.querySelectorAll('tr.pozicio').forEach((tr) => tr.remove());
    document.querySelectorAll('button.poz[aria-expanded="true"]').forEach((b) => b.setAttribute('aria-expanded', 'false'));
  }

  function toggle(btn) {
    const open = btn.getAttribute('aria-expanded') === 'true';
    close();
    if (open) return;
    const p = D[btn.dataset.g][Number(btn.dataset.i)];
    const row = btn.closest('tr');
    const tr = document.createElement('tr');
    tr.className = 'pozicio';
    const titolo = p.m ? `Fina pozicio post ${esc(p.l)} · ${p.r}` : `Komenca pozicio: ${p.l} · ${p.r}`;
    tr.innerHTML = `<td colspan="${row.children.length}"><div class="poz-kesto">`
      + `<svg class="tabulo" viewBox="0 0 360 360" role="img" aria-label="${titolo}">${svg(p)}</svg>`
      + `<div><p class="poz-tit">${titolo}</p>${p.m ? `<p class="poz-mv">${esc(p.m)}</p>` : ''}<p class="poz-lig">`
      + [p.n && `<a href="${p.n}">La partio kun niaj komentoj</a>`,
        p.x && `<a href="${p.x}">${p.xl || 'La tuta partio ĉe lichess.org'}</a>`,
        p.w && `<a href="${p.w}">${p.wl || 'La matĉo en Vikipedio'}</a>`].filter(Boolean).join(' · ')
      + `</p></div></div></td>`;
    row.after(tr);
    btn.setAttribute('aria-expanded', 'true');
  }

  function hash(btn) {   // #v0 … #v15, #n0, #n1 — rekta ligilo al pozicio
    const open = btn.getAttribute('aria-expanded') === 'true';
    history.replaceState(null, '', open ? `#${btn.dataset.g}${btn.dataset.i}` : location.pathname);
  }

  document.addEventListener('click', (e) => {
    const btn = e.target.closest('button.poz') || e.target.closest('tr.klak')?.querySelector('button.poz');
    if (!btn || e.target.closest('a')) return;
    toggle(btn);
    hash(btn);
  });

  // ---- ordigo: alklako sur la kapo de kolumno ----
  const KEY = {
    n: (td) => parseFloat(td.textContent) || 0,
    j: (td) => parseInt(td.textContent, 10) || 0,
    t: (td) => td.textContent.trim(),
  };
  document.querySelectorAll('table').forEach((table) => {
    const body = table.tBodies[0];
    [...body.rows].forEach((tr, i) => { tr.dataset.o = i; });
    table.querySelectorAll('button.ord').forEach((ord) => {
      ord.addEventListener('click', () => {
        close();
        history.replaceState(null, '', location.pathname);
        const th = ord.closest('th');
        const col = [...th.parentNode.children].indexOf(th);
        const dir = th.getAttribute('aria-sort') === 'ascending' ? -1 : 1;
        const key = KEY[ord.dataset.k];
        const rows = [...body.rows];
        rows.sort((a, b) => {
          const x = key(a.cells[col]);
          const y = key(b.cells[col]);
          const c = typeof x === 'string' ? x.localeCompare(y, 'eo') : x - y;
          return dir * c || a.dataset.o - b.dataset.o;
        });
        rows.forEach((tr) => body.appendChild(tr));
        th.parentNode.querySelectorAll('th').forEach((h) => h.removeAttribute('aria-sort'));
        th.setAttribute('aria-sort', dir === 1 ? 'ascending' : 'descending');
      });
    });
  });

  const m = location.hash.match(/^#([vn])(\d+)$/);
  const b = m && document.querySelector(`button.poz[data-g="${m[1]}"][data-i="${m[2]}"]`);
  if (b) { toggle(b); b.scrollIntoView({ block: 'start' }); }
})();
