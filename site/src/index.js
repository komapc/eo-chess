// Komentoj sub la afiŝoj de /blogo/<nomo>/ — ensaluto per Google (OpenID Connect, nur «openid profile»),
// datumoj en D1 (migrations/), sesio en subskribita kuketo (HMAC-SHA256, SESSION_SECRET).
// Ĉiuj aliaj petoj iras al la statikaj dosieroj (public/); la Worker funkcias nur por /api/* (run_worker_first)
// kaj por adresoj sen dosiero (tiam la respondo de ASSETS, 404).
//
// Ŝaltilo: vars.KOMENTOJ = "jes" en wrangler.jsonc KAJ ĉiuj tri sekretoj (GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET,
// SESSION_SECRET); alie GET /api/komentoj respondas {sxaltita:false}, kaj komentoj.js ne montras la blokon.
// "provo": la API funkcias plene, sed komentoj.js montras la blokon nur en retumilo, kiu iam malfermis afiŝon kun
// ?provo (por provi la veran ensaluton antaŭ ol ŝalti por ĉiuj).
// Administranto: uzantoj.admin = 1 (wrangler d1 execute), ne en la kodo.

const SESIO = "__Host-sesio";
const OAUTH = "__Host-oauth";
const SESIO_DAUXRO = 30 * 24 * 3600;      // sekundoj
const NOMO_RE = /^[a-z0-9][a-z0-9-]{0,80}$/;
const MAKS_TEKSTO = 2000;                 // signoj (kodpunktoj)
const MAKS_NOMO = 40;
const LIMOJ = [[10 * 60, 5], [24 * 3600, 30]];   // [sekundoj, komentoj] por unu uzanto

const enc = new TextEncoder();
const dec = new TextDecoder();

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (!url.pathname.startsWith("/api/")) return env.ASSETS.fetch(req);
    try {
      return await api(req, env, url);
    } catch (e) {
      console.error(e && e.stack || e);
      return json({ eraro: "Interna eraro. Provu denove poste." }, 500);
    }
  },
};

function sxaltita(env) {
  return (env.KOMENTOJ === "jes" || env.KOMENTOJ === "provo") && !!(env.GOOGLE_CLIENT_ID && env.GOOGLE_CLIENT_SECRET && env.SESSION_SECRET && env.DB);
}

async function api(req, env, url) {
  const vojo = url.pathname;
  const m = req.method;
  if (vojo === "/api/komentoj" && m === "GET") return listi(req, env, url);
  if (!sxaltita(env)) return json({ eraro: "La komentoj ankoraŭ ne funkcias." }, 503);
  if (vojo === "/api/auth/google" && m === "GET") return ensaluto(env, url);
  if (vojo === "/api/auth/google/callback" && m === "GET") return revoko(req, env, url);
  if (m !== "GET" && m !== "HEAD" && req.headers.get("Origin") !== url.origin) {
    return json({ eraro: "Malpermesita." }, 403);
  }
  if (vojo === "/api/komentoj" && m === "POST") return aldoni(req, env);
  const k = vojo.match(/^\/api\/komentoj\/(\d{1,12})$/);
  if (k && m === "DELETE") return forigi(req, env, Number(k[1]));
  if (vojo === "/api/mi" && m === "PATCH") return renomi(req, env);
  if (vojo === "/api/mi" && m === "DELETE") return forigiMin(req, env);
  if (vojo === "/api/elsaluti" && m === "POST") return elsaluti();
  return json({ eraro: "Ne trovita." }, 404);
}

// ---------- komentoj ----------

async function listi(req, env, url) {
  if (!sxaltita(env)) return json({ sxaltita: false });
  const afisxo = url.searchParams.get("afisxo") || "";
  if (!NOMO_RE.test(afisxo)) return json({ eraro: "Nekonata afiŝo." }, 400);
  const mi = await kiuMi(req, env);
  const { results } = await env.DB.prepare(
    `SELECT k.id, k.teksto, k.kreita, k.uzanto, u.nomo FROM komentoj k JOIN uzantoj u ON u.id = k.uzanto
     WHERE k.afisxo = ? ORDER BY k.kreita, k.id LIMIT 500`).bind(afisxo).all();
  return json({
    sxaltita: true,
    provo: env.KOMENTOJ === "provo",
    mi: mi ? { nomo: mi.nomo, admin: !!mi.admin } : null,
    komentoj: results.map((r) => publika(r, mi)),
  });
}

function publika(r, mi) {
  return { id: r.id, nomo: r.nomo, teksto: r.teksto, kreita: r.kreita,
           mia: !!mi && r.uzanto === mi.id, forigebla: !!mi && (r.uzanto === mi.id || !!mi.admin) };
}

async function aldoni(req, env) {
  const mi = await kiuMi(req, env);
  if (!mi) return json({ eraro: "Ensalutu unue." }, 401);
  const d = await legiJson(req);
  if (!d) return json({ eraro: "Malĝusta peto." }, 400);
  const afisxo = String(d.afisxo || "");
  const teksto = purigiTekston(String(d.teksto || ""));
  if (!teksto) return json({ eraro: "La komento estas malplena." }, 400);
  if ([...teksto].length > MAKS_TEKSTO) return json({ eraro: `Maksimume ${MAKS_TEKSTO} signoj.` }, 400);
  if (!(await afisxoEkzistas(req, env, afisxo))) return json({ eraro: "Nekonata afiŝo." }, 404);
  const nun = Date.now();
  for (const [sek, maks] of LIMOJ) {
    const de = new Date(nun - sek * 1000).toISOString();
    const r = await env.DB.prepare("SELECT COUNT(*) AS n FROM komentoj WHERE uzanto = ? AND kreita > ?")
      .bind(mi.id, de).first();
    if (r.n >= maks) return json({ eraro: "Tro da komentoj en mallonga tempo. Provu denove poste." }, 429);
  }
  const kreita = new Date(nun).toISOString();
  const r = await env.DB.prepare("INSERT INTO komentoj (afisxo, uzanto, teksto, kreita) VALUES (?, ?, ?, ?) RETURNING id")
    .bind(afisxo, mi.id, teksto, kreita).first();
  return json({ komento: publika({ id: r.id, nomo: mi.nomo, teksto, kreita, uzanto: mi.id }, mi) }, 201);
}

async function forigi(req, env, id) {
  const mi = await kiuMi(req, env);
  if (!mi) return json({ eraro: "Ensalutu unue." }, 401);
  const r = mi.admin
    ? await env.DB.prepare("DELETE FROM komentoj WHERE id = ?").bind(id).run()
    : await env.DB.prepare("DELETE FROM komentoj WHERE id = ? AND uzanto = ?").bind(id, mi.id).run();
  if (!r.meta.changes) return json({ eraro: "Ne trovita." }, 404);
  return new Response(null, { status: 204, headers: apiKapoj() });
}

// ---------- konto ----------

async function renomi(req, env) {
  const mi = await kiuMi(req, env);
  if (!mi) return json({ eraro: "Ensalutu unue." }, 401);
  const d = await legiJson(req);
  const nomo = purigiNomon(String((d && d.nomo) || ""));
  if (!nomo) return json({ eraro: `La nomo havu 1–${MAKS_NOMO} signojn.` }, 400);
  await env.DB.prepare("UPDATE uzantoj SET nomo = ? WHERE id = ?").bind(nomo, mi.id).run();
  return json({ mi: { nomo, admin: !!mi.admin } });
}

async function forigiMin(req, env) {
  const mi = await kiuMi(req, env);
  if (!mi) return json({ eraro: "Ensalutu unue." }, 401);
  await env.DB.batch([
    env.DB.prepare("DELETE FROM komentoj WHERE uzanto = ?").bind(mi.id),
    env.DB.prepare("DELETE FROM uzantoj WHERE id = ?").bind(mi.id),
  ]);
  return elsaluti();
}

function elsaluti() {
  const h = apiKapoj();
  h.append("Set-Cookie", kuketo(SESIO, "", 0));
  return new Response(null, { status: 204, headers: h });
}

// ---------- Google ----------

function revenejo(s) {
  return /^\/blogo\/[a-z0-9][a-z0-9-]{0,80}\/$/.test(s || "") ? s : "/blogo/";
}

async function ensaluto(env, url) {
  const reveno = revenejo(url.searchParams.get("reveno"));
  const stato = b64u(crypto.getRandomValues(new Uint8Array(16)));
  const kontrolilo = b64u(crypto.getRandomValues(new Uint8Array(32)));
  const defio = b64u(await crypto.subtle.digest("SHA-256", enc.encode(kontrolilo)));
  const oauth = await subskribi(env, { stato, kontrolilo, reveno, exp: sekundoj() + 600 });
  const p = new URLSearchParams({
    client_id: env.GOOGLE_CLIENT_ID,
    redirect_uri: `${url.origin}/api/auth/google/callback`,
    response_type: "code",
    scope: "openid profile",
    state: stato,
    code_challenge: defio,
    code_challenge_method: "S256",
    prompt: "select_account",
  });
  const h = apiKapoj();
  h.set("Location", `https://accounts.google.com/o/oauth2/v2/auth?${p}`);
  h.append("Set-Cookie", kuketo(OAUTH, oauth, 600));
  return new Response(null, { status: 302, headers: h });
}

async function revoko(req, env, url) {
  const o = await malsubskribi(env, legiKuketon(req, OAUTH));
  const reveno = o ? revenejo(o.reveno) : "/blogo/";
  const h = apiKapoj();
  h.append("Set-Cookie", kuketo(OAUTH, "", 0));
  const al = (hako) => { h.set("Location", reveno + hako); return new Response(null, { status: 302, headers: h }); };
  const stato = url.searchParams.get("state");
  const kodo = url.searchParams.get("code");
  if (!o || !stato || stato !== o.stato) return al("#ensaluto-eraro");
  if (!kodo) return al("#komentoj");          // la uzanto rezignis ĉe Google
  const r = await fetch(env.GOOGLE_TOKEN_URL || "https://oauth2.googleapis.com/token", {
    method: "POST",
    headers: { "content-type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({
      code: kodo,
      client_id: env.GOOGLE_CLIENT_ID,
      client_secret: env.GOOGLE_CLIENT_SECRET,
      redirect_uri: `${url.origin}/api/auth/google/callback`,
      grant_type: "authorization_code",
      code_verifier: o.kontrolilo,
    }),
  });
  if (!r.ok) {
    console.error("token", r.status, await r.text());
    return al("#ensaluto-eraro");
  }
  // La id_token venas rekte de Google per HTTPS — kontroli la subskribon ne necesas, sed ja aud/iss/exp.
  const { id_token } = await r.json();
  let pl;
  try { pl = JSON.parse(dec.decode(deb64u(String(id_token).split(".")[1]))); } catch { pl = null; }
  if (!pl || pl.aud !== env.GOOGLE_CLIENT_ID || !["accounts.google.com", "https://accounts.google.com"].includes(pl.iss)
      || !(pl.exp > sekundoj()) || !pl.sub) {
    console.error("id_token", pl && { aud: pl.aud, iss: pl.iss, exp: pl.exp });
    return al("#ensaluto-eraro");
  }
  // Komenca nomo: nur la persona nomo (given_name), neniam la plena; la uzanto povas ŝanĝi ĝin.
  const nomo = purigiNomon(pl.given_name || "") || "Leganto";
  await env.DB.prepare("INSERT INTO uzantoj (google_sub, nomo, kreita) VALUES (?, ?, ?) ON CONFLICT(google_sub) DO NOTHING")
    .bind(String(pl.sub), nomo, new Date().toISOString()).run();
  const u = await env.DB.prepare("SELECT id FROM uzantoj WHERE google_sub = ?").bind(String(pl.sub)).first();
  h.append("Set-Cookie", kuketo(SESIO, await subskribi(env, { u: u.id, exp: sekundoj() + SESIO_DAUXRO }), SESIO_DAUXRO));
  return al("#komentoj");
}

// ---------- helpiloj ----------

async function kiuMi(req, env) {
  const s = await malsubskribi(env, legiKuketon(req, SESIO));
  if (!s || !Number.isInteger(s.u)) return null;
  return env.DB.prepare("SELECT id, nomo, admin FROM uzantoj WHERE id = ?").bind(s.u).first();
}

async function afisxoEkzistas(req, env, nomo) {
  if (!NOMO_RE.test(nomo)) return false;
  const r = await env.ASSETS.fetch(new Request(new URL(`/blogo/${nomo}/`, req.url)));
  return r.status === 200;
}

function purigiTekston(s) {
  return s.replace(/\r\n?/g, "\n")
    .replace(/[\u0000-\u0008\u000b-\u001f\u007f‪-‮⁦-⁩]/g, "")
    .replace(/[ \t]+\n/g, "\n").replace(/\n{3,}/g, "\n\n").trim();
}

function purigiNomon(s) {
  const n = s.replace(/[\u0000-\u001f\u007f‪-‮⁦-⁩]/g, "").replace(/\s+/g, " ").trim();
  return [...n].length >= 1 && [...n].length <= MAKS_NOMO ? n : "";
}

async function legiJson(req) {
  if (!(req.headers.get("content-type") || "").startsWith("application/json")) return null;
  try { const d = await req.json(); return d && typeof d === "object" ? d : null; } catch { return null; }
}

function apiKapoj() {
  return new Headers({ "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff",
                       "Referrer-Policy": "strict-origin-when-cross-origin" });
}

function json(d, status = 200) {
  const h = apiKapoj();
  h.set("Content-Type", "application/json; charset=utf-8");
  return new Response(JSON.stringify(d), { status, headers: h });
}

function legiKuketon(req, nomo) {
  for (const p of (req.headers.get("Cookie") || "").split(/;\s*/)) {
    const i = p.indexOf("=");
    if (i > 0 && p.slice(0, i) === nomo) return p.slice(i + 1);
  }
  return null;
}

function kuketo(nomo, valoro, maxAge) {
  return `${nomo}=${valoro}; Path=/; Max-Age=${maxAge}; HttpOnly; Secure; SameSite=Lax`;
}

const sekundoj = () => Math.floor(Date.now() / 1000);

function b64u(datumoj) {
  let s = "";
  for (const b of new Uint8Array(datumoj)) s += String.fromCharCode(b);
  return btoa(s).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

function deb64u(s) {
  s = s.replace(/-/g, "+").replace(/_/g, "/");
  while (s.length % 4) s += "=";
  return Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
}

function sxlosilo(env) {
  return crypto.subtle.importKey("raw", enc.encode(env.SESSION_SECRET), { name: "HMAC", hash: "SHA-256" }, false,
                                 ["sign", "verify"]);
}

// valoro = base64url(JSON) + "." + base64url(HMAC-SHA256(base64url(JSON)))
async function subskribi(env, datumoj) {
  const korpo = b64u(enc.encode(JSON.stringify(datumoj)));
  return `${korpo}.${b64u(await crypto.subtle.sign("HMAC", await sxlosilo(env), enc.encode(korpo)))}`;
}

async function malsubskribi(env, valoro) {
  if (!valoro) return null;
  const [korpo, sig] = valoro.split(".");
  if (!korpo || !sig) return null;
  try {
    if (!(await crypto.subtle.verify("HMAC", await sxlosilo(env), deb64u(sig), enc.encode(korpo)))) return null;
    const d = JSON.parse(dec.decode(deb64u(korpo)));
    return d && d.exp > sekundoj() ? d : null;
  } catch {
    return null;
  }
}
