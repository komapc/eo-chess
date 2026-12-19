// Enigmoj en la blogo: <figure class="diagramo enigmo" data-enigmo="…"> kun la statika diagramo-N.svg iĝas tabulo,
// sur kiu la leganto mem movas (alklako-alklako aŭ tirado). Sen ŝaka logiko: tools/blogo_site.py antaŭkalkulas
// la solvon (UCI + FEN post ĉiu movo) kaj la laŭleĝajn movojn de la solvanto. Datumoj:
//   { f: komenca FEN (nur pecoj), k: 'w'|'b' (kiu movas), p: [{ u: uci, f: FEN poste, l?: [laŭleĝaj], a?: [alternativoj] }] }
// La SVG estas la sama dosiero kiel la bildo: kadro, koordinatoj kaj turnita tabulo («nigre») venas senpage.
// En la respondo la movoj estas <span class="movo" data-f data-m data-n> (tools/blogo_site.py): alklako montras
// la pozicion post la movo sur la tabulo.
(() => {
  'use strict';
  const NS = 'http://www.w3.org/2000/svg';
  const NOMO = { k: 'king', q: 'queen', r: 'rook', b: 'bishop', n: 'knight', p: 'pawn' };
  const T = {
    komenco: (fl) => `Movu por ${fl}: alklaku pecon, poste la kampon.`,
    ne: 'Ne tiu movo. Provu denove!',
    plu: 'Ĝuste! Kaj nun?',
    solvita: 'Ĝuste! Vi trovis la solvon.',
    montrita: 'Jen la solvo.',
    post: (m) => `Post ${m}`,
    rekomenci: 'Rekomenci',
    tabulo: 'Ŝaktabulo por solvi la pozicion',
  };

  function legiFen(fen) {
    const b = {};
    fen.split('/').forEach((vico, i) => {
      let f = 0;
      for (const c of vico) {
        if (/\d/.test(c)) { f += Number(c); continue; }
        b[String.fromCharCode(97 + f) + (8 - i)] = c;
        f++;
      }
    });
    return b;
  }

  async function munti(fig, n) {
    const D = JSON.parse(fig.dataset.enigmo);
    const img = fig.querySelector('img');
    if (!img) return;
    let teksto;
    try {
      const r = await fetch(img.src);
      if (!r.ok) return;
      teksto = await r.text();
    } catch { return; }
    const pre = `e${n}-`;      // unikaj id-oj: du enigmoj sur unu paĝo ne dividu <defs>
    teksto = teksto.replace(/id="(white|black)-/g, `id="${pre}$1-`);
    const svg = new DOMParser().parseFromString(teksto, 'image/svg+xml').documentElement;
    if (svg.nodeName !== 'svg') return;
    svg.removeAttribute('width');
    svg.removeAttribute('height');
    svg.querySelector('desc')?.remove();
    svg.setAttribute('role', 'img');
    svg.setAttribute('aria-label', `${T.tabulo}. ${img.alt}`);
    svg.querySelectorAll('use, line, polygon, marker').forEach((el) => el.remove());   // pecoj kaj sagoj: ni desegnas mem

    // kampo → [x, y] el la <rect class="square … e4">; tio respektas ankaŭ la turnitan tabulon
    const xy = {};
    let lasta;
    svg.querySelectorAll('rect.square').forEach((r) => {
      const k2 = [...r.classList].find((c) => /^[a-h][1-8]$/.test(c));
      xy[k2] = [Number(r.getAttribute('x')), Number(r.getAttribute('y'))];
      lasta = r;
    });
    if (Object.keys(xy).length !== 64) return;
    const tavolo = (kl) => {
      const g = document.createElementNS(NS, 'g');
      g.setAttribute('class', kl);
      return g;
    };
    const gHelo = tavolo('e-helo');
    const gPecoj = tavolo('e-pecoj');
    const gCeloj = tavolo('e-celoj');
    lasta.after(gHelo, gPecoj, gCeloj);

    const stato = document.createElement('p');
    stato.className = 'enigmo-stato';
    stato.setAttribute('role', 'status');
    const butono = document.createElement('button');
    butono.type = 'button';
    butono.textContent = T.rekomenci;
    butono.hidden = true;
    const regiloj = document.createElement('div');
    regiloj.className = 'enigmo-regiloj';
    regiloj.append(stato, butono);
    img.replaceWith(svg);
    svg.after(regiloj);
    fig.classList.add('viva');

    // la respondo: la sekva <details> post la figuro, antaŭ la sekva titolo aŭ enigmo
    let respondo = null;
    for (let el = fig.nextElementSibling; el; el = el.nextElementSibling) {
      if (el.tagName === 'DETAILS') { respondo = el; break; }
      if (/^H[1-6]$/.test(el.tagName) || el.classList.contains('enigmo')) break;
    }

    const mia = D.k;              // la koloro de la solvanto
    const flanko = mia === 'w' ? 'blanko' : 'nigro';
    let k = 0;                    // kiom da movoj el D.p jam faritaj
    let fino = null;              // null | 'solvita' | 'montrita'
    let elektita = null;
    let lastaMovo = null;
    let erara = null;
    let tempilo = 0;
    let tiro = null;
    let aktiva = null;            // la alklakita movo en la respondo

    const fen = () => (k === 0 ? D.f : D.p[k - 1].f);
    const miaVico = () => !fino && k % 2 === 0 && k < D.p.length;
    const estasMia = (c) => c && (c === c.toUpperCase() ? 'w' : 'b') === mia;
    const legalaj = () => (miaVico() ? D.p[k].l || [] : []);

    function rect(k2, kl) {
      const r = document.createElementNS(NS, 'rect');
      const [x, y] = xy[k2];
      r.setAttribute('x', x); r.setAttribute('y', y);
      r.setAttribute('width', 45); r.setAttribute('height', 45);
      r.setAttribute('class', kl);
      return r;
    }

    function desegni(pozicio) {
      const b = pozicio || legiFen(fen());
      gHelo.replaceChildren();
      gPecoj.replaceChildren();
      gCeloj.replaceChildren();
      if (lastaMovo) lastaMovo.forEach((k2) => gHelo.append(rect(k2, 'e-lasta')));
      if (erara) erara.forEach((k2) => gHelo.append(rect(k2, 'e-erara')));
      if (elektita) gHelo.append(rect(elektita, 'e-elektita'));
      for (const [k2, c] of Object.entries(b)) {
        const u = document.createElementNS(NS, 'use');
        const id = `#${pre}${c === c.toUpperCase() ? 'white' : 'black'}-${NOMO[c.toLowerCase()]}`;
        u.setAttribute('href', id);
        const [x, y] = xy[k2];
        u.setAttribute('transform', `translate(${x}, ${y})`);
        u.dataset.k = k2;
        if (miaVico() && estasMia(c)) u.classList.add('mia');
        gPecoj.append(u);
      }
      if (elektita) {
        for (const m of legalaj()) {
          if (m.slice(0, 2) !== elektita) continue;
          const [x, y] = xy[m.slice(2, 4)];
          const c = document.createElementNS(NS, 'circle');
          c.setAttribute('cx', x + 22.5); c.setAttribute('cy', y + 22.5);
          c.setAttribute('r', b[m.slice(2, 4)] ? 20 : 7);
          c.setAttribute('class', b[m.slice(2, 4)] ? 'e-preno' : 'e-celo');
          gCeloj.append(c);
        }
      }
      svg.classList.toggle('e-ludebla', miaVico());
    }

    function diri(t, kl) {
      stato.textContent = t;
      fig.classList.remove('e-ok', 'e-ne');
      if (kl) fig.classList.add(kl);
    }

    function komenci() {
      clearTimeout(tempilo);
      k = 0; fino = null; elektita = null; lastaMovo = null; erara = null;
      aktiva?.classList.remove('on'); aktiva = null;
      butono.hidden = true;
      diri(T.komenco(flanko));
      desegni();
    }

    function respondi() {      // la movo de la kontraŭulo, poste denove la solvanto
      tempilo = setTimeout(() => {
        const u = D.p[k].u;
        k++;
        lastaMovo = [u.slice(0, 2), u.slice(2, 4)];
        desegni();
      }, 450);
    }

    function provi(de, al) {
      clearTimeout(tempilo);       // la malĝusta movo antaŭe ne redesegnu la tabulon poste
      erara = null;
      const m = legalaj().filter((x) => x.slice(0, 4) === de + al);
      elektita = null;
      if (!m.length) { desegni(); return; }                   // nelaŭleĝa: nenio okazas
      const p = D.p[k];
      const bonaj = [p.u, ...(p.a || [])];
      butono.hidden = false;
      if (bonaj.some((x) => x.slice(0, 4) === de + al)) {
        const antauxe = fen();
        const cxefa = p.u.slice(0, 4) === de + al;
        erara = null;
        lastaMovo = [de, al];
        k++;
        if (k >= D.p.length) {      // alternativoj estas nur ĉe la lasta movo (tools/blogo_site.py)
          fino = 'solvita';
          diri(T.solvita, 'e-ok');
          if (cxefa) desegni();
          else { const b = legiFen(antauxe); b[al] = b[de]; delete b[de]; desegni(b); }
          if (respondo && !respondo.open) respondo.open = true;
          return;
        }
        diri(T.plu, 'e-ok');
        desegni();
        respondi();
        return;
      }
      // malĝusta sed laŭleĝa movo: montru ĝin dum momento, poste reen
      const b = legiFen(fen());
      b[al] = b[de]; delete b[de];
      erara = [de, al];
      diri(T.ne, 'e-ne');
      desegni(b);
      clearTimeout(tempilo);
      tempilo = setTimeout(() => { erara = null; desegni(); }, 700);
    }

    function montri() {          // la leganto malfermis la respondon sen solvi: ludu la solvon sur la tabulo
      clearTimeout(tempilo);
      elektita = null; erara = null;
      fino = 'montrita';
      butono.hidden = false;
      diri(T.montrita);
      const pasxo = () => {
        if (k >= D.p.length) return;
        const u = D.p[k].u;
        k++;
        lastaMovo = [u.slice(0, 2), u.slice(2, 4)];
        desegni();
        tempilo = setTimeout(pasxo, 800);
      };
      desegni();
      tempilo = setTimeout(pasxo, 300);
    }

    function kampo(ev) {         // la kampo sub la montrilo, aŭ null (ekster la tabulo)
      const m = svg.getScreenCTM();
      if (!m) return null;
      const p = new DOMPoint(ev.clientX, ev.clientY).matrixTransform(m.inverse());
      for (const [k2, [kx, ky]] of Object.entries(xy)) {
        if (p.x >= kx && p.x < kx + 45 && p.y >= ky && p.y < ky + 45) return k2;
      }
      return null;
    }

    svg.addEventListener('pointerdown', (ev) => {
      if (!miaVico() || ev.button > 0) return;
      const k2 = kampo(ev);
      if (!k2) return;
      const b = legiFen(fen());
      if (elektita && elektita !== k2 && legalaj().some((x) => x.slice(0, 4) === elektita + k2)) {
        provi(elektita, k2);
        return;
      }
      if (estasMia(b[k2]) && legalaj().some((x) => x.slice(0, 2) === k2)) {
        elektita = elektita === k2 && !tiro ? null : k2;
        erara = null;
        desegni();
        const u = gPecoj.querySelector(`use[data-k="${k2}"]`);
        if (u && elektita) {
          tiro = { de: k2, u, x0: ev.clientX, y0: ev.clientY, movis: false, id: ev.pointerId };
          svg.setPointerCapture(ev.pointerId);
          ev.preventDefault();
        }
      } else if (elektita) {
        elektita = null;
        desegni();
      }
    });
    svg.addEventListener('pointermove', (ev) => {
      if (!tiro || ev.pointerId !== tiro.id) return;
      if (!tiro.movis && Math.hypot(ev.clientX - tiro.x0, ev.clientY - tiro.y0) < 4) return;
      tiro.movis = true;
      const m = svg.getScreenCTM();
      if (!m) return;
      const p = new DOMPoint(ev.clientX, ev.clientY).matrixTransform(m.inverse());
      tiro.u.setAttribute('transform', `translate(${p.x - 22.5}, ${p.y - 22.5})`);
      gPecoj.append(tiro.u);       // super la aliaj pecoj
    });
    const lasi = (ev) => {
      if (!tiro || ev.pointerId !== tiro.id) return;
      const t = tiro;
      tiro = null;
      if (!t.movis) return;        // simpla alklako: la peco restas elektita
      const al = ev.type === 'pointerup' ? kampo(ev) : null;
      if (al && al !== t.de) provi(t.de, al);
      else { elektita = null; desegni(); }
    };
    svg.addEventListener('pointerup', lasi);
    svg.addEventListener('pointercancel', lasi);
    function vidi(sp) {          // alklako sur movo en la respondo: ĝia pozicio sur la tabulo
      clearTimeout(tempilo);       // ankaŭ haltigas la aŭtomatan ludadon de montri()
      tiro = null; elektita = null; erara = null;
      if (!fino) fino = 'montrita';
      butono.hidden = false;
      aktiva?.classList.remove('on');
      aktiva = sp; sp.classList.add('on');
      lastaMovo = [sp.dataset.m.slice(0, 2), sp.dataset.m.slice(2, 4)];
      diri(T.post(sp.dataset.n));
      desegni(legiFen(sp.dataset.f));
      const r = svg.getBoundingClientRect();
      if (r.top < 0 || r.bottom > innerHeight) svg.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    }

    butono.addEventListener('click', komenci);
    respondo?.querySelectorAll('span.movo[data-f][data-m]').forEach((sp) => {
      sp.classList.add('mv');
      sp.setAttribute('role', 'button');
      sp.tabIndex = 0;
      sp.addEventListener('click', () => vidi(sp));
      sp.addEventListener('keydown', (ev) => {
        if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); vidi(sp); }
      });
    });
    if (respondo) {
      respondo.addEventListener('toggle', () => {
        if (respondo.open && !fino) montri();
      });
    }
    komenci();
  }

  document.querySelectorAll('figure.enigmo[data-enigmo]').forEach((fig, i) => { munti(fig, i + 1); });
})();
