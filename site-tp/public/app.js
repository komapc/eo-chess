'use strict';
// toki pona: nanpa, tenpo musi en supa musi tan API pi Lichess (kopi pi site/public/app.js).
// Testo kun finita matĉo: ?tour=n3yHJI5Y (mondĉampioneco 2024).
(() => {
  const API = 'https://lichess.org/api/broadcast/';
  const DEFAULT_TOUR = 'qfkdt8mn';
  const q = new URLSearchParams(location.search);
  const TOUR = /^[A-Za-z0-9]{8}$/.test(q.get('tour') || '') ? q.get('tour') : DEFAULT_TOUR;
  const IS_DEFAULT = TOUR === DEFAULT_TOUR;
  // La matĉo 2026 finiĝis: ĝiaj datumoj estas kopio el Lichess (/musi/elsendo.*), sen petoj al Lichess.
  const SRC = IS_DEFAULT ? { info: '/musi/elsendo.json', pgn: '/musi/elsendo.pgn' }
    : { info: API + TOUR, pgn: `${API}${TOUR}.pgn` };
  const WIN = 7.5;
  const GENEVA = 'Europe/Zurich';

  // Per FIDE-identigilo, ne per nomo: la fontoj skribas la nomojn malsame.
  const KNOWN = {
    '46616543': { short: 'jan Kukesi', match: 'gukesh', land: 'ma Palata' },
    '14205483': { short: 'jan Sintalo', match: 'sindarov', land: 'ma Opeki' },
    '8603677': { short: 'jan Tin', match: 'ding', land: 'ma Sonko' },
  };
  const DEFAULT_ORDER = ['46616543', '14205483'];

  const EN_WD = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];

  const $ = (id) => document.getElementById(id);
  let model = null;
  let userPicked = false;
  let selected = null; // { roundId, gameId }
  let KOM = null;     // musi pi toki pona (/musi/listo.json)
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
  const shortDate = (p) => `${p.d}.${pad(p.m)}`;
  // nanpa pi musi en toki pona: «musi nanpa 5», «musi pi tenpo lili»
  const gameName = (num) => (num ? `musi nanpa ${num}` : 'musi pi tenpo lili');

  function whenText(ms) {
    const local = parts(ms), gva = parts(ms, GENEVA);
    let s = `${shortDate(local)} ${local.hm}`;
    if (local.hm !== gva.hm || dayNo(local) !== dayNo(gva)) s += ` pi ma sina (lon ma tomo Sene: ${gva.hm})`;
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
      return ids.findIndex((x) => KNOWN[x] && low.includes(KNOWN[x].match));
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
      el.textContent = 'mi ken ala sona e nanpa tan sona pi Lichess. o lukin e pini lon lipu anpa.';
    } else if (m.winner) {
      const loserId = m.ids.find((id) => id !== m.winner);
      const [a, b] = [m.winner, loserId].map((id) => fmtScore(m.score[id]));
      let s = `${m.names[m.winner]} li anpa e ${m.names[loserId]}: ${a} : ${b} lon musi ${m.decidedAt}.`;
      if (IS_DEFAULT) s += m.winner === DEFAULT_ORDER[0] ? ' jan Kukesi li awen jan nanpa wan pi ma ale.' : ' jan Sintalo li kama jan nanpa wan pi ma ale!';
      el.textContent = s;
    } else if (m.live) {
      const dot = document.createElement('span');
      dot.className = 'dot';
      el.append(dot, `${gameName(m.live.num)} li lon tenpo ni.`);
    } else if (m.allPlayed) {
      el.textContent = IS_DEFAULT
        ? 'musi 14 li pini. nanpa li sama: 7 : 7. lon 12.12 la, jan tu li musi e musi pi tenpo lili.'
        : 'musi 14 li pini. nanpa li sama: 7 : 7. musi pi tenpo lili li kama.';
    } else if (m.next) {
      const first = m.rows.every((x) => x.res === '*');
      const what = first ? 'utala' : gameName(m.next.num);
      el.textContent = `${what} li open lon ${whenText(m.next.r.startsAt)}.`;
    }
  }

  // Retronombrado ĝis la sekva partio; ĝisdatigata ĉiun sekundon, kaŝita dum partio kaj post la decido.
  function renderCountdown(m) {
    const box = $('cd');
    const left = m.next && !m.live && !m.winner ? m.next.r.startsAt - Date.now() : 0;
    if (left <= 0) { box.hidden = true; return; }
    const s = Math.floor(left / 1000);
    const v = { d: Math.floor(s / 86400), h: Math.floor((s % 86400) / 3600), m: Math.floor((s % 3600) / 60), s: s % 60 };
    for (const k of Object.keys(v)) $(`cd-${k}`).textContent = k === 'd' ? String(v.d) : pad(v[k]);
    $('cd-dbox').hidden = v.d === 0;
    // antaŭ la unua partio: Ĝis la komenco; poste: Ĝis la N-a partio; tajbreko nur por vera tajbreka rondo
    const first = m.rows.every((x) => x.res === '*') && !m.started;
    $('cd-label').textContent = `tenpo awen tawa open ${first ? 'utala' : gameName(m.next.num)}`;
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
    $('games-title').textContent = pre ? 'tenpo musi' : 'musi ale';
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
        const td = cell('tenpo lape');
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
        : gameName(row.num);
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
        const res = cell(row.live ? 'tenpo ni' : row.off ? '—' : fmtRes(row.res), row.live ? 'res live' : 'res');
        if (row.off) res.title = 'wile ala';
        if (row.num && KOM && KOM.has(row.num)) {
          const a = document.createElement('a');
          a.href = `/musi/${row.num}/`; a.className = 'kom'; a.textContent = 'lipu →';
          res.append(' ', a);
        }
        tr.append(res);
      }
      body.append(tr);
    }
    if (IS_DEFAULT && !m.winner && !m.rows.some((x) => !x.num)) {
      const tr = document.createElement('tr');
      tr.className = 'off';
      tr.append(cell('T'), cell('12.12'), cell(''), cell('musi pi tenpo lili (7 : 7 la taso)'));
      if (!pre) tr.append(cell(''));
      body.append(tr);
    }
    const gvaTimes = new Set(m.rows.filter((x) => x.r.startsAt).map((x) => parts(x.r.startsAt, GENEVA).hm));
    const tz = Intl.DateTimeFormat().resolvedOptions().timeZone || '';
    $('tz-note').textContent = (pre ? '' : 'nimi nanpa wan li jan walo. ') + 'tenpo li tenpo pi ma sina'
      + (tz ? ` (${tz})` : '') + '.'
      + (gvaTimes.size === 1 ? ` lon ma tomo Sene la, musi ale li open lon ${[...gvaTimes][0]}.` : '');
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
    const mode = row.off || (!row.live && row.res === '*' && row.r.startsAt > Date.now()) ? 'atendo' : 'li';
    if (selected && selected.roundId === row.r.id && selected.gameId === gameId && selected.mode === mode) return;
    selected = { roundId: row.r.id, gameId, mode };
    const t = model.tour;
    if (mode === 'atendo') showWait(row);
    else showLichess(`https://lichess.org/embed/broadcast/${t.slug}/${row.r.slug}/${row.r.id}${gameId ? `/${gameId}` : ''}`);
    $('board-title').textContent = `supa musi · ${gameName(row.num)}`;
    markSelected();
    if (fromUser) history.replaceState(null, '', `${location.search}#${row.num ? `p${row.num}` : row.r.id}`);
  }

  // anpa pi nimi «supa musi»: 'li' — Lichess, 'atendo' — musi li open ala
  function show(which) {
    if (which !== 'li' && $('embed').getAttribute('src')) $('embed').src = 'about:blank';
    $('embed-box').hidden = $('note-li').hidden = which !== 'li';
    $('atendo').hidden = which !== 'atendo';
  }

  function showWait(row) {
    show('atendo');
    $('atendo-t').textContent = row.g && row.g.white
      ? `${shortName(row.g.wId, row.g.white)} – ${shortName(row.g.bId, row.g.black)}` : gameName(row.num);
    $('atendo-s').textContent = row.off ? `${gameName(row.num)} li wile ala: utala li pini.`
      : `${gameName(row.num)} li open lon ${whenText(row.r.startsAt)}.`;
    $('atendo-n').textContent = row.off ? '' : 'musi li open la, supa musi li kama lon ni.';
  }

  function showLichess(src) {
    show('li');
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
      if (!KOM) KOM = new Set(await fetch('/musi/listo.json').then((r) => (r.ok ? r.json() : [])).catch(() => []));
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
      if (!model) $('status').textContent = 'mi ken ala kama jo e sona tan Lichess. mi lukin sin lon tenpo lili.';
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
