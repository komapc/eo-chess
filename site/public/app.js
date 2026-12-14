'use strict';
// Poentaro, kalendaro kaj tabulo el la publika API de Lichess (sen propra servilo).
// Testo kun finita matĉo: ?tour=n3yHJI5Y (mondĉampioneco 2024).
(() => {
  const API = 'https://lichess.org/api/broadcast/';
  const DEFAULT_TOUR = 'qfkdt8mn';
  const q = new URLSearchParams(location.search);
  const TOUR = /^[A-Za-z0-9]{8}$/.test(q.get('tour') || '') ? q.get('tour') : DEFAULT_TOUR;
  const IS_DEFAULT = TOUR === DEFAULT_TOUR;
  // La matĉo 2026 finiĝis: ĝiaj datumoj estas kopio el Lichess (/partioj/elsendo.*), sen petoj al Lichess.
  const SRC = IS_DEFAULT ? { info: '/partioj/elsendo.json', pgn: '/partioj/elsendo.pgn' }
    : { info: API + TOUR, pgn: `${API}${TOUR}.pgn` };
  const WIN = 7.5;
  const GENEVA = 'Europe/Zurich';

  // Per FIDE-identigilo, ne per nomo: la fontoj skribas la nomojn malsame.
  const KNOWN = {
    '46616543': { short: 'Gukeŝ', match: 'gukesh', land: 'Barato' },
    '14205483': { short: 'Sindarov', land: 'Uzbekio' },
    '8603677': { short: 'Ding Liren', land: 'Ĉinio' },
  };
  const DEFAULT_ORDER = ['46616543', '14205483'];

  const WD = ['dimanĉo', 'lundo', 'mardo', 'merkredo', 'ĵaŭdo', 'vendredo', 'sabato'];
  const WD_SHORT = ['di', 'lu', 'ma', 'me', 'ĵa', 've', 'sa'];
  const MONTHS = ['januaro', 'februaro', 'marto', 'aprilo', 'majo', 'junio', 'julio',
    'aŭgusto', 'septembro', 'oktobro', 'novembro', 'decembro'];
  const EN_WD = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];

  const $ = (id) => document.getElementById(id);
  let model = null;
  let userPicked = false;
  let selected = null; // { roundId, gameId }
  let KOM = null;      // numeroj de komentitaj partioj (/partioj/listo.json)
  let VID = {};        // partio → YouTube-id de la video-analizo (/partioj/videoj.json)
  let unmount = null;  // vidilo.js: komentita partio anstataŭ la tabulo de Lichess
  let seq = 0;
  let timer = 0;
  let lastFetch = 0;

  // ---------- tempo ----------
  const fmtCache = {};
  function parts(ms, tz) {
    const key = tz || '';
    fmtCache[key] = fmtCache[key] || new Intl.DateTimeFormat('en-US', {
      timeZone: tz, year: 'numeric', month: 'numeric', day: 'numeric',
      hour: '2-digit', minute: '2-digit', hourCycle: 'h23', weekday: 'short',
    });
    const o = {};
    for (const p of fmtCache[key].formatToParts(ms)) o[p.type] = p.value;
    return { y: +o.year, m: +o.month, d: +o.day, hm: `${o.hour}:${o.minute}`, wd: EN_WD.indexOf(o.weekday) };
  }
  const dayNo = (p) => Date.UTC(p.y, p.m - 1, p.d) / 864e5;
  const pad = (n) => String(n).padStart(2, '0');
  const shortDate = (p) => `${WD_SHORT[p.wd]} ${p.d}.${pad(p.m)}`;
  const longDateAcc = (p) => `${WD[p.wd]}n, la ${p.d}-an de ${MONTHS[p.m - 1]}`;
  const pl = (n, word) => word + (n === 1 ? '' : 'j');

  function whenText(ms) {
    const local = parts(ms), gva = parts(ms, GENEVA);
    let s = `${longDateAcc(local)}, je ${local.hm}`;
    if (local.hm !== gva.hm || dayNo(local) !== dayNo(gva)) s += ` laŭ via horo (${gva.hm} en Ĝenevo)`;
    return s;
  }

  // ---------- datumoj ----------
  async function get(url, accept) {
    const r = await fetch(url, { headers: { Accept: accept } });
    if (r.status === 429) { const e = new Error('429'); e.rate = true; throw e; }
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    return accept.includes('json') ? r.json() : r.text();
  }

  function parsePgn(text) {
    const games = [];
    for (const chunk of text.split(/\n\s*\n(?=\[Event )/)) {
      const h = {};
      for (const m of chunk.matchAll(/^\[(\w+) "((?:[^"\\]|\\.)*)"\]\s*$/gm)) h[m[1]] = m[2];
      if (!h.Event) continue;
      const url = h.GameURL || h.Site || '';
      const m = url.match(/\/broadcast\/[^/]+\/[^/]+\/([A-Za-z0-9]{8})\/([A-Za-z0-9]{8})/);
      games.push({
        roundId: m ? m[1] : null,
        gameId: m ? m[2] : null,
        white: h.White || '',
        black: h.Black || '',
        wId: h.WhiteFideId || h.White || '',
        bId: h.BlackFideId || h.Black || '',
        result: normResult(h.Result),
      });
    }
    return games;
  }

  function normResult(r) {
    if (r === '1-0' || r === '0-1') return r;
    if (r === '1/2-1/2' || r === '½-½') return 'draw';
    return '*';
  }

  function shortName(id, pgnName) {
    if (KNOWN[id]) return KNOWN[id].short;
    const low = (pgnName || '').toLowerCase();
    const k = Object.values(KNOWN).find((x) => low.includes((x.match || x.short).toLowerCase().split(' ')[0]));
    return k ? k.short : (pgnName || '').split(',')[0].trim();
  }

  function build(tour, rounds, games) {
    const byRound = new Map();
    for (const g of games) {
      if (!g.roundId) continue;
      const cur = byRound.get(g.roundId);
      if (!cur || (!cur.white && g.white)) byRound.set(g.roundId, g);
    }
    const now = Date.now();

    let ids = IS_DEFAULT ? DEFAULT_ORDER.slice() : [];
    const names = {};
    for (const g of games) {
      for (const [id, n] of [[g.wId, g.white], [g.bId, g.black]]) {
        if (!id) continue;
        if (!ids.includes(id) && ids.length < 2) ids.push(id);
        if (!names[id]) names[id] = shortName(id, n);
      }
    }
    for (const id of ids) names[id] = names[id] || shortName(id, '');

    // Ludanto -> loko 0/1: unue per FIDE-identigilo, poste per familia nomo.
    const slotOf = (id, name) => {
      const i = ids.indexOf(id);
      if (i >= 0) return i;
      const low = (name || '').toLowerCase();
      return ids.findIndex((x) => KNOWN[x] && low.includes(KNOWN[x].short.toLowerCase().split(' ')[0]));
    };
    const score = Object.fromEntries(ids.map((id) => [id, 0]));
    let decidedAt = null, winner = null, scoreOk = true, classicalNo = 0;
    const rows = rounds.map((r) => {
      const g = byRound.get(r.id) || null;
      const tb = /tie|rapid|blitz|armag/i.test(r.name);
      const num = tb ? null : +((r.name.match(/(\d+)/) || [])[1] || classicalNo + 1);
      if (num) classicalNo = num;
      const res = g ? g.result : '*';
      // Partio estas „nun" de sia komenco ĝis rezulto, sed ne pli ol 9 horojn, kaj ne post la decido.
      const started = r.startsAt && r.startsAt <= now;
      const live = !winner && res === '*' && !r.finished
        && (r.ongoing === true || (started && now - r.startsAt < 9 * 36e5));
      const row = { r, g, num, res, live, off: false };
      if (num && !winner && g && res !== '*') {
        const w = slotOf(g.wId, g.white), b = slotOf(g.bId, g.black);
        if (w < 0 || b < 0 || w === b) scoreOk = false;
        else if (res === '1-0') score[ids[w]] += 1;
        else if (res === '0-1') score[ids[b]] += 1;
        else { score[ids[w]] += 0.5; score[ids[b]] += 0.5; }
        const won = ids.find((id) => score[id] >= WIN);
        if (won && scoreOk) { winner = won; decidedAt = num; }
      } else if (num && winner && res === '*') {
        row.off = true; // ne plu necesa
      }
      return row;
    });

    const classical = rows.filter((x) => x.num);
    const allPlayed = classical.length >= 14 && classical.every((x) => x.res !== '*');
    const next = rows.find((x) => !x.off && x.res === '*' && !x.live && x.r.startsAt && x.r.startsAt > now);
    // ĝis la unua partio komenciĝas, la paĝo montras nur la kalendaron, sen tabulo kaj rezultoj
    const started = rows.some((x) => x.res !== '*' || x.live || x.r.finished || (x.r.startsAt && x.r.startsAt <= now));
    return { tour, rows, ids, names, score, scoreOk, winner, decidedAt, allPlayed, next, started, live: rows.find((x) => x.live) || null };
  }

  // ---------- montrado ----------
  const fmtScore = (n) => (n % 1 ? `${Math.floor(n) || ''}½` : String(n));
  const fmtRes = (res) => ({ '1-0': '1–0', '0-1': '0–1', draw: '½–½' }[res] || '');

  function renderScore(m) {
    m.ids.forEach((id, i) => {
      const box = $(`p${i}`);
      box.querySelector('.name').textContent = m.names[id];
      if (!IS_DEFAULT) {
        box.querySelector('.meta').textContent = (KNOWN[id] && KNOWN[id].land) || '';
        box.querySelector('.elo').textContent = '';
      }
      box.classList.toggle('winner', m.winner === id);
      $(`s${i}`).textContent = m.scoreOk ? fmtScore(m.score[id] || 0) : '–';
    });
    renderStatus(m);
  }

  function renderStatus(m) {
    const el = $('status');
    el.textContent = '';
    if (!m.scoreOk) {
      el.textContent = 'Ne eblis kalkuli la poentaron el la datumoj de Lichess; vidu la rezultojn en la tabelo.';
    } else if (m.winner) {
      const loserId = m.ids.find((id) => id !== m.winner);
      const [a, b] = [m.winner, loserId].map((id) => fmtScore(m.score[id]));
      let s = `${m.names[m.winner]} gajnis la matĉon per ${a} : ${b} post ${m.decidedAt} partioj.`;
      if (IS_DEFAULT) s += m.winner === DEFAULT_ORDER[0] ? ' Gukesh restas mondĉampiono.' : ' Sindarov iĝis la 19-a mondĉampiono.';
      el.textContent = s;
    } else if (m.live) {
      const dot = document.createElement('span');
      dot.className = 'dot';
      el.append(dot, `Nun okazas la ${m.live.num ? `${m.live.num}-a partio` : '„tajbreko“ (decidaj partioj)'}.`);
    } else if (m.allPlayed) {
      el.textContent = IS_DEFAULT
        ? '7 : 7 post 14 partioj — la venkinton decidos „tajbreko“ (decidaj partioj) la 12-an de decembro.'
        : '7 : 7 post 14 partioj — sekvas „tajbreko“ (decidaj partioj).';
    } else if (m.next) {
      const first = m.rows.every((x) => x.res === '*');
      const what = first ? 'La matĉo komenciĝos' : `La ${m.next.num ? `${m.next.num}-a partio` : '„tajbreko“'} komenciĝos`;
      el.textContent = `${what} ${whenText(m.next.r.startsAt)}.`;
    }
  }

  // Retronombrado ĝis la sekva partio; ĝisdatigata ĉiun sekundon, kaŝita dum partio kaj post la decido.
  function renderCountdown(m) {
    const box = $('cd');
    const left = m.next && !m.live && !m.winner ? m.next.r.startsAt - Date.now() : 0;
    if (left <= 0) { box.hidden = true; return; }
    const s = Math.floor(left / 1000);
    const v = { d: Math.floor(s / 86400), h: Math.floor((s % 86400) / 3600), m: Math.floor((s % 3600) / 60), s: s % 60 };
    const words = { d: 'tago', h: 'horo', m: 'minuto', s: 'sekundo' };
    for (const k of Object.keys(v)) {
      $(`cd-${k}`).textContent = k === 'd' ? String(v.d) : pad(v[k]);
      $(`cd-${k}l`).textContent = pl(v[k], words[k]);
    }
    $('cd-dbox').hidden = v.d === 0;
    // antaŭ la unua partio: Ĝis la komenco; poste: Ĝis la N-a partio; tajbreko nur por vera tajbreka rondo
    const first = m.rows.every((x) => x.res === '*') && !m.started;
    $('cd-label').textContent = first ? 'Ĝis la komenco'
      : `Ĝis la ${m.next.num ? `${m.next.num}-a partio` : '„tajbreko“'}`;
    box.hidden = false;
  }

  function cell(text, cls) {
    const td = document.createElement('td');
    if (text !== undefined) td.textContent = text;
    if (cls) td.className = cls;
    return td;
  }

  function renderRows(m) {
    const pre = !m.started;
    const cols = pre ? 4 : 5;
    $('games-title').textContent = pre ? 'Kalendaro' : 'Partioj';
    $('res-head').hidden = pre;
    $('board').hidden = pre;
    $('grid').classList.toggle('pre', pre);
    const body = $('rows');
    body.textContent = '';
    let prevDay = null;
    for (const row of m.rows) {
      const t = row.r.startsAt;
      const day = t ? dayNo(parts(t, GENEVA)) : null;
      if (prevDay !== null && day !== null && day - prevDay > 1) {
        const tr = document.createElement('tr');
        tr.className = 'rest';
        const td = cell(day - prevDay > 2 ? 'ripoztagoj' : 'ripoztago');
        td.colSpan = cols;
        tr.append(td);
        body.append(tr);
      }
      if (day !== null) prevDay = day;

      const tr = document.createElement('tr');
      tr.dataset.round = row.r.id;
      if (row.off) tr.className = 'off';
      const local = t ? parts(t) : null;
      tr.append(
        cell(row.num ? String(row.num) : 'T'),
        cell(local ? shortDate(local) : ''),
        cell(local ? local.hm : ''),
      );
      const label = row.g && row.g.white
        ? `${shortName(row.g.wId, row.g.white)} – ${shortName(row.g.bId, row.g.black)}`
        : (row.num ? `${row.num}-a partio` : '„tajbreko“');
      if (pre) {
        tr.append(cell(label));
      } else {
        const game = cell();
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'pick';
        btn.textContent = label;
        btn.addEventListener('click', () => { userPicked = true; select(row, true); });
        game.append(btn);
        tr.append(game);
        const res = cell(row.live ? 'nun' : row.off ? '—' : fmtRes(row.res), row.live ? 'res live' : 'res');
        if (row.off) res.title = 'ne necesa';
        if (row.num && KOM && KOM.has(row.num)) {
          const a = document.createElement('a');
          a.href = `/partioj/${row.num}/`; a.className = 'kom'; a.textContent = 'komentoj →';
          res.append(' ', a);
        }
        if (row.num && VID[row.num]) {
          const v = document.createElement('a');
          v.href = `https://youtu.be/${VID[row.num]}`; v.className = 'kom'; v.textContent = '▶ video';
          res.append(' ', v);
        }
        tr.append(res);
      }
      body.append(tr);
    }
    if (IS_DEFAULT && !m.winner && !m.rows.some((x) => !x.num)) {
      const tr = document.createElement('tr');
      tr.className = 'off';
      tr.append(cell('T'), cell('sa 12.12'), cell(''), cell('„tajbreko“ (decidaj partioj), nur ĉe 7 : 7'));
      if (!pre) tr.append(cell(''));
      body.append(tr);
    }
    const gvaTimes = new Set(m.rows.filter((x) => x.r.startsAt).map((x) => parts(x.r.startsAt, GENEVA).hm));
    const tz = Intl.DateTimeFormat().resolvedOptions().timeZone || '';
    $('tz-note').textContent = (pre ? '' : 'Unue la ludanto kun la blankaj pecoj. ') + 'Dato kaj horo laŭ via horzono'
      + (tz ? ` (${tz})` : '') + '.'
      + (gvaTimes.size === 1 ? ` En Ĝenevo ĉiuj partioj komenciĝ${m.winner ? 'is' : 'as'} je ${[...gvaTimes][0]}.` : '');
    markSelected();
  }

  function markSelected() {
    for (const tr of $('rows').querySelectorAll('tr[data-round]')) {
      tr.setAttribute('aria-current', selected && tr.dataset.round === selected.roundId ? 'true' : 'false');
    }
  }

  function select(row, fromUser) {
    const gameId = row.g ? row.g.gameId : null;
    // ankoraŭ ne komencita (aŭ ne plu necesa) partio — ŝildo; Lichess ne montras ĝin
    const mode = row.off || (!row.live && row.res === '*' && row.r.startsAt > Date.now()) ? 'atendo' : IS_DEFAULT && row.num && KOM && KOM.has(row.num) && window.Vidilo ? 'kom' : 'li';
    if (selected && selected.roundId === row.r.id && selected.gameId === gameId && selected.mode === mode) return;
    selected = { roundId: row.r.id, gameId, mode };
    const t = model.tour;
    const path = `broadcast/${t.slug}/${row.r.slug}/${row.r.id}${gameId ? `/${gameId}` : ''}`;
    const my = ++seq;
    // se ni jam komentis la partion — nia tabulo kun komentoj; alie (ankaŭ dum la partio) — Lichess
    if (mode === 'atendo') {
      showWait(row);
    } else if (mode === 'kom') {
      fetch(`/partioj/${row.num}/datumoj.json`).then((r) => (r.ok ? r.json() : Promise.reject(r.status))).then((D) => {
        if (my !== seq) return;
        show('kom');
        $('kom-link').href = `/partioj/${row.num}/`;
        $('li-link').href = `https://lichess.org/${path}`;
        unmount = window.Vidilo(D, { hash: false });
      }).catch(() => { if (my === seq) showLichess(path); });
    } else {
      showLichess(path);
    }
    $('board-title').textContent = row.num ? `Tabulo · ${row.num}-a partio` : 'Tabulo · „tajbreko“';
    markSelected();
    if (fromUser) history.replaceState(null, '', `${location.search}#${row.num ? `p${row.num}` : row.r.id}`);
  }

  // sub la titolo «Tabulo»: 'li' — Lichess, 'kom' — nia komentita partio, 'atendo' — ŝildo
  function show(which) {
    if (unmount) { unmount(); unmount = null; }
    if (which !== 'li' && $('embed').getAttribute('src')) $('embed').src = 'about:blank';
    $('embed-box').hidden = $('note-li').hidden = which !== 'li';
    $('kom').hidden = $('note-kom').hidden = which !== 'kom';
    $('atendo').hidden = which !== 'atendo';
  }

  function showWait(row) {
    show('atendo');
    const name = row.num ? `La ${row.num}-a partio` : 'La „tajbreko“';
    $('atendo-t').textContent = row.g && row.g.white
      ? `${shortName(row.g.wId, row.g.white)} – ${shortName(row.g.bId, row.g.black)}` : name;
    $('atendo-s').textContent = row.off ? `${name} ne plu necesas: la matĉo jam estas decidita.`
      : `${name} komenciĝos ${whenText(row.r.startsAt)}.`;
    const n = $('atendo-n');
    n.textContent = row.off ? '' : 'La tabulo aperos ĉi tie, kiam la partio komenciĝos.';
    if (!row.off && IS_DEFAULT && KOM && KOM.size) {
      const a = document.createElement('a');
      a.href = '/partioj/'; a.textContent = 'la komentitajn partiojn';
      n.append(' Dume legu ', a, '.');
    }
  }

  function showLichess(path) {
    show('li');
    const src = `https://lichess.org/embed/${path}`;
    if ($('embed').src !== src) $('embed').src = src;
  }

  function autoRow(m) {
    const h = location.hash.slice(1);
    if (h && !userPicked) {
      const byHash = m.rows.find((x) => (x.num && `p${x.num}` === h) || x.r.id === h);
      if (byHash) { userPicked = true; return byHash; }
    }
    if (userPicked && selected) return m.rows.find((x) => x.r.id === selected.roundId) || null;
    if (m.live) return m.live;
    const done = m.rows.filter((x) => x.res !== '*');
    return done.length ? done[done.length - 1] : m.rows[0];
  }

  // ---------- ciklo ----------
  async function refresh() {
    clearTimeout(timer);
    lastFetch = Date.now();
    let delay = 15 * 6e4;
    try {
      const info = await get(SRC.info, 'application/json');
      const pgn = await get(SRC.pgn, 'application/x-chess-pgn');
      if (!KOM) KOM = new Set(await fetch('/partioj/listo.json').then((r) => (r.ok ? r.json() : [])).catch(() => []));
      if (!KOM.vid) { KOM.vid = 1; VID = await fetch('/partioj/videoj.json').then((r) => (r.ok ? r.json() : {})).catch(() => ({})); }
      model = build(info.tour, info.rounds || [], parsePgn(pgn));
      renderScore(model);
      renderCountdown(model);
      renderRows(model);
      const row = autoRow(model);
      if (row && model.started) select(row, false);
      if (model.live) delay = 6e4;
      else if (model.next) delay = Math.min(delay, Math.max(6e4, model.next.r.startsAt - Date.now() + 3e4));
      if (model.winner || (model.allPlayed && !IS_DEFAULT)) delay = 60 * 6e4;
      if (IS_DEFAULT) return; // arkivo: nenio plu ŝanĝiĝos
    } catch (e) {
      delay = e.rate ? 3 * 6e4 : 6e4;
      if (!model) $('status').textContent = 'Ne eblis ŝargi la datumojn de Lichess. Ni reprovos post minuto.';
    }
    timer = setTimeout(() => { if (!document.hidden) refresh(); }, delay);
  }

  document.addEventListener('visibilitychange', () => {
    // ne pli ofte ol unufoje en 30 s, eĉ se oni ofte ŝanĝas la langeton
    if (!document.hidden && !(IS_DEFAULT && model) && Date.now() - lastFetch > 3e4) refresh();
  });
  setInterval(() => { if (model && !document.hidden) renderCountdown(model); }, 1000);
  refresh();
})();
