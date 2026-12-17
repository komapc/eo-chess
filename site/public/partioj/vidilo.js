// Montrilo de komentita partio: tabulo, movoj kun variantoj, komentoj kaj horloĝoj.
// Datumoj: <script type="application/json" id="partio-datumoj"> (faras tools/partioj_site.py).
// Hejmpaĝo: window.Vidilo(D, { hash: false }) kun D el /partioj/N/datumoj.json; redonas funkcion por malmunti.
(() => {
  'use strict';
  const $ = (id) => document.getElementById(id);
  const PIECE = { K: 'king', Q: 'queen', R: 'rook', B: 'bishop', N: 'knight', P: 'pawn' };

  function mount(D, opts = {}) {
    const hash = opts.hash !== false;
    const N = D.nodes;
    const ac = new AbortController();
    const on = (el, ev, fn) => el.addEventListener(ev, fn, { signal: ac.signal });
    let cur = 0;
    let flip = false;
    $('vt').classList.remove('flip', 'dim');
    if ($('nw') && D.w) { $('nw').textContent = D.w; $('nb').textContent = D.b; }

    // ---- tabulo ----
    const svgNS = 'http://www.w3.org/2000/svg';
    const board = $('tabulo');
    const defs = D.pieces.join('');

    function sq(name) { return { f: name.charCodeAt(0) - 97, r: name.charCodeAt(1) - 49 }; }
    function xy(f, r) { return flip ? [(7 - f) * 45, r * 45] : [f * 45, (7 - r) * 45]; }

    function drawBoard(node) {
      const rows = node.f.split(' ')[0].split('/');
      const last = node.u ? [sq(node.u.slice(0, 2)), sq(node.u.slice(2, 4))] : [];
      let out = `<defs>${defs}</defs>`;
      for (let r = 0; r < 8; r++) {
        for (let f = 0; f < 8; f++) {
          const [x, y] = xy(f, r);
          const light = (f + r) % 2 === 1;
          const hl = last.some((s) => s.f === f && s.r === r);
          out += `<rect x="${x}" y="${y}" width="45" height="45" class="${light ? 'sq-l' : 'sq-d'}${hl ? ' sq-h' : ''}"/>`;
        }
      }
      for (let i = 0; i < 8; i++) {
        const [fx, fy] = xy(i, 0);
        out += `<text class="coord ${(i % 2) ? 'on-l' : 'on-d'}" x="${fx + 41}" y="${fy + 42}" text-anchor="end">${String.fromCharCode(97 + i)}</text>`;
        const [rx, ry] = xy(0, i);
        out += `<text class="coord ${(i % 2) ? 'on-l' : 'on-d'}" x="${rx + 3}" y="${ry + 11}">${i + 1}</text>`;
      }
      rows.forEach((row, ri) => {
        let f = 0;
        for (const ch of row) {
          if (/\d/.test(ch)) { f += Number(ch); continue; }
          const white = ch === ch.toUpperCase();
          const [x, y] = xy(f, 7 - ri);
          out += `<use href="#${white ? 'white' : 'black'}-${PIECE[ch.toUpperCase()]}" transform="translate(${x} ${y})"/>`;
          f++;
        }
      });
      board.innerHTML = out;
      board.setAttribute('aria-label', node.p < 0 ? 'Komenca pozicio' : `Pozicio post ${label(node)}`);
    }

    // ---- movoj ----
    function label(n) { return `${n.n}${n.w ? '.' : '…'} ${n.s}${n.g}`; }

    function hms(s) {
      if (s == null) return '–';
      const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), x = s % 60;
      return (h ? `${h}:${String(m).padStart(2, '0')}` : `${m}`) + `:${String(x).padStart(2, '0')}`;
    }

    function moveBtn(i, withNum) {
      const n = N[i];
      const num = n.w ? `${n.n}. ` : (withNum ? `${n.n}… ` : '');
      return `<button type="button" class="mv${n.m ? ' main' : ''}" data-i="${i}">${num}${n.s}${n.g}</button>`;
    }

    // linio ekde nodo i; post komento aŭ varianto denove montru la numeron
    function line(i, inVar) {
      let html = '';
      let needNum = true;
      let parent = N[i].p;
      let idx = i;
      while (idx != null) {
        const n = N[idx];
        html += moveBtn(idx, needNum) + ' ';
        needNum = false;
        if (n.c) {
          html += inVar ? `<span class="km">${kom(n)}</span> ` : `</p><p class="km">${kom(n)}</p><p class="mvl">`;
          needNum = true;
        }
        const sibs = N[parent].k.slice(1);
        if (N[parent].k[0] === idx && sibs.length) {
          for (const v of sibs) html += inVar ? `<span class="var">(${line(v, true)})</span> ` : `</p><div class="var">${line(v, true)}</div><p class="mvl">`;
          needNum = true;
        }
        parent = idx;
        idx = n.k.length ? n.k[0] : null;
      }
      return html.trim();
    }

    function esc(s) { return s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])); }

    // komento kun ligiloj al la glosaro: n.l = [[komenco, fino, id], …], D.glosaro = {id: traduko}
    function kom(n) {
      const c = n.c || '';
      let out = '';
      let p = 0;
      for (const [a, b, id] of n.l || []) {
        out += `${esc(c.slice(p, a))}<a class="glos" href="/glosaro/#${id}" title="${esc(D.glosaro[id])}">${esc(c.slice(a, b))}</a>`;
        p = b;
      }
      return out + esc(c.slice(p));
    }

    function renderMoves() {
      const root = N[0];
      let html = '';
      if (root.c) html += `<p class="km">${kom(root)}</p>`;
      html += `<p class="mvl">${line(root.k[0], false)}</p>`;
      html += `<p class="res">${esc(D.result)}</p>`;
      const box = $('movoj');
      box.innerHTML = html.replace(/<p class="mvl">\s*<\/p>/g, '');
      on(box, 'click', (e) => {
        const b = e.target.closest('button.mv');
        if (b) go(Number(b.dataset.i), true);
      });
    }

    // ---- stato ----
    function go(i, scroll) {
      cur = Math.max(0, Math.min(N.length - 1, i));
      const n = N[cur];
      drawBoard(n);
      $('komento').innerHTML = kom(n);
      $('nuna').textContent = cur === 0 ? 'Komenca pozicio' : label(n) + (n.m ? '' : ' (varianto)');
      $('hw').textContent = hms(n.wc);
      $('hb').textContent = hms(n.bc);
      $('vt').classList.toggle('dim', !n.m && cur !== 0);
      $('pensis').textContent = n.t != null ? `Pripensado: ${hms(n.t)}` : '';
      document.querySelectorAll('#movoj .mv.on').forEach((b) => b.classList.remove('on'));
      const btn = document.querySelector(`#movoj .mv[data-i="${cur}"]`);
      if (btn) {
        btn.classList.add('on');
        // rulumi nur la liston (ne la paĝon: sur poŝtelefono la tabulo restu videbla)
        const box = $('movoj');
        if (scroll !== 'none' && box.scrollHeight > box.clientHeight) {
          const top = btn.offsetTop - box.offsetTop;
          if (top < box.scrollTop + 20 || top > box.scrollTop + box.clientHeight - 40) box.scrollTop = top - box.clientHeight / 3;
        }
      }
      if (hash) history.replaceState(null, '', cur ? `#${cur}` : location.pathname + location.search);
    }

    const next = () => { if (N[cur].k.length) go(N[cur].k[0], true); };
    const prev = () => { if (N[cur].p >= 0) go(N[cur].p, true); };
    const first = () => go(0, true);
    const lastOf = () => { let i = cur; while (N[i].k.length) i = N[i].k[0]; go(i, true); };

    on($('b-komenco'), 'click', first);
    on($('b-antaua'), 'click', prev);
    on($('b-sekva'), 'click', next);
    on($('b-fino'), 'click', lastOf);
    on($('b-turni'), 'click', () => { flip = !flip; $('vt').classList.toggle('flip', flip); drawBoard(N[cur]); });
    // hejmpaĝo: nur sagoj (Home/End restu por rulumi la paĝon)
    const KEYS = hash ? { ArrowRight: next, ArrowLeft: prev, Home: first, End: lastOf } : { ArrowRight: next, ArrowLeft: prev };
    on(document, 'keydown', (e) => {
      if (e.altKey || e.ctrlKey || e.metaKey || /input|textarea|select/i.test(e.target.tagName)) return;
      const k = KEYS[e.key];
      if (k) { e.preventDefault(); k(); }
    });

    renderMoves();
    const h = hash ? Number(location.hash.slice(1)) : 0;
    go(Number.isInteger(h) && h > 0 && h < N.length ? h : 0, true);
    return () => ac.abort();
  }

  window.Vidilo = mount;
  const el = $('partio-datumoj');
  if (el) mount(JSON.parse(el.textContent));
})();
