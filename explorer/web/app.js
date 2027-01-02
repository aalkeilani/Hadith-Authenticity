// Hadith Explorer — browser-only build. Loads the JSON produced by
// explorer/export_static.py and answers every query client-side.
{
const $app = document.getElementById("app");
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const pct = (x) => (x == null ? "—" : (100 * x).toFixed(1) + "%");
const num = (x, d = 2) => (x == null ? "—" : Number(x).toFixed(d));
const AR_DIG = "٠١٢٣٤٥٦٧٨٩";
const toAscii = (s) => String(s ?? "").replace(/[٠-٩]/g, (d) => AR_DIG.indexOf(d)).trim();
// Arabic normalisation for search: drop harakat/tatweel, unify alef, ya, ta marbuta.
const norm = (s) => String(s ?? "").replace(/[ً-ٰٟۖ-ۭـ]/g, "")
  .replace(/[إأآٱ]/g, "ا").replace(/ى/g, "ي").replace(/ة/g, "ه").replace(/ؤ/g, "و").replace(/ئ/g, "ي");

const D = { meta: null, books: [], units: {}, texts: {}, nar: null, verdicts: null, teachers: null, students: null, byNum: {}, sorted: {}, inv: null, bnCount: null };
const slug = (b) => b.replace(/_/g, "-");
const unslug = (s) => s.replace(/-/g, "_");

async function getJSON(name, onBytes) {
  const r = await fetch("data/" + name);
  if (!r.ok) throw new Error(name + " " + r.status);
  const reader = r.body.getReader(); const chunks = []; let n = 0;
  for (;;) { const { done, value } = await reader.read(); if (done) break; chunks.push(value); n += value.length; onBytes && onBytes(value.length); }
  const buf = new Uint8Array(n); let o = 0; for (const c of chunks) { buf.set(c, o); o += c.length; }
  return JSON.parse(new TextDecoder().decode(buf));
}

async function boot() {
  const bar = document.getElementById("bar"), pt = document.getElementById("ptext");
  let got = 0; const approx = 9.3e6;
  const tick = (n) => { got += n; bar.style.width = Math.min(100, (100 * got) / approx) + "%"; pt.textContent = (got / 1e6).toFixed(1) + " MB received"; };
  const m = await getJSON("meta.json", tick);
  D.meta = m.meta; D.books = m.books;
  const [nar, edges, ...units] = await Promise.all([getJSON("narrators.json", tick), getJSON("edges.json", tick),
    ...D.books.map((b) => getJSON(`units_${b.book}.json`, tick))]);
  D.nar = nar;
  D.books.forEach((b, i) => {
    const rows = units[i]; D.units[b.book] = rows;
    const idx = {}; rows.forEach((r, p) => { const k = toAscii(r[0]); (idx[k] = idx[k] || []).push(p); });
    D.byNum[b.book] = idx;
    D.sorted[b.book] = rows.map((r) => r[1]).filter((f) => f != null).sort((a, b) => a - b);
  });
  D.teachers = new Map(); D.students = new Map();
  const f = edges.flat;
  for (let i = 0; i < f.length; i += 3) {
    const s = f[i], t = f[i + 1], p = edges.provs[f[i + 2]];
    if (!D.teachers.has(s)) D.teachers.set(s, []); D.teachers.get(s).push([t, p]);
    if (!D.students.has(t)) D.students.set(t, []); D.students.get(t).push([s, p]);
  }
  document.getElementById("foot").textContent = `${Number(D.meta.narrators).toLocaleString()} narrators · ${D.books.reduce((a, b) => a + b.units, 0).toLocaleString()} units · read-only presentation of the frozen canonical stack`;
  window.addEventListener("hashchange", route);
  route();
}

// ---------------------------------------------------------- data access
function shortName(h) { h = h || ""; if (h.slice(0, 40).includes(":")) h = h.split(":").slice(1).join(":"); return h.replace(/^[\s\-،.]+|[\s\-،.]+$/g, "").slice(0, 90); }
function narrator(uid) {
  const r = D.nar[uid]; if (!r) return null;
  return { uid, header: r[0], name: shortName(r[0]), death: r[1], is_sahabi: r[2], hon_mean: r[3], hon_sd: r[4], mem_mean: r[5], mem_sd: r[6], n_obs: r[7], taqrib_grade: r[8], post_key_ambiguous: r[9], n_units: r[10], companion_status: r[11] || null, synthesis: uid > 9830 };
}
function unit(book, pos) {
  const r = D.units[book][pos]; if (!r) return null;
  const u = { book, pos, num: r[0], fused: r[1], best_single: r[2], bottleneck: r[3], n_chains: r[4], n_used: r[5], chains: r[6], balagha: r[7], score_core: r[8], hops: r[9], s05: r[10], s95: r[11], size: D.units[book].length };
  if (u.fused != null) { const s = D.sorted[book]; let lo = 0, hi = s.length; while (lo < hi) { const m = (lo + hi) >> 1; if (s[m] < u.fused) lo = m + 1; else hi = m; } u.percentile = (100 * lo / s.length).toFixed(1); }
  return u;
}
// A25: strings that come back are stored once (table_pack.py); files of an older export are read as they are
function unpackSections(rows) {
  let before = "";
  for (const r of rows) { if (r[0] === 0) r[0] = before; else before = r[0]; }
  return rows;
}
function unpackVerdicts(file) {
  if (Array.isArray(file)) return file;
  const full = file.v.map((v) => { const [critic, phrases, readings, scope = "GLOBAL", teacher = null] = v.map((i) => file.t[i]); return [critic, phrases, readings, scope, teacher]; });
  return file.r.map((r) => r.map((i) => full[i]));
}
function unpackCandidates(file) {
  if (!file.t) return file;
  const of = (xs) => xs.map((i) => file.t[i]);
  return Object.fromEntries(Object.entries(file.c).map(([k, [chains, names, fused, bottleneck, count, missing, unbound]]) =>
    [k, [chains, names.map(of), fused, bottleneck, { text_names: count, missing_canon: of(missing), unbound_cand: of(unbound) }]]));
}
// end A25
async function texts(book) {
  if (!D.texts[book]) D.texts[book] = unpackSections(await getJSON(`texts_${book}.json`));
  return D.texts[book];
}
async function candidate(book, pos, num) {
  // Track K candidate chain: Bukhari only, attached to the first position of a printed number
  if (book !== "bukhari") return null;
  if (D.cand === undefined) { try { D.cand = unpackCandidates(await getJSON("cand_bukhari.json")); } catch (e) { D.cand = null; } }
  const k = toAscii(num);
  if (!D.cand || !D.cand[k] || (D.byNum[book][k] || [])[0] !== pos) return null;
  const [chains, names, fused, bottleneck, check] = D.cand[k];
  return { chains, names, fused, bottleneck, check };
}
const RECUT_BOOKS = ["muslim", "abudawud", "tirmidhi", "nasai", "ibnmajah", "ibn_hibban", "ahmad", "darimi", "ibn_khuzayma", "muwatta"];
async function recutOf(book, pos) {
  // R7 corrected texts (proposals, not canonical), one file per book
  if (!RECUT_BOOKS.includes(book)) return null;
  D.recut = D.recut || {};
  if (D.recut[book] === undefined) { try { D.recut[book] = await getJSON(`recut_${book}.json`); } catch (e) { D.recut[book] = null; } }
  return D.recut[book] && D.recut[book][pos] ? unpackRecut(book, pos, D.recut[book], await texts(book)) : null;
}
// R12: from Ibn Hibban on, the segments are places in the stored texts (recut_panel.py `pack` and `unpack`).
// R15: their kinds, names and sections are places in the file's list `t` (recut_panel.py `share`).
// R17: Muslim and the Sunan books have a word list `w` as well (recut_panel.py `number_words`).
function unpackRecut(book, pos, file, all) {
  const r = file[pos], of = (x) => (Array.isArray(x) ? x.map(of) : file.t && x != null ? file.t[x] : x);
  return { kinds: of(r[0]), segs: file.w ? unpackNumbered(r[1], file.w, all) : r[1].some((s) => typeof s[1] !== "string") ? unpackSegs(pos, r[1], all, book === "ahmad" ? "NFKC" : "NFKD") : r[1],
    names: of(r[2]), scores: r[3] || null, sections: of(r[4] || null) };
}
function foldWords(text, form) {
  return text.normalize(form).replace(/\p{M}/gu, "").replace(/[إأآٱ]/g, "ا").replace(/ى/g, "ي").replace(/ة/g, "ه")
    .replace(/[^\u0621-\u064A\s]/g, " ").trim().split(/\s+/);
}
function unpackNumbered(packed, list, all) {
  const words = {}, of = (p) => (words[p] = words[p] || foldWords(all[p][1], "NFKD"));
  const text = (items) => items.map((x) => (Array.isArray(x) ? of(x[0]).slice(x[1], x[1] + x[2]).join(" ") : list[x])).join(" ");
  return packed.map(([op, ...rest]) => (op === "-" ? [op, text(rest.slice(1)), rest[0]] : [op, text(rest)]));
}
function unpackSegs(pos, packed, all, form) {
  const words = {}, of = (p) => (words[p] = words[p] || foldWords(all[p][1], form));
  let at = 0;
  return packed.map(([op, ...rest]) => {
    if (op === "+") return ["+", rest.map((x) => (typeof x === "string" ? x : of(x[0]).slice(x[1], x[1] + x[2]).join(" "))).join(" ")];
    const n = rest[0], held = of(pos).slice(at, at + (op === "=" ? n : Math.min(n, 14))).join(" ");
    at += n;
    return op === "=" ? ["=", held] : ["-", held, n];
  });
}
// end R12
// R16: the right chapter, one file for three books (chapter_panel.py `pack`)
const CHAPTER_STATES = ["right", "page_order", "heading_not_read", "inferred", "note", "title"];
function unpackChapter(file, pos, all) {
  const code = parseInt(file.s[pos], 16), state = CHAPTER_STATES[code >> 1], has = (c) => c >= 2 && c < 8;
  if (!has(code)) return { state, chapter: null, sure: false };
  let k = 0;
  for (let p = 0; p < pos; p++) if (has(parseInt(file.s[p], 16))) k++;
  const h = file.t[file.u[k]];
  return { state, sure: !!(code & 1), chapter: typeof h === "string" ? h : Array.isArray(h) ? all[h[0]][1].slice(h[1], h[1] + h[2]) : all[h][0] };
}
async function chapterOf(book, pos) {
  if (!["darimi", "ibn_khuzayma", "muwatta"].includes(book)) return null;
  if (D.chapters === undefined) { try { D.chapters = await getJSON("chapters.json"); } catch (e) { D.chapters = null; } }
  return D.chapters && D.chapters[book] ? unpackChapter(D.chapters[book], pos, await texts(book)) : null;
}
// end R16 data
// A10: the links that go to the wrong man, one file for all books (wrong_panel.py `pack`)
function unpackWrong(file, book, chainsAt) {
  const WRONG_KINDS = ["name", "namesake", "probable", "kin", "nobody", "grandfather", "self"], NEWER = [null, "likely", "right", "same", "wrong"];
  const out = new Map(); let pos = 0;
  for (const [gap, ...rest] of file.b[book] || []) {
    pos += gap;
    const chains = chainsAt(pos), links = [];
    for (let k = 0; k < rest.length; k += 2) {
      let link = rest[k], chain = 0;
      while (link >= chains[chain].length) link -= chains[chain++].length;
      const t = file.t[rest[k + 1]], [written, likely = null, kind = 0, newer = 0] = Array.isArray(t) ? t : [t];
      links.push({ chain, link, uid: chains[chain][link], written, likely_uid: likely, kind: WRONG_KINDS[kind], newer: NEWER[newer], newer_date: newer ? file.d : null });
    }
    out.set(pos, links);
  }
  return out;
}
async function wrongLinks() {
  if (D.wrong === undefined) {
    try {
      const f = await getJSON("wrong_links.json");
      D.wrong = Object.fromEntries(D.books.map((b) => [b.book, unpackWrong(f, b.book, (p) => D.units[b.book][p][6])]));
    } catch (e) { D.wrong = null; }
  }
  return D.wrong;
}
async function wrongOf(book, pos) {
  const all = await wrongLinks();
  return all && (all[book].get(pos) || []).map((w) => ({ ...w, likely_name: w.likely_uid == null ? null : narrator(w.likely_uid).name }));
}
async function wrongTo(uid) {
  // how often the text means someone else where the engine links to this row; spellings of one name count together.
  // units: hadith -> are all its marks only probable?
  const all = await wrongLinks(), names = new Map(), units = new Map(); let links = 0;
  for (const b of Object.keys(all || {}).sort()) for (const [pos, ws] of all[b]) for (const w of ws) if (w.uid === uid) {
    const k = norm(w.written), seen = names.get(k) || [w.written, 0, k];
    seen[1]++; names.set(k, seen); links++;
    units.set(b + ":" + pos, w.kind === "probable" && units.get(b + ":" + pos) !== false);
  }
  return links ? { links, units, names: [...names.values()].sort((x, y) => y[1] - x[1] || (x[2] < y[2] ? -1 : 1)).slice(0, 3) } : null;
}
// end A10 data
// B22: unmarked links to an entry for unnamed people, one small file for all books (unnamed_panel.py `pack`)
async function rowNotesOf(book, pos) {
  if (D.rowNotes === undefined) { try { D.rowNotes = await getJSON("row_notes.json"); } catch (e) { D.rowNotes = null; } }
  return D.rowNotes && ((D.rowNotes[book] || {})[pos] || []).map(([chain, link, written, kind, own_uid]) =>
    ({ chain, link, uid: D.units[book][pos][6][chain][link], written, kind, own_uid, own_name: own_uid == null ? null : narrator(own_uid).name }));
}
// end B22 data
// A14: the chains that end too early, one file for all books (short_panel.py `pack`)
function unpackShort(file, book) {
  const out = new Map(), list = file.b[book] || []; let pos = 0;
  for (let k = 0; k < list.length; k += 2) {
    const v = list[k] < 0 ? -1 - list[k] : list[k] * 64, t = file.t[list[k + 1]];
    pos += Math.floor(v / 64);
    if (!out.has(pos)) out.set(pos, []);
    out.get(pos).push({ chain: (v % 64) >> 1, names: Array.isArray(t) ? t : [t], from_heading: !!(v & 1) });
  }
  return out;
}
async function shortOf(book, pos) {
  if (D.short === undefined) { try { D.short = await getJSON("short_chains.json"); } catch (e) { D.short = null; } }
  if (!D.short) return null;
  D.shortBooks = D.shortBooks || {};
  const all = D.shortBooks[book] = D.shortBooks[book] || unpackShort(D.short, book);
  return all.get(pos) || [];
}
// end A14 data
// A21: the faults of reading inside the chains, one file for all books (middle_panel.py `pack`)
const MIDDLE_KINDS = ["start", "gap", "joined", "run-on"];
function unpackMiddle(file, book) {
  const out = new Map(), list = file.b[book] || []; let pos = 0;
  for (let k = 0; k < list.length; k += 2) {
    const v = list[k], t = file.t[list[k + 1]];
    pos += Math.floor(v / 4096);
    if (!out.has(pos)) out.set(pos, []);
    out.get(pos).push({ chain: (v >> 7) & 31, link: ((v >> 2) & 31) - 1, kind: MIDDLE_KINDS[v & 3], names: Array.isArray(t) ? t : [t] });
  }
  return out;
}
async function middleOf(book, pos) {
  if (D.middle === undefined) { try { D.middle = await getJSON("middle_names.json"); } catch (e) { D.middle = null; } }
  if (!D.middle) return null;
  D.middleBooks = D.middleBooks || {};
  const all = D.middleBooks[book] = D.middleBooks[book] || unpackMiddle(D.middle, book);
  return all.get(pos) || [];
}
// end A21 data
// A23: the critics' words that were misread, one file for all narrators (misread_panel.py `pack`)
async function misreadOf(uid) {
  if (D.misread === undefined) { try { D.misread = await getJSON("misread.json"); } catch (e) { D.misread = null; } }
  return D.misread && (D.misread[uid] || []).map(([verdict, word, kind, source, meant, effect, book = null, made = 0]) => ({ verdict, word, kind, source, meant, effect, book, made }));
}
// A26: the men whose biographies a row holds besides its own (merged_panel.py `pack`)
async function otherMenOf(uid) {
  if (D.otherMen === undefined) { try { D.otherMen = await getJSON("other_men.json"); } catch (e) { D.otherMen = {}; } }
  return (D.otherMen[uid] || []).map(([name, row = null, companion = 0]) => ({ name, row, companion }));
}
// end A23 data
// A30: who is meant by a critic's name, one file for all narrators (critic_panel.py `pack`)
async function criticNamesOf(uid) {
  if (D.criticNames === undefined) { try { D.criticNames = await getJSON("critic_names.json"); } catch (e) { D.criticNames = { names: {}, twice: {} }; } }
  const names = (D.criticNames.names[uid] || []).map(([verdict, kind, men, words = null]) => ({ verdict, words, kind, men }));
  return { names, twice: (D.criticNames.twice[uid] || []).map(([man, under]) => ({ man, names: under })) };
}
// end A30 data
async function clusterOf(book, pos) {
  if (D.cl === undefined) { try { D.cl = await getJSON("clusters.json"); } catch (e) { D.cl = null; } }
  if (!D.cl) return null;
  const hit = D.cl.u[book + ":" + pos];
  if (!hit) return null;
  if (!hit[1]) return { ambiguous: true };
  const [cluster, fused, best_single, bottleneck, book_scores, n_units, ms] = D.cl.c[hit[0]];
  const members = ms.map(([b, num, status, p]) => ({ book: b, num, status, pos: p, fused: p != null && D.units[b] && D.units[b][p] ? D.units[b][p][1] : null, is_self: b === book && p === pos }));
  return { cluster, fused, best_single, bottleneck, book_scores, n_units, members, books: [...new Set(ms.map((m) => m[0]))] };
}
async function proposedOf(book, pos) {
  // R10: the rebuilt clusters (R9 proposal, not canonical), one file, indexed by book and position on first use
  if (D.prop === undefined) {
    try {
      const f = await getJSON("clusters_prop.json"); D.prop = new Map();
      f.c.forEach(([cluster, fused, best_single, book_scores, ms]) => {
        const c = { cluster, fused, best_single, book_scores, members: ms.map(([b, p, bad]) => ({ book: f.books[b], pos: p, suspect: !!bad })) };
        c.members.forEach((m) => D.prop.set(m.book + ":" + m.pos, c));
      });
    } catch (e) { D.prop = null; }
  }
  const c = D.prop && D.prop.get(book + ":" + pos);
  return c ? { ...c, members: c.members.map((m) => { const r = D.units[m.book][m.pos]; return { ...m, num: r[0], fused: r[1], is_self: m.book === book && m.pos === pos }; }) } : null;
}
async function layer3() {
  if (D.l3 === undefined) {
    D.l3 = new Map();
    try { const f = await getJSON("hops_l3.json"); for (let i = 0; i < f.length; i += 5) D.l3.set(f[i] + "," + f[i + 1], [f[i + 2], f[i + 3], f[i + 4]].map((x) => (x == null ? null : x / 1e4))); } catch (e) { /* older export */ }
  }
  return D.l3;
}
function hopsOf(chain) {
  // A1: hop i is student = chain[i] <- teacher = chain[i+1] (collector's shaykh first)
  const out = [];
  for (let i = 0; i + 1 < chain.length; i++) {
    const s = chain[i], t = chain[i + 1];
    if (s == null || t == null) { out.push({ unbound: true }); continue; }
    const l = D.l3.get(s + "," + t);
    const prov = (D.teachers.get(s) || []).filter(([tt]) => tt === t).map(([, p]) => p);
    out.push({ p_link: l ? l[0] : null, hop_fidelity: l ? l[1] : null, honesty: l ? l[2] : null, graph_prov: prov });
  }
  return out;
}
async function verdicts(uid) { if (!D.verdicts) D.verdicts = unpackVerdicts(await getJSON("verdicts.json")); return D.verdicts[uid] || []; }
function inverted() {
  if (D.inv) return D.inv;
  D.inv = new Map(); D.bnCount = new Map();
  for (const b of D.books) D.units[b.book].forEach((r, p) => {
    const seen = new Set();
    for (const ch of r[6]) for (const x of ch) if (x != null && !seen.has(x)) { seen.add(x); if (!D.inv.has(x)) D.inv.set(x, []); D.inv.get(x).push([b.book, p]); }
    if (r[3] != null) D.bnCount.set(r[3], (D.bnCount.get(r[3]) || 0) + 1);
  });
  return D.inv;
}
const bookName = (b) => (D.books.find((x) => x.book === b) || {}).name_en || b;

// ---------------------------------------------------------- render bits
function latentBar(mean, sd) {
  if (mean == null) return '<span class="badge warn">no posterior</span>';
  const w = Math.max(2, Math.min(100, ((mean + 3) / 6) * 100));
  return `<span class="mini" title="mean ${num(mean)} ± ${num(sd)}"><i style="width:${w}%"></i></span> <bdi dir="ltr">${num(mean)}<span class="muted">±${num(sd)}</span></bdi>`;
}
// B8: the Companion badge follows the biographies (B7 audit), not the engine's mark. Same code in both builds.
// code: [badge, badge class, what to say where the engine's mark and the biographies differ]
const COMPANION = {
  companion: ["Companion", "", ""],
  companion_unmarked: ["Companion", "", "The engine does not treat this narrator as a Companion; the biographies do. The stored scores follow the engine."],
  not_companion: ["not a Companion", "warn", "The engine treats this narrator as a Companion; the biographies do not. The stored scores follow the engine."],
  not_a_person: ["not a person", "warn", "The engine treats this row as a Companion, but it is not a person's entry. The stored scores follow the engine."],
  disputed: ["not clearly a Companion", "", "The engine treats this narrator as a Companion; the biographies dispute it, or say only that the narrator lived in the Prophet's time. The stored scores follow the engine."],
  disputed_unmarked: ["not clearly a Companion", "", "The engine does not treat this narrator as a Companion; the biographies dispute it, or say only that the narrator lived in the Prophet's time. The stored scores follow the engine."],
  undecided: ["Companion: not confirmed", "warn", "The engine treats this narrator as a Companion; the check of the biographies found no clear statement. The stored scores follow the engine."],
};
const companionInfo = (code) => COMPANION[code] || ["", "", ""];
const isCompanion = (code) => code === "companion" || code === "companion_unmarked";
function companionBadge(code) {
  const [label, cls, note] = companionInfo(code);
  return label ? `<span class="badge ${cls}"${note ? ` title="${esc(note)}"` : ""}>${label}</span>` : "";
}
function companionLine(code) {
  const note = companionInfo(code)[2];
  return note ? `<p class="muted companion-note">${esc(note)}</p>` : "";
}
// end B8

function badges(n) {
  if (!n) return "";
  let b = "";
  b += companionBadge(n.companion_status);
  if (n.synthesis) b += '<span class="badge warn" title="Row synthesised from Taqrib cross-references (uid > 9830): thinner evidence">synthesis row</span>';
  if (n.post_key_ambiguous) b += '<span class="badge bad" title="Posterior key entry|header[:20] collides across rows">ambiguous posterior key</span>';
  if (n.mem_mean == null && !isCompanion(n.companion_status)) b += '<span class="badge warn">unfitted</span>';
  return b;
}
function scoreBar(u) {
  if (u.fused == null) return '<p class="muted">This unit has no fused score: its chain could not be fully bound, or it is not an isnad unit.</p>';
  const band = u.s05 != null ? `<div class="band" style="left:${100 * u.s05}%;width:${100 * (u.s95 - u.s05)}%" title="90% Monte-Carlo interval"></div>` : "";
  return `<div class="scorebar">${band}<div class="pin" style="left:calc(${100 * u.fused}% - 2px)"></div><div class="lbl" style="left:${100 * u.fused}%">${pct(u.fused)}</div></div>`;
}
// A10: links that go to the wrong man (B10, B11, D6, B13, B14, B15, B18, B22, B23, B28 and B31 audits, not canonical). Same code in both builds.
// kind: "name" (the written name cannot be his, B10), "namesake" (it could, but another is meant, B11), "probable" (the same, less certain),
// "kin" (the text has a word such as «his uncle», looked up as a name, D6), "nobody" (it has «a man», «that» or a piece of a sentence, B13, B15),
// "grandfather" (it has «his grandfather» or «his grandmother», and the row is another relative or a stranger, B14),
// "self" (the row opens with the person in the text, but is an entry about people whom that person does not name, B22)
// Does link i of a chain enter the stored score? (`used_part` in tools/audits/companion_effect.py)
function inScore(chain, i) {
  const from = chain.lastIndexOf(null) + 1, used = chain.slice(from);
  return i >= from && chain.length > 1 && chain.slice(0, from).every((x) => x == null) && used.length / chain.length >= 0.5 && used.some((x) => x !== used[0]);
}
const wrongAt = (ws, chain, link) => (ws || []).find((w) => w.chain === chain && w.link === link);
const WRONG_WHY = {
  name: "; this row is someone else.",
  namesake: "; the name could fit this row, but another person is meant.",
  probable: "; the name could fit this row, but another person is probably meant.",
  kin: "; that is a relative, not a name, but the engine looked the word up as a name.",
  nobody: "; that names nobody, but the engine looked the words up as a name.",
  grandfather: "; this row is not the grandfather or grandmother meant there.",
  self: "; this row opens with that person, but it is about people whom that person does not name.",
};
// A28: where the newer data on `main` sends the same name (B33); nothing where it was not compared or not judged there
const NEWER_SAYS = {
  likely: "This name goes to the likely person.",
  right: "This name goes to another row that fits.",
  same: "This name still goes to this row.",
  wrong: "This name goes to another wrong person.",
};
function newerLine(w) {
  if (!NEWER_SAYS[w.newer]) return "";
  return `<div class="muted" title="The main version of the project's data, which is newer than the data shown here. It can change again after this date. The chain and the score on this page are not changed."><span>In the newer data</span> (<bdi dir="ltr">${esc(w.newer_date)}</bdi>): <span>${NEWER_SAYS[w.newer]}</span></div>`;
}
const wrongBadge = (probable) => (probable ? '<span class="badge warn">probably wrong person</span>' : '<span class="badge bad">wrong person</span>');
function wrongCard(card, w, href) {
  if (!w) return card;
  const likely = w.likely_uid == null ? "" : `<div title="The man known by this name, the only row that fits it, or the only one that is a known teacher or student of his neighbours in the chain. A proposal, not confirmed."><span>Likely:</span> <a class="ar" dir="rtl" href="${href(w.likely_uid)}">${esc(w.likely_name)}</a></div>`;
  return `<div class="wrongcol">${card}<div class="wrongnote">${wrongBadge(w.kind === "probable")} <span>The text says</span> <b class="ar" dir="rtl">«${esc(w.written)}»</b><span>${WRONG_WHY[w.kind]}</span>${likely}${newerLine(w)}</div></div>`;
}
function wrongInScore(ws, chains, fused) {
  return fused == null ? 0 : (ws || []).filter((w) => inScore(chains[w.chain], w.link)).length;
}
function wrongScoreNote(ws, chains, fused) {
  const n = wrongInScore(ws, chains, fused);
  return n ? `<li><span>Links in this score marked as going to the wrong person:</span> <b>${n}</b> <span class="muted">(marked in the isnad below)</span></li>` : "";
}
function wrongLine(ws, chains, fused, candidate) {
  const total = chains.flat().filter((x) => x != null).length;
  if (!ws || !total) return "";
  const cand = candidate ? " <span>The candidate chain was not checked.</span>" : "";
  if (!ws.length) return `<p class="muted"><span>No link here is marked as wrong. A link can still be wrong: the checks do not find every mistake.</span>${cand}</p>`;
  const score = fused == null ? "This hadith has no stored score." : wrongInScore(ws, chains, fused) ? "The stored score still uses marked links." : "The stored score does not use the marked links.";
  const probable = ws.filter((w) => w.kind === "probable").length, sure = ws.length - probable;
  const says = [sure ? `<b>${sure} of ${total} links in the stored chains go to the wrong person.</b>` : "",
    probable ? `<b>${probable} of ${total} links in the stored chains probably go to the wrong person.</b>` : ""].filter(Boolean).join(" ");
  return `<p>${wrongBadge(!sure)} ${says} <span>${score}</span>
    <span class="muted">Links without a mark can be wrong too: the checks do not find every mistake.</span>${cand}</p>`;
}
function wrongSummary(w, units) {
  if (!w) return "";
  return `<p>${wrongBadge(w.probable === w.units)} <b>In ${w.units.toLocaleString("en")} of the ${units.toLocaleString("en")} hadiths linked to this row, at least one link to it is ${w.probable === w.units ? "probably " : ""}not meant for this person.</b>${w.probable && w.probable < w.units ? ` <span>In ${w.probable.toLocaleString("en")} of them this is only probable.</span>` : ""}
    <span>Written there most often:</span> ${w.names.map(([name, n]) => `<span class="ar wrongname" dir="rtl">«${esc(name)}»</span> <span class="muted">(${n.toLocaleString("en")})</span>`).join(" · ")}.
    <span class="muted">Where such a link enters a score, the stored score still uses this row. More of its links can be wrong: the checks do not find every mistake.</span></p>`;
}
// end A10
// B22: rows that are no person's own entry. The biographies end with entries for people whom a narrator leaves unnamed; such a row opens with that
// narrator and can hold several entries. Same code in both builds. r: { chain, link, written, kind, own_uid, own_name }
const sharedRow = (uid) => (uid >= 8141 && uid <= 8316) || (uid >= 11010 && uid <= 11020) || (uid >= 11029 && uid <= 11046);
const ROW_WHY = {
  entry: "This row is an entry for people whom a narrator leaves unnamed, and the person meant is one of them. The heading can name others.",
  only: "This row is about people whom this narrator does not name. The table has no entry of this narrator's own.",
  open: "This row is an entry for people whom a narrator leaves unnamed. Whether the person meant is one of them is not clear.",
};
function rowCard(card, r, href) {
  const own = r.own_uid == null ? "" : `<div><span>Own entry:</span> <a class="ar" dir="rtl" href="${href(r.own_uid)}">${esc(r.own_name)}</a></div>`;
  return `<div class="wrongcol">${card}<div class="wrongnote rownote"><span class="badge">shared entry</span> <span>The text says</span> <b class="ar" dir="rtl">«${esc(r.written)}»</b>. <span>${ROW_WHY[r.kind]}</span>${own}</div></div>`;
}
const sharedLine = (uid) => (sharedRow(uid) ? '<p><span class="badge warn">shared entry</span> <span>This row is no person\'s own entry. It is about people whom a narrator leaves unnamed; the heading opens with that narrator and can hold several such entries.</span></p>' : "");
// end B22
// A14: stored chains that end before the isnad of the text does (B16 audit, not canonical). Same code in both builds.
// s: { chain, names, from_heading }. The other four books were not checked. ms: the faults of A21; where one says that the isnad is over
// before the chain ends («run-on»), the names behind the last card belong to what follows the isnad, so the chain does not end too early.
const SHORT_BOOKS = ["bukhari", "muslim", "abudawud", "tirmidhi", "nasai", "ibnmajah", "ahmad"];
const shortAt = (ss, chain) => (ss || []).find((s) => s.chain === chain);
const nameList = (names) => `<bdi dir="rtl">${names.map((n) => `<b class="ar" dir="rtl">«${esc(n)}»</b>`).join("، ")}</bdi>`;
const SHORT_BADGE = '<span class="badge warn">chain ends too early</span>';
const SHORT_HEADING = "The last card comes from the section heading, not from the name read there, so one of these names may be in the chain after all.";
const runsOn = (ms, chain) => (ms || []).some((m) => m.chain === chain && m.kind === "run-on");
const chainStart = (ms, chain) => ((ms || []).some((m) => m.chain === chain && m.kind === "start") ? "first name the engine read" : "collector's shaykh");
const chainEnd = (s, over) => (over || (s && !s.from_heading) ? "last name the engine read" : "Companion");
function shortEnd(s, over) {
  if (!s) return "";
  if (over) return `<div class="shortend"><span>After the end of the isnad the text goes on with:</span> ${nameList(s.names)}. <span>The engine stopped here.</span></div>`;
  return `<span class="arrow">←</span><div class="shortend">${SHORT_BADGE} <span>The text goes on:</span> ${nameList(s.names)}. <span>The engine stopped here.</span>${s.from_heading ? ` <span class="muted">${SHORT_HEADING}</span>` : ""}</div>`;
}
// the short chains that the stored score uses
function shortInScore(ss, chains, fused) {
  return fused == null ? [] : (ss || []).filter((s) => inScore(chains[s.chain], chains[s.chain].length - 1));
}
// the names a score leaves out, each once; not the last one where the section heading may have supplied him
function shortNames(ss, chains, fused, ms) {
  return [...new Set(shortInScore(ss, chains, fused).filter((s) => !runsOn(ms, s.chain)).flatMap((s) => (s.from_heading ? s.names.slice(0, -1) : s.names)))];
}
function shortScoreNote(ss, chains, fused, ms) {
  const n = shortNames(ss, chains, fused, ms).length;
  return n ? `<li><span>Names at the end of the isnad that this score leaves out:</span> <b>${n}</b> <span class="muted">(shown at the end of the chain below)</span></li>` : "";
}
function shortLine(ss, chains, book, ms) {
  if (!ss || !chains.length) return "";
  if (!SHORT_BOOKS.includes(book)) return '<p class="muted"><span>Whether a chain ends too early or leaves a name out was not checked for this book.</span></p>';
  const rest = '<span class="muted">A chain without this mark can be too short as well.</span>';
  const n = ss.filter((s) => !runsOn(ms, s.chain)).length;
  if (!n) return `<p class="muted"><span>No chain here is marked as ending too early.</span> ${rest}</p>`;
  return `<p>${SHORT_BADGE} <b>${n} of ${chains.length} stored chains stop before the isnad in the text does.</b> ${rest}</p>`;
}
// end A14
// A21: faults of reading at the start of a stored chain or inside it (B19 audit, not canonical). Same code in both builds.
// m: { chain, link, kind, names }; link is the card before the place, -1 before the first card. The names are no cards: the engine never looked them up.
// kind: [badge, what happened, what the names are, what the engine did]
const MIDDLE = {
  start: ["first name missing", "", "The route begins with:", "The engine started after that."],
  gap: ["name left out", "", "The text has here:", "The engine passed over that."],
  joined: ["two routes joined", "A new route begins here: the person before did not hear it from the person after.", "Left out here:", ""],
  "run-on": ["isnad is over", "The isnad ends here at the latest: what follows is no part of it.", "Left out here:", ""],
};
function middleNote(m) {
  const [badge, what, label, then] = MIDDLE[m.kind];
  return `<div class="shortend midnote"><span class="badge warn">${badge}</span>${what ? ` <span>${what}</span>` : ""}${m.names.length ? ` <span>${label}</span> ${nameList(m.names)}.` : ""}${then ? ` <span>${then}</span>` : ""}</div>`;
}
function middleText(m) {
  const [badge, what, label, then] = MIDDLE[m.kind];
  return [`**${badge[0].toUpperCase()}${badge.slice(1)}:**`, what, m.names.length ? `${label} ${m.names.map((x) => `«${x}»`).join("، ")}.` : "", then].filter(Boolean).join(" ");
}
const middleAt = (ms, chain, link) => (ms || []).find((m) => m.chain === chain && m.link === link);
// The cards with the notes between them. No arrow leads over a place where nobody heard from the next card.
function joinCards(cards, at) {
  const arrow = '<span class="arrow">←</span>';
  return cards.map((card, i) => {
    const m = at && at(i - 1);
    if (!m) return (i ? arrow : "") + card;
    return m.kind === "start" ? middleNote(m) + arrow + card : m.kind === "gap" ? arrow + middleNote(m) + arrow + card : middleNote(m) + card;
  }).join("");
}
// the faults inside the part of a chain that the stored score uses
function middleInScore(ms, chains, fused) {
  return fused == null ? [] : (ms || []).filter((m) => inScore(chains[m.chain], m.link + 1));
}
function middleScoreNote(ms, chains, fused) {
  const n = middleInScore(ms, chains, fused).length;
  return n ? `<li><span>Faults of reading in the chains this score uses:</span> <b>${n}</b> <span class="muted">(marked in the isnad below)</span></li>` : "";
}
function middleLine(ms, chains, book) {
  if (!ms || !chains.length || !SHORT_BOOKS.includes(book)) return "";
  const n = new Set(ms.map((m) => m.chain)).size;
  if (!n) return '<p class="muted"><span>No chain here is marked as starting late, leaving a name out, joining two routes or running on after the isnad.</span> <span>A chain without these marks can have such a fault as well.</span></p>';
  return `<p><span class="badge warn">fault of reading</span> <b>${n} of ${chains.length} stored chains do not follow the text at the start or inside.</b> <span class="muted">The marks were set by a program; about one in twelve can be wrong. The stored chains and scores are unchanged.</span></p>`;
}
// end A21
// A22: why a man is the chain low point. Reliability only falls towards the collector (audit B4), so it is nearly always the first name the engine linked.
// That is the collector's shaykh only where the chain has its first man (B19). Same code in both builds. The kinds stand in the order in which one is
// chosen when the man stands in several chains of the score.
const LOW_WHY = {
  shaykh: "the collector's shaykh by construction, not a judgement on him",
  first: "the first name the engine read, by construction, not a judgement on him; the collector's shaykh is missing",
  linked: "the first name the engine could link, by construction, not a judgement on him; a name before him has no narrator",
  other: "not a judgement on him",
};
// chain: uids or narrators, null where a name is not resolved; late: the mark «first name missing», if the chain has it
const lowKind = (chain, i, late) => (i ? (chain.slice(0, i).every((x) => x == null) ? "linked" : "other") : late ? "first" : "shaykh");
function lowPlace(ms, chains, uid) {
  const kinds = chains.flatMap((c, i) => c.flatMap((x, j) => (x === uid && inScore(c, j) ? [lowKind(c, j, middleAt(ms, i, -1))] : [])));
  return Object.keys(LOW_WHY).find((k) => kinds.includes(k)) || "other";
}
const lowBadge = (kind) => `<b style="color:var(--low)" title="Lowest cumulative reliability in the chain: ${LOW_WHY[kind]} (audit B4).">chain low point</b><br>`;
const lowNote = (kind) => `<span class="muted">(lowest cumulative reliability; ${LOW_WHY[kind]})</span>`;
// end A22

function chainHtml(chain, bn, raw, wrong, short, faultAt, over) {
  const rawLine = (i) => (raw ? `<div class="raw ar" dir="rtl" title="name as read in the text">${esc(raw[i] || "—")}</div>` : "");
  return `<div class="chain">${joinCards(chain.map((x, i) => {
    if (x == null) return `<div class="node unbound"><div class="nm">?</div>${rawLine(i)}<div class="meta">unbound link: name not resolved to a narrator</div></div>`;
    const n = narrator(x), isBn = x === bn;
    const card = `<a class="node ${isBn ? "bn" : ""}" href="#narrator-${x}" style="text-decoration:none;color:inherit">
      <div class="nm ar" dir="rtl">${esc(n.name)}</div>${rawLine(i)}
      <div class="meta">${isBn ? lowBadge(lowKind(chain, i, faultAt && faultAt(-1))) : ""}memory ${latentBar(n.mem_mean, n.mem_sd)}<br>honesty ${latentBar(n.hon_mean, n.hon_sd)}<br>${n.death ? "d. " + esc(n.death) + " AH " : ""}${badges(n)}</div></a>`;
    const w = wrong && wrong(i);
    return (w && ROW_WHY[w.kind] ? rowCard : wrongCard)(card, w, (u) => `#narrator-${u}`);
  }), faultAt)}${shortEnd(short, over)}</div>`;
}
// A6: evidence card export (JSON + Markdown download, permalink). The card is
// self-contained: score, interval, chains with each narrator's critics' words.
function cardMarkdown(c) {
  const p = (x) => (x == null ? "—" : (100 * x).toFixed(1) + "%");
  const f = (x) => (x == null ? "—" : Number(x).toFixed(2));
  const L = [];
  L.push(`# ${c.book_name} ${c.printed_number} — evidence card`, "");
  L.push(`> ${c.note}`, "");
  L.push(`- **Book:** ${c.book_name} (${c.book_name_ar}), printed no. ${c.printed_number}, position ${c.position + 1}`);
  L.push(`- **Chain score:** ${p(c.score.fused)}${c.score.percentile_in_book != null ? ` (higher than ${c.score.percentile_in_book}% of this book)` : ""}`);
  L.push(`- **Routes:** ${c.score.chains_found ?? 0} found, ${c.score.chains_used ?? 0} used; best single route ${p(c.score.best_single_route)}`);
  L.push(`- **90% interval:** ${c.interval_90 ? `${p(c.interval_90.s05)} – ${p(c.interval_90.s95)}` : "not computed for this unit"}`);
  if (c.tahdhib_core) L.push(`- **Tahdhib-core score:** ${p(c.tahdhib_core.score)}${c.tahdhib_core.post_horizon_hops ? ` (after trimming ${c.tahdhib_core.post_horizon_hops} post-horizon hop(s))` : ""}`);
  if (c.weakest_link) L.push(`- **Chain low point** (lowest cumulative reliability; ${LOW_WHY[lowPlace((c.chain_faults || {}).faults, (c.chains || []).map((ch) => ch.map((n) => n && n.uid)), c.weakest_link.uid)]}): ${c.weakest_link.name} (uid ${c.weakest_link.uid})`);
  if (c.corroboration) L.push(`- **Corroboration:** cluster ${c.corroboration.cluster}, cluster score ${p(c.corroboration.cluster_score)} vs best single book ${p(c.corroboration.best_single_book)}; ${c.corroboration.members.map((m) => `${m.book} ${m.printed_number}`).join(", ")}`);
  if (c.corroboration_proposal) { const k = c.corroboration_proposal; L.push(`- **Rebuilt corroboration (proposal, not canonical):** cluster score ${p(k.cluster_score)} vs best single book ${p(k.best_single_book)}; ${k.members.map((m) => `${m.book} ${m.printed_number}${m.chains_suspect ? " (chain in doubt)" : ""}`).join(", ")}`); }
  if (c.wrong_links) L.push(`- **Links to the wrong person:** ${c.wrong_links.links.length} (marked below; other links can be wrong too). The stored chains and scores are unchanged.`);
  const faults = (c.chain_faults || {}).faults, early = ((c.short_chains || {}).chains || []).filter((s) => !runsOn(faults, s.chain)).length;
  if (early) L.push(`- **Chains that end too early:** ${early} of ${c.chains.length} (the names left out stand below the chain). The stored chains and scores are unchanged.`);
  if (faults) L.push(`- **Chains that do not follow the text at the start or inside:** ${new Set(faults.map((m) => m.chain)).size} of ${c.chains.length} (marked below). The stored chains and scores are unchanged.`);
  L.push(`- **Permalink:** ${c.permalink}`, "");
  const cp = c.chapter_proposal, badChapter = cp && (cp.stored_chapter === "page_order" || cp.stored_chapter === "heading_not_read");
  if (cp && CHAPTER_OTHER[cp.stored_chapter]) L.push(`> ${CHAPTER_OTHER[cp.stored_chapter]}`, "");
  if (c.text && c.text.body) L.push("## Text", "", c.text.section ? `*${c.text.section}*${badChapter ? " (chapter as stored; wrong)" : ""}` : "",
    cp && cp.chapter ? `Right chapter (proposal, not canonical${cp.place_inferred ? "; place inferred" : ""}): *${cp.chapter}*` : "", c.text.body, "");
  (c.chains || []).forEach((ch, i) => {
    L.push(`## Chain ${i + 1} (${middleAt(faults, i, -1) ? "from the first name the engine read" : "collector's shaykh first"})`, "");
    if (middleAt(faults, i, -1)) L.push(middleText(middleAt(faults, i, -1)), "");
    ch.forEach((n, j) => {
      const fault = middleAt(faults, i, j - 1);
      if (j && fault) L.push(`   - ${middleText(fault)}`);
      if (!n) { L.push(`${j + 1}. *(unbound link: name not resolved to a narrator)*`); return; }
      const tags = [companionInfo(n.companion_status)[0], n.synthesis_row ? "synthesis row" : "", n.memory[0] == null && !n.companion ? "unfitted" : ""].filter(Boolean).join(", ");
      L.push(`${j + 1}. **${n.name}** (uid ${n.uid}${n.death_ah ? `, d. ${n.death_ah} AH` : ""}${tags ? `; ${tags}` : ""})`);
      L.push(`   - memory ${f(n.memory[0])} ± ${f(n.memory[1])}, honesty ${f(n.honesty[0])} ± ${f(n.honesty[1])}, ${n.critic_observations} critic observation(s)`);
      const wl = wrongAt((c.wrong_links || {}).links, i, j);
      if (wl) L.push(`   - **${wl.kind === "probable" ? "Probably wrong person" : "Wrong person"}:** the text says «${wl.written}»${WRONG_WHY[wl.kind]}${wl.likely_uid != null ? ` Likely: ${wl.likely_name} (uid ${wl.likely_uid}; a proposal).` : ""}${NEWER_SAYS[wl.newer] ? ` In the newer data (main, ${wl.newer_date}): ${NEWER_SAYS[wl.newer]}` : ""}`);
      const rn = wrongAt((c.row_notes || {}).links, i, j);
      if (rn) L.push(`   - **Shared entry:** the text says «${rn.written}». ${ROW_WHY[rn.kind]}${rn.own_uid != null ? ` Own entry: ${rn.own_name} (uid ${rn.own_uid}).` : ""}`);
      if (companionInfo(n.companion_status)[2]) L.push(`   - ${companionInfo(n.companion_status)[2]}`);
      if (n.also_holds) L.push(`   - **This row also holds the biography of:** ${n.also_holds.map((m) => m.name + (m.uid == null ? "" : ` (uid ${m.uid})`)).join(" · ")}`);
      if (n.counted_twice) L.push(`   - **Counted more than once:** ${n.counted_twice.map((t) => `${t.man} (${t.names.map((x) => `«${x}»`).join("، ")})`).join(" · ")}`);
      (n.verdicts || []).slice(0, 12).forEach((v) => L.push(`   - ${v.critic}: «${(v.words || []).join("، ")}»${(v.reading || []).length ? ` [${v.reading.join(", ")}]` : ""}${(v.misread || []).map((m) => ` **«${m.word}» ${byAnother(m) ? "stored under the wrong critic" : "misread"}.** ${misreadText(m)}`).join("")}${(v.critic_is || []).map((x) => ` **Critic's name.** ${criticIsText(x)}`).join("")}`));
      if ((n.verdicts || []).length > 12) L.push(`   - … ${n.verdicts.length - 12} more verdict(s) in the JSON card`);
    });
    const sh = shortAt((c.short_chains || {}).chains, i);
    if (sh) L.push("", `**${runsOn(faults, i) ? "After the end of the isnad the text goes on with" : "The stored chain stops here; the text goes on"}:** ${sh.names.map((x) => `«${x}»`).join("، ")}.${sh.from_heading && !runsOn(faults, i) ? " " + SHORT_HEADING : ""}`);
    L.push("");
  });
  if (c.candidate_chain_proposal) {
    const k = c.candidate_chain_proposal;
    L.push("## Candidate chain (Track K proposal, not canonical)", "", `Score with the same code: ${p(k.score)}.`, "");
    (k.chains || []).forEach((ch, i) => L.push(`${i + 1}. ` + ch.map((x) => (x.uid == null ? `? («${x.text_name || ""}»)` : `${x.name} [«${x.text_name || ""}»]`)).join(" ← ")));
    const miss = (k.chain_check || {}).missing_canon || [];
    if (miss.length) L.push("", `Names in the text that the canonical chain does not carry: ${miss.join("، ")}`);
    L.push("");
  }
  L.push("---", `Source: ${c.canonical_stack || "frozen canonical stack"}. Schema ${c.schema}.`);
  return L.filter((x) => x !== undefined).join("\n");
}
function downloadText(name, text, mime) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([text], { type: mime + ";charset=utf-8" }));
  a.download = name; document.body.appendChild(a); a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500);
}
const CARD_BAR = `<div class="row cardbar"><span class="muted">Evidence card:</span>
  <button class="ghost" id="card-link" title="Copy a permanent link to this exact unit">Copy permalink</button>
  <button class="ghost" id="card-json">Download JSON</button><button class="ghost" id="card-md">Download Markdown</button>
  <span class="muted" id="card-msg"></span></div>`;
function bindCard(getCard, permalink, slugName) {
  const msg = (t) => { const m = document.getElementById("card-msg"); if (m) m.textContent = t; };
  const el = (id) => document.getElementById(id);
  if (!el("card-link")) return;
  el("card-link").onclick = async () => {
    const url = location.href.split("#")[0] + permalink;
    try { await navigator.clipboard.writeText(url); msg("Link copied."); } catch (e) { msg(url); }
  };
  el("card-json").onclick = async () => { const c = await getCard(); downloadText(`${slugName}.json`, JSON.stringify(c, null, 1), "application/json"); msg("JSON card downloaded."); };
  el("card-md").onclick = async () => { const c = await getCard(); downloadText(`${slugName}.md`, cardMarkdown(c), "text/markdown"); msg("Markdown card downloaded."); };
}
const CARD_NOTE = "Research instrument, not a ruling. The score is the engine's estimate that the chain transmitted the report faithfully under the stated model. It is not a sahih/da'if grade.";
const WRONG_STATUS = "B10, B11, D6, B13, B14, B15, B18, B22, B23, B28 and B31 checks, not canonical. kind «name»: the written name cannot be the name of the row it is linked to. «namesake»: it could, but another person is meant. «probable»: the same, less certain. «kin»: a word such as «his uncle», looked up as a name. «nobody»: the same for words that name nobody, such as «a man», «that» or a piece of a sentence. «grandfather»: the text says «his grandfather» or «his grandmother», and the row is someone else. «self»: the row opens with the person in the text, but is about people whom that person does not name. chain and link count from 0. Links that are not listed can be wrong too; likely_uid is a proposal. «newer»: where the newer data on `main` (commit of newer_date) sends the same name beside the same man: «likely» to likely_uid, «right» to another row that fits, «same» still to this row, «wrong» to another wrong person; null: not compared or not judged.";
const ROW_STATUS = "B17 and B22 audits, not canonical. The row of this link is an entry for people whom a narrator leaves unnamed. kind «entry»: the person in the text is one of them; own_uid is that person's own row, where there is one. «only»: the row opens with the person in the text, and the table has no row of that person's own. «open»: not clear. chain and link count from 0. Links that go to such a row wrongly are in wrong_links.";
const SHORT_STATUS = "B16 audit, not canonical. The stored chain stops there; names: the names the text goes on with, found by a program, spelling simplified. from_heading: the last person of the stored chain comes from the section heading of the Musnad, not from the name read there, so one of the names may be in the chain after all. chain counts from 0. Where chain_faults has a «run-on» for the chain, the names stand after the end of the isnad. A chain that is not listed can be too short as well.";
const MIDDLE_STATUS = "B19 audit, not canonical. Places where the stored chain does not follow the text; names: the names left out there, found by a program, spelling simplified, not looked up. link: the narrator before the place, -1 before the first; chain and link count from 0. kind «start»: the first names are missing. «gap»: a name is left out. «joined»: a new route begins there. «run-on»: the isnad is over there at the latest, and the narrators after it are no part of it. About one mark in twelve can be wrong, and a chain that is not listed can have a fault as well.";
const MISREAD_STATUS = "B21 and A23 audits, not canonical. misread: a word of this verdict that the source does not say of this narrator; source: the sentence. kind «denied»: the sentence denies the word. «inside»: the word is part of a longer phrase. «doubted»: the critic doubts it. «others»: it is not said of him. «asked»: it stands in a question that was answered otherwise. «named»: it is said of meant. «man»: the sentence stands in the biography of meant, which the engine joined to this row. A24 (B25 audit): «piece»: the letters stand inside another word. A27 (B30 audit): the words are said of him, but by the critic in meant and not by the one they are stored under; source is the passage from the stored critic on. «critic»: another critic is quoted there. «asker»: the stored critic asked or reported, and meant answered. «joined»: the engine joined several names into one critic. In a new sample of 60 (B36) the name in meant was right every time; a few others can still be wrong. A29 (B34 audit): the word is no verdict on him. «month»: it is the month Dhu al-Hijja. «pilgrimage»: it means a pilgrimage or a year. «namesake»: the words introduce another man of the same name. «story»: the word belongs to what is being told. «name»: it is part of a name. «argument»: it means an argument. «hadith»: it is said of a hadith. «sense»: it has another meaning. «open»: it stands in a question that was not answered with yes. Some words of this audit have the kinds «others», «denied» and «piece». book: the book in which the sentence stands, where it is not the Tahdhib. made 1: the row was put together from several books by name, so the verdict may be about another man. also_holds (B26 audit): the men whose biographies the engine joined to this row; uid: the man's own row, where there is one; companion_mark: the engine's Companion mark comes from words about him. The stored values were not changed. A verdict without such a mark can be wrong too.";
const NAMES_STATUS = "B35 audit, not canonical. critic_is: who is meant by the name a verdict stands under, where that is not one critic's usual name; men: his usual name; words: null, or the words it holds for. kind «spelling»: another name of the critic. «pupil»: a pupil is named before his teacher, whose words these are. «several»: several critics in one name. «second»: two names run together, and the words are the second man's. «father»: «his father», quoted by his son. «passage»: only the passage shows who it is. «speaker»: the passage shows that the man in men says it. «unnamed»: the source names nobody. «unclear»: not settled. «unknown»: somebody the table of critics does not know. «none»: no verdict of a critic. counted_twice: critics whom the model counts more than once on this narrator, with the names they stand under. One reader settled the names, and a few can be wrong. The stored values were not changed.";
async function cardNarrator(uid) {
  if (uid == null) return null;
  const n = narrator(uid); if (!n) return null;
  const vs = await verdicts(uid), marks = await misreadOf(uid), men = await otherMenOf(uid), critics = await criticNamesOf(uid);
  const misread = (i) => { const ms = misreadAt(marks, i).map(({ word, kind, source, meant, book, made }) => ({ word, kind, source, meant, book, made })); return ms.length ? { misread: ms } : {}; };
  const meant = (i) => { const xs = criticIsAt(critics.names, i).map(({ words, kind, men: who }) => ({ words, kind, men: who })); return xs.length ? { critic_is: xs } : {}; };
  return { uid, name: n.name, death_ah: n.death, companion: isCompanion(n.companion_status), companion_status: n.companion_status, companion_engine_mark: !!n.is_sahabi, synthesis_row: uid > 9830, memory: [n.mem_mean, n.mem_sd], honesty: [n.hon_mean, n.hon_sd],
    critic_observations: n.n_obs || 0, ...(men.length ? { also_holds: men.map((m) => ({ name: m.name, uid: m.row, companion_mark: !!m.companion })) } : {}), ...(critics.twice.length ? { counted_twice: critics.twice } : {}), verdicts: vs.map((g, i) => ({ critic: g[0], words: g[1], reading: g[2], scope: g[3], ...misread(i), ...meant(i) })) };
}
async function buildCard(book, pos) {
  const u = unit(book, pos); const [section, body, note] = (await texts(book))[pos] || ["", ""];
  const b = D.books.find((x) => x.book === book) || {};
  await layer3();
  const card = { schema: "hadith-explorer-card/2", note: CARD_NOTE, canonical_stack: D.meta.canonical_stack, book, book_name: b.name_en || book, book_name_ar: b.name_ar || "",
    printed_number: u.num, position: pos, permalink: `#hadith-${slug(book)}-p${pos}`,
    score: { fused: u.fused, best_single_route: u.best_single, chains_found: u.n_chains, chains_used: u.n_used, percentile_in_book: u.percentile != null ? +u.percentile : null },
    interval_90: u.s05 != null ? { s05: u.s05, s50: null, s95: u.s95 } : null,
    tahdhib_core: u.score_core != null ? { score: u.score_core, post_horizon_hops: u.hops } : null,
    weakest_link: await cardNarrator(u.bottleneck), chains: [], hops: u.chains.map((ch) => hopsOf(ch)), text: { section, body, note: note || null } };
  for (const ch of u.chains) { const row = []; for (const x of ch) row.push(await cardNarrator(x)); card.chains.push(row); }
  const ch = await chapterOf(book, pos);
  if (ch) card.chapter_proposal = { status: "R14 proposal, not canonical", stored_chapter: ch.state, chapter: ch.chapter, place_inferred: ch.chapter != null && !ch.sure };
  const wl = await wrongOf(book, pos);
  if (wl && wl.length) card.wrong_links = { status: WRONG_STATUS, links: wl };
  const rs = await rowNotesOf(book, pos);
  if (rs && rs.length) card.row_notes = { status: ROW_STATUS, links: rs };
  const sh = await shortOf(book, pos);
  if (sh && sh.length) card.short_chains = { status: SHORT_STATUS, chains: sh };
  const ms = await middleOf(book, pos);
  if (ms && ms.length) card.chain_faults = { status: MIDDLE_STATUS, faults: ms };
  if (card.chains.flat().some((n) => n && (n.also_holds || n.verdicts.some((v) => v.misread)))) card.misread_status = MISREAD_STATUS;
  if (card.chains.flat().some((n) => n && (n.counted_twice || n.verdicts.some((v) => v.critic_is)))) card.critic_names_status = NAMES_STATUS;
  const cl = await clusterOf(book, pos);
  if (cl && !cl.ambiguous) card.corroboration = { cluster: cl.cluster, cluster_score: cl.fused, best_single_book: cl.best_single, members: cl.members.map((m) => ({ book: m.book, printed_number: m.num, score: m.fused, status: m.status })) };
  const pc = await proposedOf(book, pos);
  if (pc) card.corroboration_proposal = { status: "R9 proposal, not canonical", cluster_score: pc.fused, best_single_book: pc.best_single, members: pc.members.map((m) => ({ book: m.book, printed_number: m.num, position: m.pos, score: m.fused, chains_suspect: m.suspect })) };
  const c = await candidate(book, pos, u.num);
  if (c) card.candidate_chain_proposal = { status: "Track K proposal, not canonical", score: c.fused, chain_check: c.check,
    chains: c.chains.map((ch, i) => ch.map((x, j) => ({ uid: x, name: x != null ? narrator(x).name : null, text_name: (c.names[i] || [])[j] ?? null }))) };
  return card;
}
// A5: calibration & benchmark view (display only; the Taqrib grade is held out)
function calibrationHtml(cal) {
  if (!cal) return '<p class="muted">Rebuild the index to see this page (explorer/build_index.py).</p>';
  const iv = cal.intervals.slice().sort((a, b) => b.width_p50 - a.width_p50);
  const mx = Math.max(...iv.map((r) => r.width_p90 || 0), 0.01);
  const bar = (r) => `<span class="ivbar"><i style="left:${100 * r.width_p10 / mx}%;width:${100 * (r.width_p90 - r.width_p10) / mx}%"></i><b style="left:${100 * r.width_p50 / mx}%"></b></span>`;
  const t = cal.taqrib, W = 520, x = (m) => 20 + ((Math.max(-3, Math.min(3, m)) + 3) / 6) * (W - 40);
  const box = (r) => r.p50 == null ? "" : `<svg viewBox="0 0 ${W} 22" width="${W}" style="max-width:100%"><line x1="${x(r.p10)}" x2="${x(r.p90)}" y1="11" y2="11" stroke="currentColor" opacity=".45"/>
    <rect x="${x(r.p25)}" y="4" width="${Math.max(1, x(r.p75) - x(r.p25))}" height="14" fill="var(--accent, #2f7d4f)" opacity=".35"/><line x1="${x(r.p50)}" x2="${x(r.p50)}" y1="2" y2="20" stroke="currentColor" stroke-width="2"/>
    <line x1="${x(0)}" x2="${x(0)}" y1="0" y2="22" stroke="currentColor" opacity=".2" stroke-dasharray="2 2"/></svg>`;
  return `<h2>Calibration &amp; benchmark</h2>
  <h3>How wide are the score intervals? (Item G)</h3>
  <p class="muted">For a stratified sample of units, the engine re-scored each chain 200 times, drawing every narrator's parameters from their posteriors. The 90% band (S_05 to S_95) shows how much the score depends on uncertain narrator evidence. Wide bands mean thin or conflicting biographies.</p>
  <div class="tblwrap"><table><tr><th>Book</th><th>units</th><th>median width</th><th>p10 – p90 (dot = median)</th><th>median |S_50 − score|</th></tr>
  ${iv.map((r) => `<tr><td>${esc(bookName(r.book))}</td><td>${r.n}</td><td>${num(r.width_p50, 3)}</td><td>${bar(r)} <span class="muted">${num(r.width_p10, 3)} – ${num(r.width_p90, 3)}</span></td><td>${num(r.median_abs_s50_minus_fused, 3)}</td></tr>`).join("")}</table></div>
  <h3>Memory posterior vs Ibn Ḥajar's Taqrīb grade <span class="badge" title="Held-out benchmark: never used to fit the model">held out</span></h3>
  <p class="muted">The Taqrīb grade was <b>never used to fit the model</b>, so it is an independent check. Each row groups narrators by Ibn Ḥajar's rank and shows the spread of the engine's memory (ḍabṭ) posterior: whiskers p10–p90, box p25–p75, line = median, dashed line = 0 on the latent scale (−3…+3). If the engine agrees with Ibn Ḥajar, the boxes move left down the table.</p>
  <div class="tblwrap"><table><tr><th>Taqrīb rank</th><th>graded</th><th>with posterior</th><th>median</th><th>memory posterior (−3 … +3)</th></tr>
  ${t.ranks.map((r) => `<tr><td dir="rtl" class="ar">${r.rank}. ${esc(r.label)}</td><td>${r.n_graded}</td><td>${r.n_posterior}</td><td>${num(r.p50)}</td><td>${box(r)}</td></tr>`).join("")}</table></div>
  <p>Spearman correlation between rank (2 = strongest … 12 = weakest) and memory posterior: <b>${num(t.spearman_rank_vs_memory, 3)}</b> over ${t.pairs.toLocaleString()} narrators. Negative means agreement.</p>
  <p class="muted"><span>This is every graded narrator with a posterior, not the frozen benchmark cohort (results/frozen_cohort_keys.json) behind the project's 0.708 headline. The two numbers are not comparable. Re-measured from the stored files, the headline is 0.708 over 1,391 well-documented narrators (docs/proposals/taqrib_spearman.md).</span> <span>${t.unranked} of ${t.graded.toLocaleString()} grade phrases fit no rank and are left out.</span> <span>Companions (rank 1) are shown but not in the correlation. These are narrator grades, not hadith grades: no ṣaḥīḥ/ḍaʿīf label is implied.</span></p>`;
}

// A4: narrator ego-network (teachers right, students left), plain SVG, no libraries.
// Labels use direction="rtl", under which text-anchor "end" is the left edge.
// Node fill = memory posterior (latent scale −3…+3; grey = no posterior). Edge colour = graph provenance.
const PROV_COL = { reciprocal: "#2f7d4f", teachers_only: "#3b6fb6", students_only: "#8a5cb8", legacy_carry: "#9a8f80",
  kin_resolved: "#c07a1a", list_resolved: "#1f8f9a", surgical_patch: "#c0392b" };
function memColour(m) {
  if (m == null) return "#b9b9b9";
  const t = Math.max(0, Math.min(1, (m + 3) / 6));            // 0 = weak … 1 = strong
  const a = [190, 83, 42], b = [214, 170, 60], c = [47, 125, 79];  // red → amber → green
  const mix = (p, q, u) => p.map((x, i) => Math.round(x + (q[i] - x) * u));
  const [r, g, bb] = t < 0.5 ? mix(a, b, t * 2) : mix(b, c, (t - 0.5) * 2);
  return `rgb(${r},${g},${bb})`;
}
const RING = "#2b7de9";   // B8: a Companion in the network
function egoSvg(center, teachers, students, href, cap = 24) {
  const pick = (xs) => xs.slice().sort((x, y) => (y.n || 0) - (x.n || 0)).slice(0, cap);
  const T = pick(teachers), S = pick(students);
  const rowH = 22, W = 900, top = 30, rows = Math.max(T.length, S.length, 1);
  const H = top + rows * rowH + 20, cx = W / 2, cy = top + (rows * rowH) / 2;
  const xT = W - 250, xS = 250;                                   // RTL: teachers right, students left
  const yAt = (i, n) => top + (rows - n) * rowH / 2 + i * rowH + rowH / 2;
  const short = (s) => esc(String(s || "").split(/[،,(]/)[0].split(" ").slice(0, 5).join(" ")).slice(0, 34);
  const edge = (x, y, p) => `<path d="M${cx},${cy} C${(cx + x) / 2},${cy} ${(cx + x) / 2},${y} ${x},${y}" fill="none" stroke="${PROV_COL[p] || "#999"}" stroke-width="1.4" opacity=".75"><title>${esc(provTip(p))}</title></path>`;
  const node = (d, x, y, side) => `<a href="${href(d.uid)}"><circle cx="${x}" cy="${y}" r="6" fill="${memColour(d.mem)}" stroke="${isCompanion(d.comp) ? RING : "#555"}" stroke-width="${isCompanion(d.comp) ? 2.5 : 0.6}"><title>${esc(d.name)}${companionInfo(d.comp)[0] ? " · " + companionInfo(d.comp)[0] : ""} · memory ${d.mem == null ? "—" : d.mem.toFixed(2)} · ${esc(provTip(d.prov))}</title></circle>
    <text x="${side === "T" ? x + 10 : x - 10}" y="${y + 4}" font-size="12" text-anchor="${side === "T" ? "end" : "start"}" direction="rtl" class="ar" fill="currentColor">${short(d.name)}</text></a>`;
  const parts = [];
  T.forEach((d, i) => parts.push(edge(xT, yAt(i, T.length), d.prov)));
  S.forEach((d, i) => parts.push(edge(xS, yAt(i, S.length), d.prov)));
  T.forEach((d, i) => parts.push(node(d, xT, yAt(i, T.length), "T")));
  S.forEach((d, i) => parts.push(node(d, xS, yAt(i, S.length), "S")));
  const legend = Object.entries(PROV_COL).map(([k, v]) => `<span style="white-space:nowrap"><i style="display:inline-block;width:14px;height:3px;background:${v};vertical-align:middle"></i> ${codeTag(PROV, k)}</span>`).join(" · ");
  return `<div class="ego"><svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="teacher and student network">
    <text x="${xT}" y="16" font-size="12" fill="currentColor" opacity=".7">teachers (${teachers.length}${teachers.length > T.length ? `, ${T.length} most-used shown` : ""})</text>
    <text x="${xS}" y="16" font-size="12" text-anchor="end" fill="currentColor" opacity=".7">students (${students.length}${students.length > S.length ? `, ${S.length} most-used shown` : ""})</text>
    ${parts.join("")}
    <circle cx="${cx}" cy="${cy}" r="11" fill="${memColour(center.mem)}" stroke="${isCompanion(center.comp) ? RING : "#222"}" stroke-width="${isCompanion(center.comp) ? 3 : 1.2}"><title>${esc(center.name)}${companionInfo(center.comp)[0] ? " · " + companionInfo(center.comp)[0] : ""}</title></circle>
    <text x="${cx}" y="${cy - 16}" font-size="13" font-weight="700" text-anchor="middle" direction="rtl" class="ar" fill="currentColor">${short(center.name)}</text></svg>
    <div class="muted" style="font-size:.8rem">Node colour: memory posterior (red weak → green strong; grey = no posterior). Edge colour: graph provenance — ${legend}. Most-used = appears in most chains. <span>Blue ring: Companion.</span></div></div>`;
}

// A2: corroboration panel (matn cluster across the eleven books)
const BOOK_EN = { bukhari: "Bukhari", muslim: "Muslim", abudawud: "Abu Dawud", tirmidhi: "Tirmidhi", nasai: "Nasa'i", ibnmajah: "Ibn Majah",
  ahmad: "Ahmad", muwatta: "Muwatta", darimi: "Darimi", ibn_khuzayma: "Ibn Khuzayma", ibn_hibban: "Ibn Hibban" };
function clusterHtml(c, link) {
  if (!c) return "";
  if (c.ambiguous) return `<div class="card corro"><b>Corroboration.</b> <span class="muted">This printed number is listed in a matn cluster, but it repeats in this book, so which unit belongs to the cluster cannot be told. Not shown.</span></div>`;
  const bs = c.book_scores || {};
  const sib = (c.members || []).map((m) => {
    const lbl = `${BOOK_EN[m.book] || m.book} ${esc(m.num)}`;
    if (m.is_self) return `<li><b>${lbl}</b> (this unit) · ${pct(m.fused)}</li>`;
    if (m.pos == null) return `<li class="muted">${lbl} · not found in the index</li>`;
    return `<li><a href="${link(m.book, m.pos)}">${lbl}</a> · ${pct(m.fused)}${m.status === "ambiguous" ? ' <span class="badge warn" title="The printed number repeats in this book; this may be the wrong unit of that number">ambiguous</span>' : ""}</li>`;
  }).join("");
  const scored = c.fused != null;
  return `<div class="card corro"><b>Corroboration: the same report in ${(c.books || []).length} book(s)</b>
    <span class="muted">(matn cluster ${esc(c.cluster)}, ${c.n_units || (c.members || []).length} units)</span>
    ${scored ? `<div>Cluster score <b>${pct(c.fused)}</b> vs best single book <b>${pct(c.best_single)}</b>
      ${c.fused > c.best_single + 1e-9 ? `<span class="muted">: independent routes lift it by ${(100 * (c.fused - c.best_single)).toFixed(1)} points</span>` : ""}</div>
      <div class="muted">Per book: ${Object.entries(bs).map(([b, v]) => `${BOOK_EN[b] || b} ${pct(v)}`).join(" · ")}</div>` : '<div class="muted">This cluster has no fused score.</div>'}
    <ul class="sibs">${sib}</ul>
    ${(c.books || []).includes("muslim") ? '<div class="muted"><span class="badge bad">known defect</span> <span>Groups with Sahih Muslim are unreliable: most were matched on the text of another hadith with the same printed number.</span></div>' : ""}
    <div class="muted">Clusters group units whose matn and Companion match (stem6). Shared narrators are counted once, so a common link caps the cluster score.</div></div>`;
}
// R10: the stored group beside the rebuilt one (R9 proposal, not canonical). Same code in both builds.
function sameGroup(c, p) {
  if (!c || !p || c.ambiguous || p.members.some((m) => m.suspect)) return false;
  const keys = (g) => g.members.map((m) => `${m.book}:${m.pos}`).sort().join();
  return keys(c) === keys(p) && pct(c.fused) === pct(p.fused);
}
function proposedHtml(p, link) {
  const books = [...new Set(p.members.map((m) => m.book))], bad = p.members.some((m) => m.suspect);
  const sib = p.members.map((m) => {
    const lbl = `${BOOK_EN[m.book] || m.book} ${esc(m.num)}`, mark = m.suspect ? ' <span class="badge bad">chain in doubt</span>' : "";
    return m.is_self ? `<li><b>${lbl}</b> (this unit) · ${pct(m.fused)}${mark}</li>` : `<li><a href="${link(m.book, m.pos)}">${lbl}</a> · ${pct(m.fused)}${mark}</li>`;
  }).join("");
  return `<div class="card corro"><b>The same report in ${books.length} book(s), ${p.members.length} units</b> <span class="badge warn">proposal</span>
    ${p.fused != null ? `<div>Cluster score <b>${pct(p.fused)}</b> vs best single book <b>${pct(p.best_single)}</b></div>
      <div class="muted">Per book: ${Object.entries(p.book_scores || {}).map(([b, v]) => `${BOOK_EN[b] || b} ${pct(v)}`).join(" · ")}</div>` : '<div class="muted">This cluster has no fused score.</div>'}
    <ul class="sibs">${sib}</ul>
    ${bad ? '<div class="muted"><span class="badge bad">chain in doubt</span> <span>The engine read part of the marked hadith\'s chain from another hadith\'s text. Do not rely on the score of this group.</span></div>' : ""}
    <div class="muted">Matched on each hadith's own text, comparing every pair with the same Companion. A proposal for Pax to adopt or reject; not canonical.</div></div>`;
}
function corroHtml(c, p, link) {
  if (!c && !p) return "";
  if (sameGroup(c, p)) return `${clusterHtml(c, link)}<p class="muted"><span class="badge warn">proposal</span> <span>The rebuilt list gives the same group and the same score.</span></p>`;
  const none = (t) => `<div class="card corro muted">${t}</div>`;
  return `<h3>Corroboration</h3><div class="two"><div><h4>Stored group</h4>${c ? clusterHtml(c, link) : none("The stored list has no group for this hadith.")}</div>
    <div><h4>Rebuilt group (proposal)</h4>${p ? proposedHtml(p, link) : none("The rebuilt list has no group for this hadith.")}</div></div>`;
}
// end R10
// A23: critics' words that the source does not say of this narrator (B21 audit, not canonical). Same code in both builds.
// kind -> what stands before the sentence of the source; effect: 2 the stored values use the word, 1 they would be the same without it, 0 not used
const MISREAD = {
  denied: "The source denies this word:",
  inside: "This word is only a part of what the source says:",
  doubted: "The source doubts this word:",
  others: "The source does not say this word of him:",
  asked: "The source only asks about this word, and the answer is otherwise:",
  named: "The source says this of another man:",
  man: "This sentence stands in the biography of another man:",
  piece: "The engine took this word from inside another word:",
  critic: "In the source these are the words of another critic:",
  asker: "The critic in the table asked or reported. The answer is another critic's:",
  joined: "The engine joined several names into one critic. These are the words of one of them:",
  // A29 (B34): the word is no verdict on him at all
  month: "This is the month Dhu al-Hijja, not a verdict:",
  pilgrimage: "Here the word means a pilgrimage or a year, not a verdict:",
  namesake: "These words introduce another man of the same name:",
  story: "Here the word belongs to what is being told. It is not a verdict on him:",
  name: "Here the word is part of a name:",
  argument: "Here the word is about an argument. It is not a verdict on him:",
  hadith: "The source says this of a hadith, not of him:",
  sense: "Here the word has another meaning. It is not a verdict on him:",
  open: "The source only asks about this word, and the answer is not a yes:",
};
// A24: the books beside the Tahdhib (B25)
const MISREAD_BOOK = {
  jarh: "al-Jarh wa al-Taʿdil", mizan: "Mizan al-Iʿtidal", lisan: "Lisan al-Mizan", kamil: "al-Kamil", majruhin: "al-Majruhin",
  uqayli: "al-Duʿafaʾ of al-ʿUqayli", tarikh: "al-Tarikh al-Kabir", tt: "Tahdhib al-Tahdhib",
};
// A27 (B30): the word is said of him, but not by the critic it is stored under; the word itself is not in doubt
const byAnother = (m) => ["critic", "asker", "joined"].includes(m.kind);
// words of one passage stand on one line, with the longest piece of the passage
function foldCritics(ms) {
  return ms.reduce((out, m) => {
    const i = byAnother(m) ? out.findIndex((x) => x.kind === m.kind && x.meant === m.meant && (x.source.startsWith(m.source) || m.source.startsWith(x.source))) : -1;
    if (i < 0) return [...out, m];
    const x = out[i], both = { ...x, word: `${x.word}، ${m.word}`, source: x.source.length >= m.source.length ? x.source : m.source };
    return out.map((y, k) => (k === i ? both : y));
  }, []);
}
const misreadAt = (ms, i) => (ms || []).filter((m) => m.verdict === i);
const misreadText = (m) => `${MISREAD[m.kind]} «${m.source}»${m.meant || m.book ? ` (${m.meant || MISREAD_BOOK[m.book]})` : ""}`;
function misreadWords(words, ms) {
  return words.map((w) => (ms.some((m) => m.word === w && !byAnother(m)) ? `<del>${esc(w)}</del>` : esc(w))).join("، ");
}
function misreadRow(ms, men = [], href = String) {
  if (!ms.length) return "";
  const own = (m) => (m.kind === "man" ? men.find((x) => x.name === m.meant && x.row != null) : null);
  return `<tr class="misread"><td colspan="4">${foldCritics(ms).map((m) => `<div><b class="ar" dir="rtl">${esc(m.word)}</b> · <span>${MISREAD[m.kind]}</span> <b class="ar" dir="rtl">«${esc(m.source)}»</b>${m.meant ? ` <span>${!byAnother(m) ? "That man is:" : m.meant.includes("، ") ? "Those critics are:" : "That critic is:"}</span> ${own(m) ? `<a class="ar" dir="rtl" href="${href(own(m).row)}">${esc(m.meant)}</a>` : `<span class="ar" dir="rtl">${esc(m.meant)}</span>`}` : ""}${m.book ? ` <span class="muted">${MISREAD_BOOK[m.book]}</span>` : ""}</div>`).join("")}</td></tr>`;
}
function criticLine(ms, total) {
  if (!ms.length) return "";
  const n = new Set(ms.map((m) => m.verdict)).size;
  return `<p><span class="badge warn">other critic</span> <b>${n} of ${total} verdicts here hold words of another critic than the one named.</b>
    <span>The passage of the source stands below them.</span>
    <span>${ms.some((m) => m.effect) ? "The model weighed the words as if the critic in the table had said them. With the right critics most scores would change only very little." : "The model did not use these verdicts, so his stored memory and honesty do not depend on them."}</span>
    <span class="muted">In a new sample of 60 words the critic in the table was wrong every time, and the name given here was right every time. A few other names can still be wrong.</span></p>`;
}
function misreadLine(all, total) {
  const ms = (all || []).filter((m) => !byAnother(m)), critics = criticLine((all || []).filter(byAnother), total);
  if (!ms.length) return critics;
  const n = new Set(ms.map((m) => m.verdict)).size, effect = Math.max(...ms.map((m) => m.effect));
  const says = ["The model did not use these verdicts, so his stored memory and honesty do not depend on them.",
    "His stored memory and honesty would be the same without these words.",
    "His stored memory and honesty, and the scores made from them, still use the wrong words."][effect];
  return `<p><span class="badge bad">misread</span> <b>${n} of ${total} verdicts here hold a word that the source does not say of him.</b>
    <span>The word is struck out, and the sentence of the source stands below it.</span> <span>${says}</span>
    ${ms.some((m) => m.kind === "man") ? "<span>The engine joined another man's biography to this row, so other verdicts here can be about that man too.</span>" : ""}
    ${ms.some((m) => m.made) ? "<span>This row was put together from several books by likeness of names, so a verdict here can be about another man.</span>" : ""}
    <span class="muted">Verdicts without a mark can be wrong too: only some kinds of mistake were searched for.</span></p>${critics}`;
}
// A26: the men whose biographies the engine joined to this row (B26 audit, not canonical); code: the Companion badge of the row's own man
function otherMenLine(men, code, href) {
  if (!men || !men.length) return "";
  const who = men.map((m) => (m.row == null ? `<span class="ar" dir="rtl">${esc(m.name)}</span>` : `<a class="ar" dir="rtl" href="${href(m.row)}">${esc(m.name)}</a>`)).join(" · ");
  const mark = men.some((m) => m.companion) && ["not_companion", "undecided", "disputed"].includes(code);
  return `<p class="other-men"><span class="badge warn">${men.length > 1 ? "several men" : "two men"}</span> <b>This row also holds the biography of:</b> ${who}.
    <span>The engine did not separate them.</span>${mark ? " <span>Its Companion mark for this row comes from words in that other biography.</span>" : ""}
    ${men.some((m) => m.row != null) ? "<span class=\"muted\">A link leads to the man's own row, where one was found.</span>" : ""}</p>`;
}
// end A23
// A30: who is meant by a critic's name (B35 audit, not canonical). Same code in both builds.
// kind -> what stands before the usual name; the last four have no name
const CRITIC_IS = {
  spelling: "This is another name of:",
  pupil: "A pupil and his teacher stand in one name here. The words are the teacher's:",
  several: "Several critics stand in one name here:",
  second: "Two names were run together here. The words are those of:",
  father: "«His father»: a son quotes him. The critic is:",
  passage: "The name alone does not say who this is. From the passage it is:",
  speaker: "The passage shows that these are the words of:",
  unnamed: "The source does not name this critic.",
  unclear: "It is not clear which critic is meant.",
  unknown: "The source means somebody who is not among the critics of the table.",
  none: "In the source this is not the verdict of a critic.",
};
const criticIsAt = (xs, i) => (xs || []).filter((x) => x.verdict === i);
const criticIsText = (x) => `${CRITIC_IS[x.kind]}${x.men ? ` ${x.men}` : ""}${x.words ? ` («${x.words.join("، ")}»)` : ""}`;
function criticIsRow(xs) {
  if (!xs.length) return "";
  return `<tr class="critic-is"><td colspan="4">${xs.map((x) => `<div>${x.words ? `<b class="ar" dir="rtl">${esc(x.words.join("، "))}</b> · ` : ""}<span>${CRITIC_IS[x.kind]}</span>${x.men ? ` <b class="ar" dir="rtl">${esc(x.men)}</b>` : ""}</div>`).join("")}</td></tr>`;
}
function twiceLine(twice) {
  if (!twice || !twice.length) return "";
  const who = twice.map((t) => `<b class="ar" dir="rtl">${esc(t.man)}</b> <span class="ar" dir="rtl">(${t.names.map((n) => `«${esc(n)}»`).join("، ")})</span>`).join(" · ");
  return `<p class="twice"><span class="badge warn">counted twice</span> <b>A critic stands here under more than one name, so the model counts him more than once:</b> ${who}.
    <span>With one name for each critic most scores would change only very little.</span>
    <span class="muted">One reader settled who is meant, and a few names can be wrong.</span></p>`;
}
// end A30
// A20: plain words for the engine's codes; the code itself stands in the tooltip. Same code in both builds.
// Meanings: docs/claude_round9_spec.md and SEMANTIC_DEFAULT / SEMANTIC_OVERRIDE in engine/extract13.py (readings), clause_records there (scope),
// engine/graph_rebuild_g8.py (graph edges). POS_MID and NEG_SEVERE, on three phrases, are recorded nowhere, so they stay codes.
const READING = {
  POS_STRONG: ["strong praise", "The words count as strong praise of his reliability, such as «thiqa»."],
  POS_MILD: ["moderate praise", "The words count as moderate praise, such as «ṣadūq»."],
  POS_WEAK: ["faint praise", "The words count as faint praise, such as «shaykh»."],
  LISTING_POS: ["listed among the reliable", "The critic only lists him in a book of reliable narrators and gives no verdict in words."],
  CORROBORATION_ONLY: ["support only", "Abu Hatim's «shaykh»: in his usage, a man whose hadith is written down and examined but is no proof alone."],
  SOFT_WEAK: ["written down, not proof", "Abu Hatim's «his hadith is written down but not used as proof»."],
  FIDELITY_NEG: ["errors in transmission", "The words fault how accurately he transmits, not his honesty."],
  JARH_MILD: ["mild criticism", "The words count as mild criticism."],
  JARH: ["clear criticism", "The words count as clear criticism."],
  JARH_STRONG: ["severe criticism", "The words count as severe criticism."],
  FATAL_JARH: ["severest criticism", "The severest level. It also holds a few milder-sounding phrases that al-Bukhari uses in this sense, such as «fīhi naẓar»."],
  TIME_FLAG: ["memory changed", "The words say that his memory changed or that he became confused."],
  PEER: ["among the foremost", "The words rank him high among others, such as a teacher's pupils."],
  PEER_NEG: ["not among the foremost", "The words say that he is not one of a teacher's foremost pupils."],
  SHUDHUDH: ["differed from others", "The words say that he contradicted what others transmit."],
  UNKNOWN: ["no reading given", "The table of readings has no entry for this phrase. This page does not show whether the model used it in another way."],
};
const SCOPE = {
  GLOBAL: ["in general", "The verdict is about the narrator as a whole."],
  PAIR: ["with one teacher", "The verdict is about what he transmits from one teacher, or his place among that teacher's pupils."],
  GLOBAL_EXCEPT_PAIR: ["except with one teacher", "The verdict is about everything he transmits except from one teacher."],
  TIME: ["for part of his life", "The words speak of a change in his memory or of his later years."],
};
const PROV = {
  reciprocal: ["in both entries", "The student's entry names the teacher, and the teacher's entry names the student."],
  teachers_only: ["in the student's entry", "Found in the list of teachers in the student's entry. The teacher's entry did not confirm it."],
  students_only: ["in the teacher's entry", "Found in the list of students in the teacher's entry. The student's entry did not confirm it."],
  legacy_carry: ["from the earlier graph", "Taken over from an earlier version of the graph, because the lists in one of the two entries were not read."],
  kin_resolved: ["named as a relative", "An entry names one of the two only as a relative, such as «his father», and the program worked out who is meant."],
  list_resolved: ["found on a second search", "Missed at first, then found in the list of one of the two entries by a second, targeted search."],
  surgical_patch: ["from a repaired entry", "Kept from one of eight entries that were added or repaired separately."],
};
const codeOf = (table, code) => (Object.prototype.hasOwnProperty.call(table, code) ? table[code] : null);
function codeTag(table, code) {
  const c = codeOf(table, code);
  return c ? `<span class="coded" title="${esc(c[1])} · ${esc(code)}">${esc(c[0])}</span>` : `<bdi dir="ltr">${esc(code)}</bdi>`;
}
// for the tooltips of the network graph, which translateAttrs translates piece by piece
const provTip = (code) => (codeOf(PROV, code) ? PROV[code][0] + " · " + code : code || "");
const codeTags = (table, codes) => (codes && codes.length ? codes.map((c) => codeTag(table, c)).join(" · ") : '<span class="muted">—</span>');
const scopeHtml = (kind, teacher) => codeTag(SCOPE, kind) + (teacher ? `: <span class="ar" dir="rtl">${esc(teacher)}</span>` : "");
// end A20
// A1: per-hop link panel, Layer-3 parameters + graph provenance. A16: the rows are right-to-left (student on
// the right, arrow to his teacher), so the English heading names the teacher first.
function hopTable(chain) {
  if (!D.l3 || chain.length < 2) return "";
  const hops = hopsOf(chain);
  const nm = (i) => (chain[i] != null ? esc(narrator(chain[i]).name).slice(0, 38) : "?");
  const missing = hops.filter((h) => !h.unbound && !h.graph_prov.length).length;
  // A9: the costliest hop = lowest own factor p_link × fidelity × honesty, among hops that have Layer-3 values
  const fac = hops.map((h) => (h.unbound || h.p_link == null || h.hop_fidelity == null || h.honesty == null ? null : h.p_link * h.hop_fidelity * h.honesty));
  const withVal = fac.filter((x) => x != null).length;
  const costly = withVal ? fac.indexOf(Math.min(...fac.filter((x) => x != null))) : -1;
  const rows = hops.map((h, i) => {
    if (h.unbound) return `<tr class="muted"><td class="ar" dir="rtl">${nm(i)} ← ${nm(i + 1)}</td><td colspan="4">unbound link: no hop parameters</td></tr>`;
    const noEdge = !h.graph_prov.length;
    return `<tr class="${noEdge ? "noedge" : ""}${i === costly ? " costly" : ""}"><td class="ar" dir="rtl">${nm(i)} ← ${nm(i + 1)}</td>
      <td>${h.p_link != null ? num(h.p_link, 3) : '<span class="muted">—</span>'}</td><td>${h.hop_fidelity != null ? num(h.hop_fidelity, 3) : "—"}</td><td>${h.honesty != null ? num(h.honesty, 3) : "—"}${i === costly ? ` <span class="badge bad" title="Lowest p_link × fidelity × honesty among this chain's hops that have Layer-3 values">costliest hop ×${num(fac[i], 2)}</span>` : ""}</td>
      <td>${noEdge ? '<span class="badge warn" title="No teacher–student edge in the graph: the engine falls back to an era-gate estimate of the link">no graph edge</span>' : codeTags(PROV, h.graph_prov)}</td></tr>`;
  }).join("");
  return `<details class="hops"><summary>Links: ${hops.length} hop(s)${missing ? `, <b>${missing} without a graph edge</b>` : ", all with a graph edge"}</summary>
    <table><tr><th class="pair">teacher ← student</th><th title="probability the student really heard this teacher">P_link</th><th title="hop fidelity">fidelity</th><th>honesty</th><th>graph edge provenance</th></tr>${rows}</table>
    <p class="muted">P_link, fidelity and honesty are the engine's Layer-3 edge parameters (ent20h). Where there is no Layer-3 edge, the engine scores the hop from an era gate and tadlis tier instead.
    ${costly >= 0 ? `The costliest hop is the one whose own factor (P_link × fidelity × honesty) is lowest${withVal < hops.length ? `; ${hops.length - withVal} hop(s) without Layer-3 values are not compared` : ""}.` : "No hop here has Layer-3 values, so no costliest hop is marked."}</p></details>`;
}
// A19: several hadiths under one printed number. Why it repeats is said only for the two books where it is known. Same code in both builds.
const NUM_RESTART = { muslim: "in this edition, because its numbers restart in each kitāb.", muwatta: "in this edition, because its numbers restart in each chapter." };
function dupNote(book, count, num, pos, links) {
  return `<div class="card" style="margin:.8rem 0"><b>${count} units carry the printed number ${esc(num)}</b> <span>${NUM_RESTART[book] || "in this edition."}</span> <span>Showing position ${pos + 1}. All of them:</span> ${links.map(([href, p]) => `<a href="${href}"><bdi dir="ltr">#${p + 1}</bdi></a>`).join(" · ")}</div>`;
}
const textOrNote = (body) => (body ? esc(body) : '<span class="ui">(text not available for this unit)</span>');
// end A19 note
// R8: the Text box shows the unit's own text where the stored file has another hadith's. Same code in both builds.
const TEXT_NOTE = { other_hadith: "The project's text file holds another hadith with the same printed number here. This is the unit's own text, matched by position.",
  ran_on: "In the project's text file this text runs on into other hadiths. Here it ends with its own hadith." };
function textNote(note) {
  return TEXT_NOTE[note] ? `<p class="muted"><span class="badge warn">text replaced</span> <span>${TEXT_NOTE[note]}</span> <span>A proposal, not canonical; the score does not use it.</span></p>` : "";
}
// R16: the right chapter where the stored one is wrong (R14 proposal, not canonical). Same code in both builds.
const CHAPTER_WHY = { page_order: "The stored chapter comes from another page, because the source file has its pages out of order.",
  heading_not_read: "The stored chapter comes from another page. The engine does not read this chapter's own heading, because of its spelling or length.",
  inferred: "The page holds more than one chapter. The stored chapter is on it too, or runs on from the page before." };
const CHAPTER_OTHER = { note: "This entry is not a hadith: it is the modern editors' grading of one.", title: "This entry is not a hadith: it is the title of a book within the collection." };
function chapterTitle(section, c) {
  if (!section) return "";
  const wrong = c && (c.state === "page_order" || c.state === "heading_not_read");
  return `<span class="muted ar" style="font-size:.9rem">— ${wrong ? `<del>${esc(section)}</del>` : esc(section)}</span>${wrong ? ' <span class="badge warn">wrong chapter</span>' : ""}`;
}
function chapterHtml(c, section) {
  if (!c) return "";
  if (CHAPTER_OTHER[c.state]) return `<p class="chapter"><span class="badge warn">not a hadith</span> <span>${CHAPTER_OTHER[c.state]}</span>${section ? ' <span class="muted">The chapter named above was not checked.</span>' : ""}</p>`;
  if (!c.chapter) return '<p class="muted chapter">The proposed correction gives the same chapter.</p>';
  const words = c.chapter.split(" "), long = words.length > 60;
  const name = long ? `<details><summary class="ar" dir="rtl">${esc(words.slice(0, 30).join(" "))} …</summary><div class="ar" dir="rtl">${esc(c.chapter)}</div></details>` : `<div class="ar" dir="rtl">${esc(c.chapter)}</div>`;
  return `<div class="card chapter"><b>Right chapter (proposal)</b>${c.sure ? "" : ' <span class="badge">place inferred</span>'}${name}
    <p class="muted"><span>${section ? CHAPTER_WHY[c.state] : "No chapter is stored for this hadith."}</span>${c.sure ? "" : " <span>Hadiths and chapter headings share this page, and the page number does not say which comes first. The place was inferred from the wording.</span>"} <span>A proposal, not canonical; the score does not use it.</span></p></div>`;
}
// end R16
// R12: a pointer beside the stored score, where the corrected chain scores differently.
function recutScoreNote(r) {
  if (!r || !r.scores || r.scores[0] === r.scores[1]) return "";
  return r.scores[1] == null ? "<li><span>The corrected chain (a proposal, below) gets no score.</span></li>"
    : `<li><span>The corrected chain (a proposal, below) scores</span> <b>${pct(r.scores[1])}</b></li>`;
}
// R7: the corrected («re-cut») text beside the text as the engine cut it. Same code in both builds.
const RECUT_KIND = { pages_restored: "missing pages restored", foreign_pages_removed: "pages of other hadiths removed", introduction_removed: "introduction pages removed",
  headings_removed: "chapter heading removed", other_hadiths_removed: "other hadiths removed", foreign_continuation_removed: "another hadith's continuation removed", continuation_restored: "its own continuation restored",
  next_heading_changed: "text after the hadith corrected", chain_only: "chain read differently",
  front_matter_removed: "title or preface pages removed", order: "pages put in order", section_only: "section heading corrected" };
function recutHtml(r, book, entry) {
  if (!r) return "";
  const cut = r.segs.map(([op, t, n]) => (op === "=" ? esc(t) : op === "-" ? `<del>${esc(t)}${n > t.split(" ").length ? " …" : ""}</del> <span class="badge" dir="auto">${n} word(s)</span>` : "")).join(" ");
  const fixed = r.segs.map(([op, t]) => (op === "=" ? esc(t) : op === "+" ? `<ins>${esc(t)}</ins>` : "")).join(" ");
  const names = (cs) => (cs && cs.length ? cs.map((c) => `<div class="ar" dir="rtl">${c.map(esc).join(" ← ")}</div>`).join("") : '<div class="muted">The engine\'s extractor finds no chain here.</div>');
  const same = r.kinds.includes("chain_only"), sc = r.scores, count = (cs) => (cs || []).reduce((a, c) => a + c.length, 0);
  const val = (x) => (x == null ? '<b class="noscore">no score</b>' : `<b>${pct(x)}</b>`);
  // R15: the Companion taken from the section heading; where only that changes, the text is not compared
  const only = r.kinds.includes("section_only"), sec = r.sections, who = (x) => (x ? `<b class="ar" dir="rtl">${esc(x)}</b>` : "<b>none</b>");
  const section = !sec ? "" : `<p><span>Companion taken from the section heading, as stored:</span> ${who(sec[0])} · <span>corrected:</span> ${who(sec[1])}</p>
      <p class="muted">When the last name in a chain matches no narrator, the engine puts the Companion named in the section heading there.</p>`;
  // R12: only the proposals from Ibn Hibban on have scores
  const score = !sc ? "" : !r.names && !sec ? '<p class="muted">The names in the chain do not change, so the score stays the same.</p>'
    : `<p><span>${only ? "Score as stored:" : "Score with the chain as cut:"}</span> ${val(sc[0])} · <span>with the corrected chain:</span> ${val(sc[1])}</p>
      ${sc[0] != null && sc[1] != null && sc[1] < sc[0] && r.names && count(r.names[1]) > count(r.names[0]) ? '<p class="muted">The chain was cut short, and a chain with fewer names usually scores higher. The lower score is for the longer chain.</p>' : ""}
      <p class="muted">Scored with the engine's own code. The corrected chains were not checked against hand-read chains.</p>`;
  return `<h3>${only ? "Corrected section (proposal)" : "Corrected text (proposal)"}</h3>
  <div class="card recut"><b>${only ? "This hadith's text is right, but the engine used the wrong section heading for it." : same ? "This hadith's text is right, but the engine misread its chain." : entry === "note" || entry === "title" ? "This entry's text was cut wrongly." : "This hadith's text was cut wrongly."}</b> <span>${r.kinds.map((k) => `<span class="badge warn">${esc(RECUT_KIND[k] || k)}</span>`).join(" ")}</span>
    <p class="muted"><span>${only ? "In the source file the pages are out of order, and each volume's title page reads like a section heading." : same ? "The source file has a row of dots inside the chain, where a page holds only footnotes." : book === "muslim" ? "The engine misses where some hadiths and chapter headings begin, so their text was added to the hadith before them." : "The source file has its pages out of order, so some hadiths lost text or took in text that is not theirs."}</span> <span>${sc ? "The correction is a proposal for Pax to adopt or reject; it is not canonical, and the chain score at the top of this page does not use it." : "The corrected text is a proposal for Pax to adopt or reject; it is not canonical, and the score on this page does not use it."}</span></p>
    ${section}
    ${score}
    ${same || only ? "" : `<div class="two"><div><h4>As the engine cut it</h4><div class="text" dir="rtl">${cut}</div>${r.segs.some((s) => s[0] === "-") ? '<p class="muted">Struck out: does not belong here. Only its opening words are shown.</p>' : ""}</div>
    <div><h4>Corrected text</h4><div class="text" dir="rtl">${fixed}</div>${r.segs.some((s) => s[0] === "+") ? '<p class="muted">Underlined: text that was missing.</p>' : ""}</div></div>`}
    ${r.names ? `<details${sc ? " open" : ""}><summary>Names the engine reads in the chain change</summary><div class="two"><div><h4>Before</h4>${names(r.names[0])}</div><div><h4>After</h4>${names(r.names[1])}</div></div><p class="muted">${sc ? "Names as extracted, from the collector's side." : "Names as extracted, from the collector's side. They are not matched to narrators or scored."}</p></details>` : ""}</div>`;
}
// Track K: canonical chain beside the candidate chain (proposal, not canonical)
const KIN_LABEL = { "KIN:father": "أبيه (his father)", "KIN:mother": "أمه (his mother)", "KIN:grandfather": "جده (his grandfather)",
  "KIN:uncle": "عمه (his uncle)", "KIN:brother": "أخيه (his brother)", "KIN:aunt": "خالته (his aunt)" };
const rawName = (s) => (s ? KIN_LABEL[s] || s : "");
function compareHtml(u, c, ws, ss, ms, rs) {
  const ck = c.check || {}, nameOf = {};
  c.chains.forEach((ch, i) => ch.forEach((x, j) => { if (x != null && !(x in nameOf)) nameOf[x] = (c.names[i] || [])[j]; }));
  const canon = u.chains.map((ch, i) => `<div class="muted">Route ${i + 1}</div>${chainHtml(ch, u.bottleneck, ch.map((x, j) => (x != null ? (wrongAt(ws, i, j) || {}).written || rawName(nameOf[x]) || "—" : "—")), (j) => wrongAt(ws, i, j) || wrongAt(rs, i, j), shortAt(ss, i), (j) => middleAt(ms, i, j), runsOn(ms, i))}${hopTable(ch)}`).join("") || '<p class="muted">No chain bound.</p>';
  const cand = c.chains.map((ch, i) => `<div class="muted">Route ${i + 1}</div>${chainHtml(ch, c.bottleneck, (c.names[i] || []).map(rawName))}${hopTable(ch)}`).join("") || '<p class="muted">No chain extracted.</p>';
  const flag = [];
  if ((ck.missing_canon || []).length) flag.push(`<li><span class="badge bad">chain check</span> The text names ${ck.missing_canon.length} narrator(s) that the canonical chain does not carry (missing, or bound to someone else): <span class="ar" dir="rtl">${ck.missing_canon.map((x) => esc(rawName(x))).join("، ")}</span></li>`);
  if ((ck.unbound_cand || []).length) flag.push(`<li><span class="badge warn">unresolved</span> The candidate could not bind: <span class="ar" dir="rtl">${ck.unbound_cand.map((x) => esc(rawName(x))).join("، ")}</span></li>`);
  if (!flag.length) flag.push('<li><span class="badge">chain check</span> Every name the text gives is in the canonical chain.</li>');
  return `<div class="card" style="margin:.6rem 0"><b>Two readings of this isnad.</b> Left: the canonical chain (v61). Right: the candidate chain from Track K
    (a proposal for Pax to adopt or reject; not canonical). Under each card is the name as the extractor read it in the text.
    <ul class="explain">${flag.join("")}<li>Candidate chain score (same scoring code as v61): <b>${pct(c.fused)}</b> vs canonical <b>${pct(u.fused)}</b>.
    A complete chain has more hops than a cut one, so a lower score can mean a more complete chain.</li></ul></div>
    <div class="two"><div><h4>Canonical chain (v61) · ${pct(u.fused)}</h4>${canon}</div><div><h4>Candidate chain (proposal) · ${pct(c.fused)}</h4>${cand}</div></div>`;
}
const bookOptions = (sel, all) => (all ? `<option value="">${all}</option>` : "") + D.books.map((b) => `<option value="${b.book}" ${b.book === sel ? "selected" : ""}>${esc(b.name_en)}</option>`).join("");

// ---------------------------------------------------------- views
function viewOverview() {
  const total = D.books.reduce((a, b) => a + (b.units || 0), 0), scored = D.books.reduce((a, b) => a + (b.scored_units || 0), 0);
  $app.innerHTML = `<h2>Eleven books, one probabilistic lens</h2>
  <div class="grid">
    <div class="card"><div class="muted">Units indexed</div><div class="kpi">${total.toLocaleString()}</div></div>
    <div class="card"><div class="muted">Units with a chain score</div><div class="kpi">${scored.toLocaleString()}</div></div>
    <div class="card"><div class="muted">Narrators (Tahdhib backbone + syntheses)</div><div class="kpi">${Number(D.meta.narrators).toLocaleString()}</div></div>
    <div class="card"><div class="muted">Narrators with fitted posteriors</div><div class="kpi">${Number(D.meta.posteriors_attached).toLocaleString()}</div></div>
  </div>
  <h3>Per book: distribution of chain scores (0 to 1)</h3>
  <div class="grid">${D.books.map((b) => { const mx = Math.max(1, ...b.hist);
    return `<div class="card"><h4 class="ar">${esc(b.name_ar)}</h4><div class="muted">${esc(b.name_en)}</div>
      <div>median <b>${pct(b.p50)}</b> · p10 ${pct(b.p10)} · p90 ${pct(b.p90)}</div>
      <div class="muted">${(b.scored_units || 0).toLocaleString()} / ${(b.units || 0).toLocaleString()} scored</div>
      <div class="hist">${b.hist.map((v) => `<div style="height:${(100 * v) / mx}%" title="${v}"></div>`).join("")}</div>
      <div class="hist-axis"><span>0</span><span>0.5</span><span>1</span></div>
      <div style="margin-top:.4rem"><a href="#hadith-${slug(b.book)}-p0">open first hadith</a> · <a href="#weak-${slug(b.book)}">chain low points</a></div></div>`; }).join("")}</div>
  <p class="muted">Canonical stack: ${esc(D.meta.canonical_stack)}</p>`;
}

async function viewHadith(book, key) {
  book = book && D.units[book] ? book : "bukhari"; key = key || "p0";
  let pos, matches = [];
  if (/^p\d+$/.test(key)) pos = +key.slice(1);
  else { matches = D.byNum[book][toAscii(key)] || []; pos = matches[0]; }
  const u = pos == null ? null : unit(book, pos);
  const form = `<div class="row"><select id="book">${bookOptions(book)}</select><input id="num" inputmode="numeric" value="${u && !/^p/.test(key) ? esc(key) : ""}" size="6" placeholder="number">
    <button id="go">Show</button><button class="ghost" id="prev">‹ prev</button><button class="ghost" id="next">next ›</button></div>`;
  if (!u) { $app.innerHTML = `<h2>Look up a hadith</h2>${form}<p class="muted">No unit numbered ${esc(key)} in ${esc(bookName(book))}. Numbering follows the printed edition; some numbers are absent.</p>`; bindHadith(book, null); return; }
  const [section, body, note] = (await texts(book))[pos] || ["", ""];
  const cand = await candidate(book, pos, u.num);
  const rec = await recutOf(book, pos), chap = await chapterOf(book, pos);
  const ws = await wrongOf(book, pos), ss = await shortOf(book, pos), ms = await middleOf(book, pos), rs = await rowNotesOf(book, pos);
  await layer3();
  const clu = await clusterOf(book, pos), prop = await proposedOf(book, pos);
  const bn = u.bottleneck != null ? narrator(u.bottleneck) : null;
  const dup = matches.length > 1 ? dupNote(book, matches.length, u.num, pos, matches.map((m) => [`#hadith-${slug(book)}-p${m}`, m])) : "";
  $app.innerHTML = `<h2>Look up a hadith</h2>${form}
   <div class="muted" style="margin-top:.4rem">${esc(bookName(book))} · printed no. ${esc(u.num)} · position ${pos + 1} of ${u.size}</div>${CARD_BAR}${dup}
   <div class="two"><div>
    <h3>Chain score: ${pct(u.fused)} ${u.percentile != null ? `<span class="muted" style="font-size:.85rem">(higher than ${u.percentile}% of this book)</span>` : ""}</h3>
    ${scoreBar(u)}
    <ul class="explain">
     <li>${u.n_chains || 0} chain(s) found, ${u.n_used || 0} used in the fusion${u.n_used > 1 ? ". Corroboration across routes lifted the score from the best single route (" + pct(u.best_single) + ")" : ""}.</li>
     ${u.s05 != null ? `<li>90% interval from narrator-parameter uncertainty: ${pct(u.s05)} – ${pct(u.s95)}.</li>` : "<li class='muted'>No Monte-Carlo interval for this unit yet (Item G covers a stratified sample of 7,235 units).</li>"}
     ${u.score_core != null ? `<li>Tahdhib-core score (well-evidenced narrators only): ${pct(u.score_core)}${u.hops ? `, after trimming ${u.hops} post-horizon hop(s)` : ""}.</li>` : ""}
     ${bn ? `<li>Chain low point: <a href="#narrator-${bn.uid}" class="ar">${esc(bn.name)}</a> ${lowNote(lowPlace(ms, u.chains, bn.uid))}</li>` : ""}
     ${recutScoreNote(rec)}
     ${wrongScoreNote(ws, u.chains, u.fused)}
     ${shortScoreNote(ss, u.chains, u.fused, ms)}
     ${middleScoreNote(ms, u.chains, u.fused)}
     ${u.balagha ? "<li>Balagha: no connected chain stated.</li>" : ""}
    </ul></div>
    <div><h3>Text ${chapterTitle(section, chap)}</h3>
     <div class="text ar" dir="rtl">${textOrNote(body)}</div>${textNote(note)}${chapterHtml(chap, section)}</div></div>
   ${recutHtml(rec, book, (chap || {}).state)}
   ${corroHtml(clu, prop, (b, p) => `#hadith-${slug(b)}-p${p}`)}
   <h3>Isnad</h3>${shortLine(ss, u.chains, book, ms)}${middleLine(ms, u.chains, book)}${wrongLine(ws, u.chains, u.fused, cand)}${cand ? compareHtml(u, cand, ws, ss, ms, rs) : u.chains.length ? u.chains.map((c, i) => `<div class="muted">Chain ${i + 1}: ${chainStart(ms, i)} (right) to ${chainEnd(shortAt(ss, i), runsOn(ms, i))} (left)</div>${chainHtml(c, u.bottleneck, null, (j) => wrongAt(ws, i, j) || wrongAt(rs, i, j), shortAt(ss, i), (j) => middleAt(ms, i, j), runsOn(ms, i))}${hopTable(c)}`).join("") : '<p class="muted">No chain bound.</p>'}`;
  bindHadith(book, u);
  bindCard(() => buildCard(book, pos), `#hadith-${slug(book)}-p${pos}`, `${slug(book)}-${pos + 1}`);
}
function bindHadith(book, u) {
  const go = (d) => {
    const b = document.getElementById("book").value;
    if (d && u && b === book) { location.hash = `hadith-${slug(b)}-p${Math.max(0, Math.min(u.size - 1, u.pos + d))}`; return; }
    const v = document.getElementById("num").value.trim();
    location.hash = `hadith-${slug(b)}-${v ? toAscii(v) : "p0"}`;
  };
  document.getElementById("go").onclick = () => go(0);
  document.getElementById("prev").onclick = () => go(-1);
  document.getElementById("next").onclick = () => go(1);
  document.getElementById("book").onchange = () => { document.getElementById("num").value = ""; go(0); };
  document.getElementById("num").onkeydown = (e) => { if (e.key === "Enter") go(0); };
}

let lastNarratorQuery = "", lastTextQuery = "", lastTextBook = "bukhari";
function viewNarrators() {
  $app.innerHTML = `<h2>Narrators</h2><div class="row"><input id="q" size="30" dir="rtl" placeholder="اكتب اسمًا، مثل: الزهري" value="${esc(lastNarratorQuery)}"><button id="s">Search</button></div>
    <p class="muted">Matches ignore harakat and alef/ya/ta-marbuta spelling differences.</p><div id="res" class="scroll"></div>`;
  const run = () => {
    const v = document.getElementById("q").value.trim(); lastNarratorQuery = v;
    if (v.length < 2) return;
    const q = norm(v); const res = [];
    D.nar.forEach((r, uid) => { if (norm(r[0]).includes(q)) res.push(uid); });
    res.sort((a, b) => D.nar[b][10] - D.nar[a][10]);
    document.getElementById("res").innerHTML = `<p class="muted">${res.length} match(es)${res.length > 60 ? ", showing the 60 who appear in most chains" : ""}.</p><table><tr><th>Name</th><th>Died (AH)</th><th>In chains</th><th>memory</th><th>honesty</th></tr>
      ${res.slice(0, 60).map((uid) => { const n = narrator(uid); return `<tr><td dir="rtl"><a class="ar" href="#narrator-${uid}">${esc(n.name)}</a></td><td>${esc(n.death ?? "—")}</td><td>${n.n_units}</td><td>${num(n.mem_mean)}</td><td>${num(n.hon_mean)}</td></tr>`; }).join("")}</table>`;
  };
  document.getElementById("s").onclick = run;
  document.getElementById("q").onkeydown = (e) => { if (e.key === "Enter") run(); };
  if (lastNarratorQuery) run();
}

async function viewNarrator(uid) {
  const n = narrator(uid);
  if (!n) { $app.innerHTML = `<p>No narrator ${esc(uid)}.</p>`; return; }
  const inv = inverted();
  const units = (inv.get(uid) || []).map(([b, p]) => ({ b, p, r: D.units[b][p] }));
  units.sort((x, y) => (y.r[3] === uid) - (x.r[3] === uid) || (x.r[1] ?? 2) - (y.r[1] ?? 2));
  const vs = await verdicts(uid), wrong = await wrongTo(uid), misread = await misreadOf(uid), men = await otherMenOf(uid), critics = await criticNamesOf(uid);
  const people = (xs) => xs && xs.length ? xs.slice(0, 200).map(([u]) => `<a class="ar" href="#narrator-${u}">${esc(narrator(u).name)}</a>`).join(" · ") : '<span class="muted">none in graph</span>';
  const T = D.teachers.get(uid) || [], S = D.students.get(uid) || [];
  $app.innerHTML = `<h2 class="ar" dir="rtl">${esc(n.name)}</h2>
    <div class="muted ar" dir="rtl">${esc(n.header)}</div><div>${badges(n)}</div>${companionLine(n.companion_status)}${sharedLine(n.uid)}${wrongSummary(wrong && { ...wrong, units: wrong.units.size, probable: [...wrong.units.values()].filter(Boolean).length }, units.length)}${otherMenLine(men, n.companion_status, (u) => `#narrator-${u}`)}
    <div class="grid" style="margin-top:1rem">
      <div class="card"><div class="muted">Memory (ḍabṭ) posterior</div><div>${latentBar(n.mem_mean, n.mem_sd)}</div></div>
      <div class="card"><div class="muted">Honesty (ʿadāla) posterior</div><div>${latentBar(n.hon_mean, n.hon_sd)}</div></div>
      <div class="card"><div class="muted">Critic observations</div><div class="kpi">${n.n_obs ?? 0}</div></div>
      <div class="card"><div class="muted" title="Lowest cumulative reliability in the chain. By construction this is nearly always the first name the engine linked (audit B4), not a judgement on the narrator.">Chain low point in</div><div class="kpi">${(D.bnCount.get(uid) || 0).toLocaleString()}</div><div class="muted">units</div></div>
      <div class="card"><div class="muted">Death (AH)</div><div class="kpi">${esc(n.death ?? "—")}</div></div>
      <div class="card"><div class="muted">Ibn Ḥajar's Taqrīb grade <span class="badge" title="Held-out benchmark: never used to fit the model">held out</span></div><div class="ar" dir="rtl">${esc(n.taqrib_grade ?? "—")}</div></div>
    </div>
    <h3>What the critics said (the verdicts the model was fitted on)</h3>
    ${misreadLine(misread, vs.length)}${twiceLine(critics.twice)}${vs.length ? `<div class="scroll"><table><tr><th>Critic</th><th>Words</th><th>Reading</th><th>Scope</th></tr>${vs.map((g, i) => `<tr><td dir="rtl" class="ar">${esc(g[0])}</td><td dir="rtl" class="ar">${misreadWords(g[1], misreadAt(misread, i))}</td><td>${codeTags(READING, g[2])}</td><td>${scopeHtml(g[3], g[4])}</td></tr>${misreadRow(misreadAt(misread, i), men, (u) => `#narrator-${u}`)}${criticIsRow(criticIsAt(critics.names, i))}`).join("")}</table></div>`
      : '<p class="muted">No extracted verdicts. This narrator\'s score rests on priors, which is why the uncertainty is wide.</p>'}
    <h3>Network</h3>${egoSvg({ name: n.name, mem: n.mem_mean, comp: n.companion_status },
      T.map(([u, p]) => { const x = narrator(u); return { uid: u, comp: x.companion_status, name: x.name, mem: x.mem_mean, prov: p, n: x.n_units }; }),
      S.map(([u, p]) => { const x = narrator(u); return { uid: u, comp: x.companion_status, name: x.name, mem: x.mem_mean, prov: p, n: x.n_units }; }),
      (u) => `#narrator-${u}`)}
    <div class="two"><div><h3>Teachers (${T.length})</h3><div dir="rtl">${people(T)}</div></div>
    <div><h3>Students (${S.length})</h3><div dir="rtl">${people(S)}</div></div></div>
    <h3>Hadiths whose chains include this narrator (${units.length.toLocaleString()})</h3>
    <div class="scroll"><table><tr><th>Book</th><th>No.</th><th>Score</th><th></th></tr>${units.slice(0, 80).map((x) => `<tr><td>${esc(bookName(x.b))}</td><td><a href="#hadith-${slug(x.b)}-p${x.p}">${esc(x.r[0])}</a></td><td>${pct(x.r[1])}</td><td>${x.r[3] === uid ? '<span class="badge bad">chain low point</span>' : ""}${wrong && wrong.units.has(x.b + ":" + x.p) ? " " + wrongBadge(wrong.units.get(x.b + ":" + x.p)) : ""}</td></tr>`).join("")}</table></div>
    ${units.length > 80 ? `<p class="muted">Showing 80: units where this narrator is the chain low point first, then lowest scores.</p>` : ""}`;
}

function viewWeak(book) {
  inverted();
  const agg = new Map();
  for (const b of D.books) { if (book && b.book !== book) continue;
    for (const r of D.units[b.book]) if (r[3] != null) { const a = agg.get(r[3]) || [0, 0]; a[0]++; a[1] += r[1] ?? 0; agg.set(r[3], a); } }
  const top = [...agg.entries()].sort((a, b) => b[1][0] - a[1][0]).slice(0, 25);
  $app.innerHTML = `<h2>Chain low points</h2>
    <p class="muted">For each chain the engine records the narrator with the lowest <i>cumulative</i> reliability, counted from the Companion's side. Along a single chain that value can only fall, so the low point is the first name the engine linked in 99.2% of single-chain units (audit B4). That is usually the collector's own shaykh, but 5,234 scored hadiths of the Six Books and Musnad Aḥmad use a chain that starts after him (audit B19). This list therefore shows the <b>most-used first links</b>. It does not rank narrators by weakness. For the step that costs a chain most, open «Links» under any chain and look for the costliest hop.</p>
    <div class="row"><select id="b">${bookOptions(book, "All eleven books")}</select></div>
    <div class="scroll"><table><tr><th>Narrator</th><th>Units where he is the low point</th><th>Mean score of those units</th><th>memory</th><th>obs</th></tr>
    ${top.map(([uid, [n, s]]) => { const x = narrator(uid); return `<tr><td dir="rtl"><a class="ar" href="#narrator-${uid}">${esc(x.name)}</a> ${badges(x)}</td><td>${n}</td><td>${pct(s / n)}</td><td>${num(x.mem_mean)}</td><td>${x.n_obs ?? 0}</td></tr>`; }).join("")}</table></div>`;
  document.getElementById("b").onchange = (e) => (location.hash = e.target.value ? `weak-${slug(e.target.value)}` : "weak");
}

function viewText() {
  $app.innerHTML = `<h2>Search the texts</h2><div class="row"><input id="q" size="34" dir="rtl" placeholder="كلمة من المتن، مثل: بالنيات" value="${esc(lastTextQuery)}">
    <select id="b">${bookOptions(lastTextBook, "All books (loads ~46 MB)")}</select><button id="s">Search</button></div>
    <p class="muted">Matches ignore harakat and common spelling variants. Each book's text loads the first time you search it.</p><div id="res" class="scroll"></div>`;
  const run = async () => {
    const v = document.getElementById("q").value.trim(), bk = document.getElementById("b").value;
    lastTextQuery = v; lastTextBook = bk;
    if (v.length < 3) return;
    const res = document.getElementById("res"); const q = norm(v); const out = [];
    const books = bk ? [bk] : D.books.map((b) => b.book);
    for (const b of books) {
      res.innerHTML = `<p class="muted">Searching ${esc(bookName(b))}…</p>`;
      const t = await texts(b);
      if (!D.texts[b + "_n"]) D.texts[b + "_n"] = t.map((x) => norm(x[1]));
      const tn = D.texts[b + "_n"];
      for (let p = 0; p < tn.length && out.length < 100; p++) if (tn[p].includes(q)) out.push([b, p]);
      if (out.length >= 100) break;
    }
    res.innerHTML = `<p class="muted">${out.length}${out.length >= 100 ? "+" : ""} match(es).</p><table><tr><th>Book</th><th>No.</th><th>Score</th><th>Text</th></tr>${out.map(([b, p]) => { const r = D.units[b][p]; return `<tr><td>${esc(bookName(b))}</td><td><a href="#hadith-${slug(b)}-p${p}">${esc(r[0])}</a></td><td>${pct(r[1])}</td><td dir="rtl" class="ar">${esc(D.texts[b][p][1].slice(0, 220))}…</td></tr>`; }).join("")}</table>`;
  };
  document.getElementById("s").onclick = run;
  document.getElementById("q").onkeydown = (e) => { if (e.key === "Enter") run(); };
}

function viewAbout() {
  $app.innerHTML = `<h2>How to read this</h2><div class="card explain"><ul>
  <li><b>Chain score</b>: the engine's probability that the chain transmitted the report faithfully, fusing every route it could bind. It is isnad-only; the firewalled matn layer is not shown.</li>
  <li><b>Interval</b>: a 90% band from Monte-Carlo draws over narrator parameters (Item G). A narrow band means consistent evidence; a wide band means thin or conflicting biography evidence.</li>
  <li><b>Chain low point</b>: the narrator with the lowest cumulative reliability in the chain. By construction it is nearly always the first name the engine linked: usually the collector's shaykh, but a later man where the chain starts too late. So it does not single him out as weak. The <b>costliest hop</b> in the «Links» table is the single step that lowers the score most.</li>
  <li><b>Memory / honesty</b>: two latent traits fitted from the critics' words (graded-response model), on the model's latent scale; ± is the posterior standard deviation.</li>
  <li><b>Synthesis row</b>: a narrator rebuilt from Taqrib cross-references rather than a full Tahdhib biography. Evidence is thinner.</li>
  <li><b>Companion</b>: the badge follows the biographies (audit B7), not the engine's own mark, which is wrong for at least 412 narrators and missing for at least 237. Where the two differ, the narrator's page says so. The stored scores still use the engine's mark. No badge means that no clear statement was found, not that he was not a Companion.</li>
  <li><b>Wrong person</b>: a mark on a link that goes to someone else than the text means: the written name cannot be that narrator's (audit B10), or it could be, but another person of that name or by-name is meant (audit B11), or the text only says «his uncle», «his mother» or the like and the engine looked the word up as a name (audit D6), or it names nobody there, only «a man», «that» or a piece of a sentence (audits B13 and B15), or it says «his grandfather» or «his grandmother» and the engine took someone else (audit B14), or the row opens with the right name but is about people whom that narrator does not name (audit B22). Together that is almost one link in four. «Probably» marks the least certain check, where about one mark in fifteen may be false. Where such a link enters a score, the stored score still uses that narrator. A link without the mark can be wrong too. Where the project's newer data was compared (audit B33, for short names such as «Sufyan»), a line under the mark says where the same name goes there.</li>
  <li><b>Chain ends too early</b>: a mark behind a stored chain that stops before the isnad does (audit B16, Six Books and Musnad Aḥmad only). The names the text goes on with stand behind the last card; they are no cards, because the engine never looked them up. That is so in 68% of these chains, and 73% of the scored hadiths there use one, so their scores leave out at least one step, often the Companion.</li>
  <li><b>Fault of reading</b>: a mark at a place where a stored chain does not follow the text (audit B19, Six Books and Musnad Aḥmad only): the first name is missing, a name is left out between two cards, two routes are joined into one, or the chain runs on after the isnad is over. The names left out are no cards, because the engine never looked them up. That is so in 26% of these chains, and 23% of the scored hadiths there use one. The marks were set by a program; about one in twelve can be wrong.</li>
  <li><b>Taqrib grade</b>: shown for comparison only. It was held out and never used to fit the model, so it is an independent check.</li>
  <li><b>No ṣaḥīḥ/ḍaʿīf labels</b>: by design (round 112). Scores are evidence-weighted estimates, not rulings.</li>
  <li><b>Known data issues</b> are listed in docs/IMPROVEMENT_PLAN.md (for example, Bukhari 1's text runs into the editor's introduction, and Muslim's numbers restart in each kitāb).</li></ul></div>`;
}

function route() {
  const h = location.hash.replace(/^#/, "");
  document.querySelectorAll("nav a").forEach((a) => a.classList.toggle("active", a.getAttribute("href") === "#" + (h.split("-")[0] || "overview")));
  window.scrollTo(0, 0);
  let m;
  if ((m = h.match(/^hadith-(.+)-(p?\d+)$/))) return viewHadith(unslug(m[1]), m[2]);
  if (h === "hadith") return viewHadith();
  if ((m = h.match(/^narrator-(\d+)$/))) return viewNarrator(+m[1]);
  if (h === "narrators") return viewNarrators();
  if ((m = h.match(/^weak-(.+)$/))) return viewWeak(unslug(m[1]));
  if (h === "weak") return viewWeak("");
  if (h === "text") return viewText();
  if (h === "about") return viewAbout();
  if (h === "calibration") { let cal = null; try { cal = JSON.parse(D.meta.calibration); } catch (e) { cal = null; } $app.innerHTML = calibrationHtml(cal); return; }
  return viewOverview();
}

// A8: Arabic UI toggle. A translation layer over the rendered page: exact
// labels (AR_UI) and a few patterns for sentences with numbers (AR_RX). Text
// that is already Arabic data (.ar, [dir=rtl]) is never touched. Anything not
// listed stays in English. The choice is remembered per browser.
const AR_UI = {
  "Overview": "نظرة عامة", "Look up a hadith": "ابحث عن حديث", "Narrators": "الرواة",
  "Weakest links": "أضعف الحلقات", "Text search": "بحث في المتون", "Calibration": "المعايرة", "How to read this": "كيف تقرأ هذا",
  "Research instrument, not a ruling. Each score is the engine's estimate that the chain transmitted the report faithfully, under the stated model. It is": "أداة بحثية وليست حكمًا. كل درجة هي تقدير المحرّك لاحتمال أن السند نقل الخبر بأمانة وفق النموذج المعلن. وهي",
  "not": "ليست", "a ṣaḥīḥ/ḍaʿīf grade.": "حكمًا بالصحة أو الضعف.",
  "Eleven books, one probabilistic lens": "أحد عشر كتابًا بعدسة احتمالية واحدة", "Units indexed": "الوحدات المفهرسة",
  "Units with a chain score": "وحدات لها درجة سند", "Narrators (Tahdhib backbone + syntheses)": "الرواة (تهذيب الكمال + صفوف مركّبة)",
  "Narrators with fitted posteriors": "رواة لهم تقدير محسوب", "Per book — distribution of chain scores (0 → 1)": "لكل كتاب: توزيع درجات الأسانيد (0 → 1)",
  "Per book: distribution of chain scores (0 to 1)": "لكل كتاب: توزيع درجات الأسانيد (0 إلى 1)",
  "open first hadith": "افتح أول حديث", "weakest links": "أضعف الحلقات", "median": "الوسيط",
  "Show": "اعرض", "‹ prev": "‹ السابق", "next ›": "التالي ›", "Search": "ابحث", "Text": "النص", "Isnad": "الإسناد",
  "Evidence card:": "بطاقة الأدلة:", "Copy permalink": "انسخ الرابط الدائم", "Download JSON": "تنزيل JSON", "Download Markdown": "تنزيل Markdown",
  "Link copied.": "تم نسخ الرابط.", "JSON card downloaded.": "تم تنزيل بطاقة JSON.", "Markdown card downloaded.": "تم تنزيل بطاقة Markdown.",
  "weakest link": "أضعف حلقة", "chain low point": "أدنى نقطة تراكمية", "Chain low points": "أدنى النقاط التراكمية", "chain low points": "أدنى النقاط التراكمية",
  "Chain low point:": "أدنى نقطة تراكمية:", "Chain low point in": "أدنى نقطة تراكمية في", "Units where he is the low point": "وحدات هو أدنى نقطة فيها",
  "(lowest cumulative reliability; the collector's shaykh by construction, not a judgement on him)": "(أدنى موثوقية تراكمية؛ وهو شيخ المصنِّف بحكم طريقة الحساب، وليس حكمًا عليه)", "memory": "الضبط", "honesty": "العدالة", "no posterior": "لا تقدير", "unfitted": "غير مقدَّر",
  "Companion": "صحابي", "not a Companion": "ليس صحابيًّا", "not a person": "ليس ترجمة راوٍ", "not clearly a Companion": "صحبته غير ثابتة", "Companion: not confirmed": "لم تتأكد صحبته",
  "Blue ring: Companion.": "الحلقة الزرقاء: صحابي.",
  "The engine does not treat this narrator as a Companion; the biographies do. The stored scores follow the engine.": "لا يعدّ المحرّك هذا الراوي صحابيًّا، وكتب التراجم تعدّه منهم. والدرجات المخزّنة مبنية على ما في المحرّك.",
  "The engine treats this narrator as a Companion; the biographies do not. The stored scores follow the engine.": "يعدّ المحرّك هذا الراوي صحابيًّا، وكتب التراجم لا تعدّه منهم. والدرجات المخزّنة مبنية على ما في المحرّك.",
  "The engine treats this row as a Companion, but it is not a person's entry. The stored scores follow the engine.": "يعدّ المحرّك هذا الصف صحابيًّا، وهو ليس ترجمة لراوٍ. والدرجات المخزّنة مبنية على ما في المحرّك.",
  "The engine treats this narrator as a Companion; the biographies dispute it, or say only that the narrator lived in the Prophet's time. The stored scores follow the engine.": "يعدّ المحرّك هذا الراوي صحابيًّا، وكتب التراجم تختلف في صحبته، أو تذكر فقط أنه أدرك زمن النبي ﷺ. والدرجات المخزّنة مبنية على ما في المحرّك.",
  "The engine does not treat this narrator as a Companion; the biographies dispute it, or say only that the narrator lived in the Prophet's time. The stored scores follow the engine.": "لا يعدّ المحرّك هذا الراوي صحابيًّا، وكتب التراجم تختلف في صحبته، أو تذكر فقط أنه أدرك زمن النبي ﷺ. والدرجات المخزّنة مبنية على ما في المحرّك.",
  "The engine treats this narrator as a Companion; the check of the biographies found no clear statement. The stored scores follow the engine.": "يعدّ المحرّك هذا الراوي صحابيًّا، ولم يجد الفحص في كتب التراجم نصًّا صريحًا على ذلك. والدرجات المخزّنة مبنية على ما في المحرّك.",
  "synthesis row": "صف مركّب", "ambiguous posterior key": "مفتاح تقدير ملتبس", "held out": "محجوب عن التدريب",
  "unbound link — name not resolved to a narrator": "حلقة غير مربوطة: لم يُعرَّف الاسم براوٍ", "unbound link: name not resolved to a narrator": "حلقة غير مربوطة: لم يُعرَّف الاسم براوٍ",
  "No chain bound.": "لا سند مربوط.", "Two readings of this isnad.": "قراءتان لهذا الإسناد.", "chain check": "فحص السند", "unresolved": "غير محلول",
  "Every name the text gives is in the canonical chain.": "كل اسم في النص موجود في السند المعتمد.",
  "teacher ← student": "التلميذ ← الشيخ", "fidelity": "الأمانة", "graph edge provenance": "مصدر رابطة الشبكة", "no graph edge": "لا رابطة في الشبكة",
  "Name": "الاسم", "Died (AH)": "الوفاة (هـ)", "Units in chains": "وحدات في الأسانيد", "In chains": "في الأسانيد",
  "Memory (ḍabṭ) posterior": "تقدير الضبط", "Honesty (ʿadāla) posterior": "تقدير العدالة", "Critic observations": "أقوال النقاد المرصودة",
  "Weakest link in": "أضعف حلقة في", "units": "وحدة", "Death (AH)": "الوفاة (هـ)", "Ibn Ḥajar's Taqrīb grade": "مرتبة ابن حجر في التقريب",
  "What the critics said (verdict groups the model was fitted on)": "ما قاله النقاد (الأقوال التي بُني عليها النموذج)",
  "What the critics said (the verdicts the model was fitted on)": "ما قاله النقاد (الأقوال التي بُني عليها النموذج)",
  "Critic": "الناقد", "Words": "الألفاظ", "Reading": "القراءة", "Scope": "النطاق", "Network": "الشبكة",
  "Hadiths whose chains include this narrator": "أحاديث في أسانيدها هذا الراوي", "Book": "الكتاب", "No.": "الرقم", "Score": "الدرجة",
  "none in graph": "لا أحد في الشبكة", "Narrator": "الراوي", "Units where weakest": "وحدات هو أضعفها", "Mean score of those units": "متوسط درجة تلك الوحدات", "obs": "أقوال",
  "All eleven books": "الكتب الأحد عشر كلها", "all books": "كل الكتب", "Search the texts": "ابحث في المتون",
  "Narrators who most often limit a chain's score. These are where better biographical evidence would move the most scores.": "الرواة الذين يحدّون درجة السند أكثر من غيرهم. تحسين الأدلة في تراجمهم يغيّر أكبر عدد من الدرجات.",
  "Calibration & benchmark": "المعايرة والمقارنة المرجعية", "How wide are the score intervals? (Item G)": "ما اتساع نطاقات الدرجات؟ (البند G)",
  "median width": "وسيط الاتساع", "p10 – p90 (dot = median)": "p10 – p90 (العلامة = الوسيط)", "median |S_50 − score|": "وسيط |S_50 − الدرجة|",
  "Memory posterior vs Ibn Ḥajar's Taqrīb grade": "تقدير الضبط مقابل مرتبة ابن حجر في التقريب", "Taqrīb rank": "مرتبة التقريب", "graded": "لهم مرتبة",
  "with posterior": "لهم تقدير", "memory posterior (−3 … +3)": "تقدير الضبط (−3 … +3)",
  "Sahih al-Bukhari": "صحيح البخاري", "Sahih Muslim": "صحيح مسلم", "Sunan Abi Dawud": "سنن أبي داود", "Jami' al-Tirmidhi": "جامع الترمذي",
  "Sunan al-Nasa'i": "سنن النسائي", "Sunan Ibn Majah": "سنن ابن ماجه", "Musnad Ahmad": "مسند أحمد", "Muwatta Malik": "موطأ مالك",
  "Sunan al-Darimi": "سنن الدارمي", "Sahih Ibn Khuzayma": "صحيح ابن خزيمة", "Sahih Ibn Hibban": "صحيح ابن حبان",
  "Bukhari": "البخاري", "Muslim": "مسلم", "Abu Dawud": "أبو داود", "Tirmidhi": "الترمذي", "Nasa'i": "النسائي", "Ibn Majah": "ابن ماجه",
  "Ahmad": "أحمد", "Muwatta": "الموطأ", "Darimi": "الدارمي", "Ibn Khuzayma": "ابن خزيمة", "Ibn Hibban": "ابن حبان",
  "(this unit)": "(هذه الوحدة)", "ambiguous": "ملتبس", "This cluster has no fused score.": "ليس لهذه المجموعة درجة مدمجة.",
  "Corroboration.": "المتابعات والشواهد.", "English": "English", "العربية": "العربية",
  "Weakest link:": "أضعف حلقة:", "vs canonical": "مقابل المعتمد", "Candidate chain score (same scoring code as v61):": "درجة السند المقترح (بنفس شيفرة حساب v61):",
  ". A complete chain has more hops than a cut one, so a lower score can mean a more complete chain.": ". السند التام أكثر حلقاتٍ من المبتور، فقد تدلّ الدرجة الأدنى على سند أتمّ.",
  "Left: the canonical chain (v61). Right: the candidate chain from Track K (a proposal for Pax to adopt or reject; not canonical). Under each card is the name as the extractor read it in the text.": "على اليمين: السند المعتمد (v61). على اليسار: السند المقترح من المسار K (اقتراح لم يُعتمد بعد). تحت كل بطاقة الاسم كما قرأه المستخرِج في النص.",
  "Clusters group units whose matn and Companion match (stem6). Shared narrators are counted once, so a common link caps the cluster score.": "تجمع المجموعات الوحدات المتفقة في المتن والصحابي (stem6). الرواة المشتركون يُحسبون مرة واحدة، فالمدار المشترك يحدّ درجة المجموعة.",
  "The candidate could not bind:": "لم يستطع السند المقترح ربط:", "Balagha (no connected chain stated).": "بلاغ (لا سند متصل مذكور).", "Balagha: no connected chain stated.": "بلاغ (لا سند متصل مذكور).",
  "Corrected text (proposal)": "النص المصحَّح (اقتراح)",
  "Right chapter (proposal)": "الباب الصحيح (اقتراح)", "wrong chapter": "باب خاطئ", "place inferred": "موضع مستنتَج", "not a hadith": "ليس حديثًا",
  "The stored chapter comes from another page, because the source file has its pages out of order.": "الباب المخزَّن من صفحة أخرى، لأن صفحات الملف المصدر غير مرتبة.",
  "The stored chapter comes from another page. The engine does not read this chapter's own heading, because of its spelling or length.": "الباب المخزَّن من صفحة أخرى. ولا يقرأ المحرّك عنوان هذا الباب بسبب رسمه أو طوله.",
  "The page holds more than one chapter. The stored chapter is on it too, or runs on from the page before.": "في الصفحة أكثر من باب، والباب المخزَّن منها أيضًا أو ممتد من الصفحة التي قبلها.",
  "No chapter is stored for this hadith.": "لم يُخزَّن لهذا الحديث باب.",
  "Hadiths and chapter headings share this page, and the page number does not say which comes first. The place was inferred from the wording.": "في هذه الصفحة أحاديث وعناوين أبواب، ورقم الصفحة لا يبيّن أيها أسبق، فاستُنتج الموضع من الألفاظ.",
  "The proposed correction gives the same chapter.": "يعطي التصحيح المقترح الباب نفسه.",
  "This entry is not a hadith: it is the modern editors' grading of one.": "هذا المدخل ليس حديثًا، بل حكم المحقِّقين المعاصرين على حديث.",
  "This entry is not a hadith: it is the title of a book within the collection.": "هذا المدخل ليس حديثًا، بل عنوان كتاب من كتب المصنَّف.",
  "The chapter named above was not checked.": "لم يُفحص الباب المذكور أعلاه.", "This entry's text was cut wrongly.": "نص هذا المدخل قُطع خطأً.",
  "This hadith's text was cut wrongly.": "نص هذا الحديث قُطع خطأً.",
  "missing pages restored": "أعيدت صفحات ناقصة",
  "pages of other hadiths removed": "حُذفت صفحات من أحاديث أخرى",
  "introduction pages removed": "حُذفت صفحات من المقدمة",
  "chapter heading removed": "حُذف عنوان باب",
  "other hadiths removed": "حُذفت أحاديث أخرى",
  "another hadith's continuation removed": "حُذفت تتمة حديث آخر",
  "its own continuation restored": "أعيدت تتمته",
  "text after the hadith corrected": "صُحِّح ما بعد الحديث",
  "chain read differently": "يُقرأ السند قراءة أخرى",
  "title or preface pages removed": "حُذفت صفحات العنوان أو المقدمة", "pages put in order": "رُتِّبت الصفحات", "section heading corrected": "صُحِّح عنوان المسند",
  "Corrected section (proposal)": "عنوان المسند المصحَّح (اقتراح)",
  "This hadith's text is right, but the engine used the wrong section heading for it.": "نص هذا الحديث صحيح، لكن المحرّك أخذ له عنوان مسند غير عنوانه.",
  "In the source file the pages are out of order, and each volume's title page reads like a section heading.": "صفحات الملف المصدر غير مرتبة، وصفحة العنوان في كل مجلد تُقرأ كأنها عنوان مسند.",
  "Companion taken from the section heading, as stored:": "الصحابي المأخوذ من عنوان المسند، كما خُزِّن:", "corrected:": "بعد التصحيح:", "none": "لا أحد", "Score as stored:": "الدرجة كما خُزِّنت:",
  "When the last name in a chain matches no narrator, the engine puts the Companion named in the section heading there.": "إذا لم يطابق آخر اسم في السند راويًا، وضع المحرّك مكانه الصحابي المسمَّى في عنوان المسند.",
  "no score": "بلا درجة",
  "The names in the chain do not change, so the score stays the same.": "لا تتغير الأسماء في السند، فتبقى الدرجة كما هي.",
  "Score with the chain as cut:": "الدرجة بالسند كما قُطع:", "with the corrected chain:": "بالسند المصحَّح:",
  "The chain was cut short, and a chain with fewer names usually scores higher. The lower score is for the longer chain.": "كان السند مبتورًا، والسند الأقل أسماءً درجته أعلى في الغالب. والدرجة الأدنى هي للسند الأطول.",
  "Scored with the engine's own code. The corrected chains were not checked against hand-read chains.": "حُسبت الدرجة بشيفرة المحرّك نفسها. ولم تُقابَل الأسانيد المصحَّحة بأسانيد قُرئت يدويًّا.",
  "This hadith's text is right, but the engine misread its chain.": "نص هذا الحديث صحيح القطع، لكن المحرّك أخطأ قراءة سنده.",
  "The source file has a row of dots inside the chain, where a page holds only footnotes.": "في الملف المصدر سطر نقاط داخل السند، موضع صفحة ليس فيها إلا الحواشي.",
  "The correction is a proposal for Pax to adopt or reject; it is not canonical, and the chain score at the top of this page does not use it.": "التصحيح اقتراح لم يُعتمد بعد، ودرجة السند في أعلى الصفحة لا تستعمله.",
  "Names as extracted, from the collector's side.": "الأسماء كما استُخرجت، بدءًا من جهة المصنِّف.",
  "The corrected chain (a proposal, below) scores": "درجة السند المصحَّح (اقتراح، أدناه):", "The corrected chain (a proposal, below) gets no score.": "ليس للسند المصحَّح (اقتراح، أدناه) درجة.",
  "The source file has its pages out of order, so some hadiths lost text or took in text that is not theirs.": "صفحات الملف المصدر غير مرتبة، ففقدت بعض الأحاديث جزءًا من نصها أو دخل فيها ما ليس منها.",
  "The engine misses where some hadiths and chapter headings begin, so their text was added to the hadith before them.": "لا يتعرّف المحرّك على بداية بعض الأحاديث وعناوين الأبواب، فأُلحق نصها بالحديث الذي قبلها.",
  "The corrected text is a proposal for Pax to adopt or reject; it is not canonical, and the score on this page does not use it.": "النص المصحَّح اقتراح لم يُعتمد بعد، والدرجة في هذه الصفحة لا تستعمله.",
  "known defect": "خلل معروف",
  "wrong person": "راوٍ آخر", "probably wrong person": "راوٍ آخر على الأرجح", "The text says": "في النص", "; this row is someone else.": "، وهذه الترجمة لغيره.",
  "; the name could fit this row, but another person is meant.": "، وقد يوافق الاسم هذه الترجمة، لكن المقصود غيره.",
  "; the name could fit this row, but another person is probably meant.": "، وقد يوافق الاسم هذه الترجمة، لكن المقصود غيره على الأرجح.", "Likely:": "المرجَّح:",
  "In the newer data": "في البيانات الأحدث", "This name goes to the likely person.": "يشير هذا الاسم إلى الراوي المرجَّح.", "This name goes to another row that fits.": "يشير هذا الاسم إلى ترجمة أخرى توافقه.",
  "This name still goes to this row.": "ما زال هذا الاسم يشير إلى هذه الترجمة.", "This name goes to another wrong person.": "يشير هذا الاسم إلى راوٍ آخر غير المقصود أيضًا.",
  "The main version of the project's data, which is newer than the data shown here. It can change again after this date. The chain and the score on this page are not changed.": "النسخة الرئيسة من بيانات المشروع، وهي أحدث من البيانات المعروضة هنا، وقد تتغيّر بعد هذا التاريخ. ولم يتغيّر السند ولا الدرجة في هذه الصفحة.",
  "; that is a relative, not a name, but the engine looked the word up as a name.": "، وهذه صلة قرابة أو ولاء لا اسم، لكن المحرّك بحث عن الكلمة كأنها اسم.",
  "; that names nobody, but the engine looked the words up as a name.": "، وهذا لا يسمّي أحدًا، لكن المحرّك بحث عن الكلمات كأنها اسم.",
  "; this row is not the grandfather or grandmother meant there.": "، وليس صاحب هذه الترجمة الجدَّ المقصود أو الجدّة المقصودة.",
  "shared entry": "ترجمة مشتركة", "Own entry:": "الترجمة الخاصة بالمقصود:",
  "; this row opens with that person, but it is about people whom that person does not name.": "، وهذه الترجمة تبدأ باسمه، لكنها لمن روى عنهم ولم يسمّهم.",
  "This row is an entry for people whom a narrator leaves unnamed, and the person meant is one of them. The heading can name others.": "هذه الترجمة لمن أبهمهم الرواة، والمقصود واحد منهم. وقد يذكر العنوان غيره.",
  "This row is about people whom this narrator does not name. The table has no entry of this narrator's own.": "هذه الترجمة لمن أبهمهم هذا الراوي، وليست له في الجدول ترجمة خاصة به.",
  "This row is an entry for people whom a narrator leaves unnamed. Whether the person meant is one of them is not clear.": "هذه الترجمة لمن أبهمهم الرواة، ولم يتبيّن هل المقصود واحد منهم.",
  "This row is no person's own entry. It is about people whom a narrator leaves unnamed; the heading opens with that narrator and can hold several such entries.": "ليست هذه ترجمة خاصة بشخص واحد، بل هي لمن أبهمهم راوٍ فلم يسمّهم. ويبدأ العنوان باسم ذلك الراوي، وقد يجمع عدة تراجم من هذا النوع.",
  "chain ends too early": "السند ينتهي قبل تمامه", "The text goes on:": "ويتابع النص:", "The engine stopped here.": "وتوقّف المحرّك هنا.",
  "The last card comes from the section heading, not from the name read there, so one of these names may be in the chain after all.": "البطاقة الأخيرة مأخوذة من عنوان المسند لا من الاسم المقروء في موضعها، فقد يكون أحد هذه الأسماء في السند فعلًا.",
  "Names at the end of the isnad that this score leaves out:": "أسماء في آخر الإسناد لا تحسبها هذه الدرجة:", "(shown at the end of the chain below)": "(مذكورة في آخر السند أدناه)",
  "Whether a chain ends too early or leaves a name out was not checked for this book.": "لم يُفحص في هذا الكتاب هل ينتهي السند قبل تمامه أو يسقط منه اسم.",
  "A chain without this mark can be too short as well.": "وقد يكون سند بلا هذه العلامة ناقصًا أيضًا.",
  "After the end of the isnad the text goes on with:": "وبعد تمام الإسناد يتابع النص:",
  "first name missing": "الاسم الأول ساقط", "The route begins with:": "يبدأ الطريق بـ:", "The engine started after that.": "وبدأ المحرّك بعد ذلك.",
  "name left out": "اسم ساقط", "The text has here:": "في النص هنا:", "The engine passed over that.": "وتجاوزه المحرّك.",
  "two routes joined": "طريقان موصولان", "A new route begins here: the person before did not hear it from the person after.": "يبدأ هنا طريق جديد، فالذي قبله لم يسمعه من الذي بعده.",
  "isnad is over": "تمّ الإسناد", "The isnad ends here at the latest: what follows is no part of it.": "ينتهي الإسناد هنا على أبعد تقدير، وما بعده ليس منه.", "Left out here:": "والساقط هنا:",
  "Faults of reading in the chains this score uses:": "مواضع خلل في قراءة الأسانيد التي تستعملها هذه الدرجة:",
  "No chain here is marked as starting late, leaving a name out, joining two routes or running on after the isnad.": "لم يُعلَّم هنا سند سقط أوله أو سقط منه اسم أو وُصل فيه طريقان أو استمر بعد تمام الإسناد.",
  "A chain without these marks can have such a fault as well.": "وقد يكون في سند بلا هذه العلامات خلل من هذا النوع أيضًا.",
  "fault of reading": "خلل في القراءة", "The marks were set by a program; about one in twelve can be wrong. The stored chains and scores are unchanged.": "وضع العلامات برنامج، وقد تكون نحو علامة من كل اثنتي عشرة خاطئة. ولم تتغيّر الأسانيد والدرجات المخزّنة.",
  "No chain here is marked as ending too early.": "لم يُعلَّم هنا سند ينتهي قبل تمامه.",
  "Links in this score marked as going to the wrong person:": "روابط في هذه الدرجة معلَّمة بأنها تشير إلى راوٍ آخر:", "(marked in the isnad below)": "(معلَّمة في الإسناد أدناه)",
  "The candidate chain was not checked.": "لم يُفحص السند المقترح.",
  "No link here is marked as wrong. A link can still be wrong: the checks do not find every mistake.": "لم يُعلَّم هنا رابط خاطئ. وقد يكون فيها خطأ، لأن الفحوص لا تكشف كل خطأ.",
  "This hadith has no stored score.": "ليس لهذا الحديث درجة مخزّنة.", "The stored score still uses marked links.": "ما زالت الدرجة المخزّنة تستعمل روابط معلَّمة.",
  "The stored score does not use the marked links.": "لا تستعمل الدرجة المخزّنة الروابط المعلَّمة.",
  "Links without a mark can be wrong too: the checks do not find every mistake.": "وقد تكون روابط بلا علامة خاطئة أيضًا، لأن الفحوص لا تكشف كل خطأ.",
  "Written there most often:": "وأكثر ما كُتب فيها:",
  "Where such a link enters a score, the stored score still uses this row. More of its links can be wrong: the checks do not find every mistake.": "وإذا دخل رابط من هذه في درجة، فالدرجة المخزّنة ما زالت تستعمل هذه الترجمة. وقد تكون روابط أخرى لها خاطئة، لأن الفحوص لا تكشف كل خطأ.",
  "Groups with Sahih Muslim are unreliable: most were matched on the text of another hadith with the same printed number.": "المجموعات التي فيها صحيح مسلم غير موثوقة: أكثرها طوبق على نص حديث آخر له الرقم المطبوع نفسه.",
  "text replaced": "نص مُستبدَل",
  "The project's text file holds another hadith with the same printed number here. This is the unit's own text, matched by position.": "في ملف نصوص المشروع هنا حديث آخر له الرقم المطبوع نفسه. وهذا نص الحديث نفسه، حُدِّد بموضعه.",
  "In the project's text file this text runs on into other hadiths. Here it ends with its own hadith.": "يمتد هذا النص في ملف نصوص المشروع إلى أحاديث أخرى. وهو هنا ينتهي بانتهاء حديثه.",
  "A proposal, not canonical; the score does not use it.": "اقتراح لم يُعتمد بعد، والدرجة لا تستعمله.",
  "As the engine cut it": "كما قطعه المحرّك",
  "Corrected text": "النص المصحَّح",
  "Struck out: does not belong here. Only its opening words are shown.": "المشطوب ليس من هذا الحديث، ولا يظهر منه إلا أوله.",
  "Underlined: text that was missing.": "ما تحته خط كان ناقصًا.",
  "Names the engine reads in the chain change": "تتغير الأسماء التي يقرؤها المحرّك في السند",
  "Before": "قبل",
  "After": "بعد",
  "Names as extracted, from the collector's side. They are not matched to narrators or scored.": "الأسماء كما استُخرجت، بدءًا من جهة المصنِّف. لم تُربط برواة ولم تُحسب لها درجة.",
  "The engine's extractor finds no chain here.": "لا يجد المستخرِج سندًا هنا.",
  "Corroboration": "المتابعات والشواهد", "Stored group": "المجموعة المخزّنة", "Rebuilt group (proposal)": "المجموعة المعاد بناؤها (اقتراح)", "proposal": "اقتراح", "chain in doubt": "سند مشكوك فيه",
  "The stored list has no group for this hadith.": "ليس لهذا الحديث مجموعة في القائمة المخزّنة.",
  "The rebuilt list has no group for this hadith.": "ليس لهذا الحديث مجموعة في القائمة المعاد بناؤها.",
  "The rebuilt list gives the same group and the same score.": "تعطي القائمة المعاد بناؤها المجموعة نفسها والدرجة نفسها.",
  "The engine read part of the marked hadith's chain from another hadith's text. Do not rely on the score of this group.": "قرأ المحرّك جزءًا من سند الحديث المعلَّم من نص حديث آخر، فلا يُعتمد على درجة هذه المجموعة.",
  "Matched on each hadith's own text, comparing every pair with the same Companion. A proposal for Pax to adopt or reject; not canonical.": "طوبق كل حديث بنصه هو، مع مقارنة كل حديثين لهما الصحابي نفسه. اقتراح لم يُعتمد بعد.",
  // A18: the page «How to read this» and the legend under the network graph
  "Chain score": "درجة السند",
  ": the engine's probability that the chain transmitted the report faithfully, fusing every route it could bind. It is isnad-only; the firewalled matn layer is not shown.": ": احتمال أن السند نقل الخبر بأمانة، كما يقدّره المحرّك بدمج كل طريق استطاع ربطه. وهي مبنية على الإسناد وحده، أما طبقة المتن فمعزولة ولا تُعرض هنا.",
  "Interval": "النطاق",
  ": a 90% band from Monte-Carlo draws over narrator parameters (Item G). A narrow band means consistent evidence; a wide band means thin or conflicting biography evidence.": ": نطاق 90% من سحوبات مونت كارلو لمعاملات الرواة (البند G). النطاق الضيّق يعني أن الأدلة متّسقة، والواسع يعني أن أدلة التراجم قليلة أو متعارضة.",
  "Chain low point": "أدنى نقطة تراكمية",
  ": the narrator with the lowest cumulative reliability in the chain. By construction it is nearly always the first name the engine linked: usually the collector's shaykh, but a later man where the chain starts too late. So it does not single him out as weak. The": ": الراوي صاحب أدنى موثوقية تراكمية في السند. وهو بحكم طريقة الحساب أول اسم ربطه المحرّك براوٍ في الغالب الأعم: شيخ المصنِّف عادةً، أو راوٍ بعده إذا بدأ السند متأخرًا. فلا يدل ذلك على ضعفه خاصة. أما",
  "costliest hop": "الحلقة الأشد خفضًا للدرجة",
  "in the «Links» table is the single step that lowers the score most.": "في جدول «الروابط» فهي الخطوة الواحدة التي تخفض الدرجة أكثر من غيرها.",
  "Memory / honesty": "الضبط / العدالة",
  ": two latent traits fitted from the critics' words (graded-response model), on the model's latent scale; ± is the posterior standard deviation.": ": سمتان كامنتان مقدَّرتان من ألفاظ النقاد (نموذج الاستجابة المتدرّجة)، على مقياس النموذج الكامن. وما بعد ± هو الانحراف المعياري للتقدير.",
  "Synthesis row": "صف مركّب",
  ": a narrator rebuilt from Taqrib cross-references rather than a full Tahdhib biography. Evidence is thinner.": ": راوٍ أُعيد بناؤه من إحالات التقريب، لا من ترجمة كاملة في تهذيب الكمال. وأدلته أقل.",
  ": the badge follows the biographies (audit B7), not the engine's own mark, which is wrong for at least 412 narrators and missing for at least 237. Where the two differ, the narrator's page says so. The stored scores still use the engine's mark. No badge means that no clear statement was found, not that he was not a Companion.": ": تتبع الشارة كتب التراجم (الفحص B7)، لا علامة المحرّك، فهي خاطئة عند 412 راويًا على الأقل، وناقصة عند 237 على الأقل. وحيث يختلفان تذكر صفحة الراوي ذلك. وما زالت الدرجات المخزّنة تستعمل علامة المحرّك. وغياب الشارة يعني أنه لم يوجد نص صريح، لا أنه ليس صحابيًّا.",
  "Wrong person": "راوٍ آخر",
  ": a mark on a link that goes to someone else than the text means: the written name cannot be that narrator's (audit B10), or it could be, but another person of that name or by-name is meant (audit B11), or the text only says «his uncle», «his mother» or the like and the engine looked the word up as a name (audit D6), or it names nobody there, only «a man», «that» or a piece of a sentence (audits B13 and B15), or it says «his grandfather» or «his grandmother» and the engine took someone else (audit B14), or the row opens with the right name but is about people whom that narrator does not name (audit B22). Together that is almost one link in four. «Probably» marks the least certain check, where about one mark in fifteen may be false. Where such a link enters a score, the stored score still uses that narrator. A link without the mark can be wrong too. Where the project's newer data was compared (audit B33, for short names such as «Sufyan»), a line under the mark says where the same name goes there.": ": علامة على رابط يشير إلى غير من يقصده النص: فإما أن الاسم المكتوب لا يمكن أن يكون لهذا الراوي (الفحص B10)، أو أنه يمكن لكن المقصود شخص آخر بهذا الاسم أو اللقب (الفحص B11)، أو أن النص يقول فقط «عمه» أو «أمه» أو نحو ذلك فبحث المحرّك عن الكلمة كأنها اسم (الفحص D6)، أو أنه لا يسمّي أحدًا هناك، بل فيه «رجل» أو «ذلك» أو جزء من جملة (الفحصان B13 وB15)، أو أنه يقول «جده» أو «جدته» فأخذ المحرّك شخصًا آخر (الفحص B14)، أو أن الترجمة تبدأ بالاسم الصحيح لكنها لمن أبهمهم ذلك الراوي (الفحص B22). ومجموع ذلك قريب من رابط من كل أربعة. وعبارة «على الأرجح» لأقل الفحوص يقينًا، وقد تكون فيه نحو علامة من كل خمس عشرة خاطئة. وإذا دخل رابط كهذا في درجة، فالدرجة المخزّنة ما زالت تستعمل ذلك الراوي. وقد يكون رابط بلا علامة خاطئًا أيضًا. وحيث قورنت البيانات الأحدث للمشروع (الفحص B33، في الأسماء القصيرة مثل «سفيان»)، يذكر سطر تحت العلامة إلى أين يشير الاسم نفسه فيها.",
  "Chain ends too early": "السند ينتهي قبل تمامه",
  ": a mark behind a stored chain that stops before the isnad does (audit B16, Six Books and Musnad Aḥmad only). The names the text goes on with stand behind the last card; they are no cards, because the engine never looked them up. That is so in 68% of these chains, and 73% of the scored hadiths there use one, so their scores leave out at least one step, often the Companion.": ": علامة بعد سند مخزَّن يقف قبل نهاية الإسناد (الفحص B16، في الكتب الستة ومسند أحمد فقط). والأسماء التي يتابع بها النص مذكورة بعد البطاقة الأخيرة، وليست بطاقات لأن المحرّك لم يبحث عنها أصلًا. وهذا حال 68% من هذه الأسانيد، و73% من الأحاديث ذات الدرجة في هذه الكتب تستعمل واحدًا منها، فدرجاتها تترك خطوة على الأقل، هي الصحابي في كثير من الأحيان.",
  "Fault of reading": "خلل في القراءة",
  ": a mark at a place where a stored chain does not follow the text (audit B19, Six Books and Musnad Aḥmad only): the first name is missing, a name is left out between two cards, two routes are joined into one, or the chain runs on after the isnad is over. The names left out are no cards, because the engine never looked them up. That is so in 26% of these chains, and 23% of the scored hadiths there use one. The marks were set by a program; about one in twelve can be wrong.": ": علامة في موضع لا يوافق فيه السند المخزَّن النص (الفحص B19، في الكتب الستة ومسند أحمد فقط): فإما أن الاسم الأول ساقط، أو أن اسمًا سقط بين بطاقتين، أو أن طريقين وُصلا في سند واحد، أو أن السند يستمر بعد تمام الإسناد. والأسماء الساقطة ليست بطاقات لأن المحرّك لم يبحث عنها أصلًا. وهذا حال 26% من هذه الأسانيد، و23% من الأحاديث ذات الدرجة في هذه الكتب تستعمل واحدًا منها. والعلامات وضعها برنامج، وقد تكون نحو علامة من كل اثنتي عشرة خاطئة.",
  "Taqrib grade": "مرتبة التقريب",
  ": shown for comparison only. It was held out and never used to fit the model, so it is an independent check.": ": تُعرض للمقارنة فقط. حُجبت عن النموذج ولم تُستعمل في بنائه قط، فهي فحص مستقل.",
  "No ṣaḥīḥ/ḍaʿīf labels": "لا أحكام بالصحة أو الضعف",
  ": by design (round 112). Scores are evidence-weighted estimates, not rulings.": ": هذا مقصود (الجولة 112). فالدرجات تقديرات موزونة بالأدلة، وليست أحكامًا.",
  "Known data issues": "عيوب معروفة في البيانات",
  "are listed in docs/IMPROVEMENT_PLAN.md (for example, Bukhari 1's text runs into the editor's introduction, and Muslim's numbers restart in each kitāb).": "مذكورة في docs/IMPROVEMENT_PLAN.md (مثلًا: يختلط نص الحديث الأول في البخاري بمقدمة المحقِّق، وتبدأ أرقام صحيح مسلم من جديد في كل كتاب من كتبه).",
  "Node colour: memory posterior (red weak → green strong; grey = no posterior). Edge colour: graph provenance —": "لون الدائرة: تقدير الضبط (الأحمر ضعيف، والأخضر قوي، والرمادي بلا تقدير). ولون الخط: مصدر رابطة الشبكة:",
  ". Most-used = appears in most chains.": ". والأكثر استعمالًا هو الوارد في أكثر الأسانيد.",
  // A19: sentences that were still English, then the tooltips
  "Loading…": "جارٍ التحميل…",
  "Loading the canonical stack…": "جارٍ تحميل البيانات المعتمدة…",
  "Starting": "بدء التحميل",
  "Read-only presentation of the frozen canonical stack (data/canonical).": "عرض للقراءة فقط للبيانات المعتمدة المجمَّدة (data/canonical).",
  "For a stratified sample of units, the engine re-scored each chain 200 times, drawing every narrator's parameters from their posteriors. The 90% band (S_05 to S_95) shows how much the score depends on uncertain narrator evidence. Wide bands mean thin or conflicting biographies.": "في عيّنة طبقية من الوحدات أعاد المحرّك حساب درجة كل سند 200 مرة، وسحب في كل مرة معاملات كل راوٍ من توزيع تقديرها. ويبيّن نطاق 90% (من S_05 إلى S_95) مقدار اعتماد الدرجة على أدلة غير يقينية في الرواة. والنطاق الواسع يعني أن أدلة التراجم قليلة أو متعارضة.",
  "The Taqrīb grade was": "مرتبة التقريب",
  "never used to fit the model": "لم تُستعمل في بناء النموذج قط",
  ", so it is an independent check. Each row groups narrators by Ibn Ḥajar's rank and shows the spread of the engine's memory (ḍabṭ) posterior: whiskers p10–p90, box p25–p75, line = median, dashed line = 0 on the latent scale (−3…+3). If the engine agrees with Ibn Ḥajar, the boxes move left down the table.": "، فهي فحص مستقل. يجمع كل صف الرواة بحسب مرتبتهم عند ابن حجر، ويبيّن توزّع تقدير الضبط في المحرّك: الخط الأفقي من p10 إلى p90، والصندوق من p25 إلى p75، والخط العمودي هو الوسيط، والخط المتقطع هو الصفر على المقياس الكامن (−3…+3). فإن وافق المحرّك ابنَ حجر مالت الصناديق إلى اليسار كلما نزلنا في الجدول.",
  "Spearman correlation between rank (2 = strongest … 12 = weakest) and memory posterior:": "معامل ارتباط سبيرمان بين المرتبة (2 = الأقوى … 12 = الأضعف) وتقدير الضبط:",
  "This is every graded narrator with a posterior, not the frozen benchmark cohort (results/frozen_cohort_keys.json) behind the project's 0.708 headline. The two numbers are not comparable. Re-measured from the stored files, the headline is 0.708 over 1,391 well-documented narrators (docs/proposals/taqrib_spearman.md).": "يشمل هذا كل راوٍ له مرتبة وتقدير، لا مجموعة المقارنة المجمَّدة (results/frozen_cohort_keys.json) التي بُني عليها رقم المشروع المعلن 0.708. ولا يُقارَن أحد الرقمين بالآخر. وعند إعادة القياس من الملفات المخزّنة كان الرقم المعلن 0.708، وعدد الرواة فيه 1,391 ممن أدلتهم وافية (docs/proposals/taqrib_spearman.md).",
  "Companions (rank 1) are shown but not in the correlation. These are narrator grades, not hadith grades: no ṣaḥīḥ/ḍaʿīf label is implied.": "ويظهر الصحابة (المرتبة 1) في الجدول ولا يدخلون في الارتباط. وهذه مراتب رواة لا مراتب أحاديث، فلا يُفهم منها حكم بالصحة أو الضعف.",
  "Rebuild the index to see this page (explorer/build_index.py).": "أعد بناء الفهرس لترى هذه الصفحة (explorer/build_index.py).",
  "For each chain the engine records the narrator with the lowest": "يسجّل المحرّك لكل سند الراوي صاحب أدنى موثوقية",
  "cumulative": "تراكمية",
  "reliability, counted from the Companion's side. Along a single chain that value can only fall, so the low point is the first name the engine linked in 99.2% of single-chain units (audit B4). That is usually the collector's own shaykh, but 5,234 scored hadiths of the Six Books and Musnad Aḥmad use a chain that starts after him (audit B19). This list therefore shows the": "محسوبةً من جهة الصحابي. وهذه القيمة لا يمكن إلا أن تنخفض على امتداد السند الواحد، فأدنى نقطة هي أول اسم ربطه المحرّك براوٍ في 99.2% من الوحدات ذات السند الواحد (الفحص B4). وهو في العادة شيخ المصنِّف نفسه، لكن 5,234 حديثًا ذا درجة في الكتب الستة ومسند أحمد تعتمد درجته على سند يبدأ بعده (الفحص B19). فما تعرضه هذه القائمة هو",
  "most-used first links": "أكثر الحلقات الأولى استعمالًا",
  ". It does not rank narrators by weakness. For the step that costs a chain most, open «Links» under any chain and look for the costliest hop.": ". وهي لا ترتّب الرواة بحسب الضعف. ولمعرفة الخطوة التي تخفض درجة السند أكثر من غيرها، افتح «الروابط» تحت أي سند وابحث عن الحلقة الأشد خفضًا للدرجة.",
  "Matches ignore harakat and alef / ya / ta-marbuta spelling differences.": "لا يتأثر البحث بالحركات ولا باختلاف رسم الألف والياء والتاء المربوطة.",
  "Matches ignore harakat and alef/ya/ta-marbuta spelling differences.": "لا يتأثر البحث بالحركات ولا باختلاف رسم الألف والياء والتاء المربوطة.",
  "Substring match that ignores harakat, tatweel and alef / ya / ta-marbuta spelling differences, in every book.": "يبحث عن أي جزء من النص في كل كتاب، ولا يتأثر بالحركات والتطويل ولا باختلاف رسم الألف والياء والتاء المربوطة.",
  "Matches ignore harakat and common spelling variants. Each book's text loads the first time you search it.": "لا يتأثر البحث بالحركات ولا باختلافات الرسم الشائعة. ويُحمَّل نص كل كتاب عند أول بحث فيه.",
  "All books (loads ~46 MB)": "كل الكتب (يُحمَّل نحو 46 ميغابايت)",
  "This unit has no fused score (chain could not be fully bound or is a non-isnad unit).": "ليس لهذه الوحدة درجة مدمجة: إما أن سندها لم يُربط كاملًا، أو أنها ليست وحدة ذات إسناد.",
  "This unit has no fused score: its chain could not be fully bound, or it is not an isnad unit.": "ليس لهذه الوحدة درجة مدمجة: إما أن سندها لم يُربط كاملًا، أو أنها ليست وحدة ذات إسناد.",
  "No extracted verdicts — this narrator's score rests on priors, which is why the uncertainty is wide.": "لم تُستخرج أقوال للنقاد في هذا الراوي. فدرجته مبنية على القيم الأولية للنموذج، ولذلك كان نطاق عدم اليقين واسعًا.",
  "No extracted verdicts. This narrator's score rests on priors, which is why the uncertainty is wide.": "لم تُستخرج أقوال للنقاد في هذا الراوي. فدرجته مبنية على القيم الأولية للنموذج، ولذلك كان نطاق عدم اليقين واسعًا.",
  "unbound link: no hop parameters": "حلقة غير مربوطة: لا معاملات لها",
  "No chain extracted.": "لم يُستخرج سند.",
  "(text not available for this unit)": "(النص غير متاح لهذه الوحدة)",
  "in this edition.": "في هذه الطبعة.",
  "in this edition, because its numbers restart in each kitāb.": "في هذه الطبعة، لأن الترقيم يبدأ فيه من جديد في كل كتاب من كتبه.",
  "in this edition, because its numbers restart in each chapter.": "في هذه الطبعة، لأن الترقيم يبدأ فيه من جديد في كل باب.",
  "This printed number is listed in a matn cluster, but it repeats in this book, so which unit belongs to the cluster cannot be told. Not shown.": "هذا الرقم المطبوع مذكور في مجموعة متن، لكنه يتكرر في هذا الكتاب، فلا يُعرف أي وحدة هي المقصودة في المجموعة. ولذلك لا تُعرض.",
  "Showing 80: units where this narrator is the chain low point first, then lowest scores.": "تظهر 80 وحدة: أولًا ما كان هذا الراوي أدنى نقطة تراكمية فيه، ثم الأدنى درجة.",
  "Switch the interface language": "غيّر لغة الواجهة",
  "number": "الرقم",
  "teacher and student network": "شبكة الشيوخ والتلاميذ",
  "Copy a permanent link to this exact unit": "انسخ رابطًا دائمًا إلى هذه الوحدة بعينها",
  "90% Monte-Carlo interval": "نطاق مونت كارلو 90%",
  "name as read in the text": "الاسم كما قُرئ في النص",
  "Row synthesised from Taqrib cross-references (uid > 9830), thinner evidence": "صف مركّب من إحالات التقريب (uid > 9830)، وأدلته أقل",
  "Row synthesised from Taqrib cross-references (uid > 9830): thinner evidence": "صف مركّب من إحالات التقريب (uid > 9830)، وأدلته أقل",
  "Posterior key entry|header[:20] collides across rows": "مفتاح التقدير (entry|header[:20]) مشترك بين أكثر من صف",
  "Lowest cumulative reliability in the chain. By construction this is nearly always the first name the engine linked (audit B4), not a judgement on the narrator.": "أدنى موثوقية تراكمية في السند. وهو في الغالب الأعم أول اسم ربطه المحرّك براوٍ بحكم طريقة الحساب (الفحص B4)، وليس حكمًا على الراوي.",
  "Lowest cumulative reliability in the chain: the collector's shaykh by construction, not a judgement on him (audit B4).": "أدنى موثوقية تراكمية في السند: وهو شيخ المصنِّف بحكم طريقة الحساب، وليس حكمًا عليه (الفحص B4).",
  "(lowest cumulative reliability; the first name the engine read, by construction, not a judgement on him; the collector's shaykh is missing)": "(أدنى موثوقية تراكمية؛ وهو أول اسم قرأه المحرّك بحكم طريقة الحساب، وليس حكمًا عليه؛ واسم شيخ المصنِّف غير موجود في هذا السند المخزَّن)",
  "Lowest cumulative reliability in the chain: the first name the engine read, by construction, not a judgement on him; the collector's shaykh is missing (audit B4).": "أدنى موثوقية تراكمية في السند: وهو أول اسم قرأه المحرّك بحكم طريقة الحساب، وليس حكمًا عليه؛ واسم شيخ المصنِّف غير موجود في هذا السند المخزَّن (الفحص B4).",
  "(lowest cumulative reliability; the first name the engine could link, by construction, not a judgement on him; a name before him has no narrator)": "(أدنى موثوقية تراكمية؛ وهو أول اسم ربطه المحرّك براوٍ بحكم طريقة الحساب، وليس حكمًا عليه؛ وقبله اسم لم يُربط براوٍ)",
  "Lowest cumulative reliability in the chain: the first name the engine could link, by construction, not a judgement on him; a name before him has no narrator (audit B4).": "أدنى موثوقية تراكمية في السند: وهو أول اسم ربطه المحرّك براوٍ بحكم طريقة الحساب، وليس حكمًا عليه؛ وقبله اسم لم يُربط براوٍ (الفحص B4).",
  "(lowest cumulative reliability; not a judgement on him)": "(أدنى موثوقية تراكمية؛ وليس حكمًا عليه)",
  "Lowest cumulative reliability in the chain: not a judgement on him (audit B4).": "أدنى موثوقية تراكمية في السند، وليس ذلك حكمًا عليه (الفحص B4).",
  "The man known by this name, the only row that fits it, or the only one that is a known teacher or student of his neighbours in the chain. A proposal, not confirmed.": "هو المشهور بهذا الاسم، أو صاحب الترجمة الوحيدة التي توافقه، أو الوحيد المعروف بأنه شيخ لمن يجاوره في السند أو تلميذ له. وهذا اقتراح لم يُتحقَّق منه.",
  "Lowest p_link × fidelity × honesty among this chain's hops that have Layer-3 values": "أدنى حاصل ضرب P_link والأمانة والعدالة بين حلقات هذا السند التي لها قيم في الطبقة 3",
  "No teacher–student edge in the graph: the engine falls back to an era-gate estimate of the link": "لا رابطة في الشبكة بين هذا الشيخ وهذا التلميذ، فيقدّر المحرّك الرابط من فحص تعاصر الراويين",
  "probability the student really heard this teacher": "احتمال أن التلميذ سمع من هذا الشيخ فعلًا",
  "hop fidelity": "أمانة النقل في الحلقة",
  "The printed number repeats in this book; this may be the wrong unit of that number": "يتكرر الرقم المطبوع في هذا الكتاب، فقد تكون هذه وحدة أخرى لها الرقم نفسه",
  "Held-out benchmark: never used to fit the model": "مقياس محجوب: لم يُستعمل في بناء النموذج قط",
  // A20: the engine's codes in plain words
  "strong praise": "تعديل قوي", "The words count as strong praise of his reliability, such as «thiqa».": "تُعدّ الألفاظ تعديلًا قويًّا، مثل «ثقة».",
  "moderate praise": "تعديل متوسط", "The words count as moderate praise, such as «ṣadūq».": "تُعدّ الألفاظ تعديلًا متوسطًا، مثل «صدوق».",
  "faint praise": "تعديل يسير", "The words count as faint praise, such as «shaykh».": "تُعدّ الألفاظ تعديلًا يسيرًا، مثل «شيخ».",
  "listed among the reliable": "مذكور في الثقات", "The critic only lists him in a book of reliable narrators and gives no verdict in words.": "ذكره الناقد في كتاب من كتب الثقات فقط، ولم يحكم عليه بلفظ.",
  "support only": "للاعتبار فقط", "Abu Hatim's «shaykh»: in his usage, a man whose hadith is written down and examined but is no proof alone.": "لفظ «شيخ» عند أبي حاتم: يُكتب حديثه ويُنظر فيه، ولا يُحتج به وحده.",
  "written down, not proof": "يُكتب ولا يُحتج به", "Abu Hatim's «his hadith is written down but not used as proof».": "قول أبي حاتم: «يكتب حديثه ولا يحتج به».",
  "errors in transmission": "مأخذ على الضبط", "The words fault how accurately he transmits, not his honesty.": "تنتقد الألفاظ ضبطه في النقل، لا عدالته.",
  "mild criticism": "جرح يسير", "The words count as mild criticism.": "تُعدّ الألفاظ جرحًا يسيرًا.",
  "clear criticism": "جرح صريح", "The words count as clear criticism.": "تُعدّ الألفاظ جرحًا صريحًا.",
  "severe criticism": "جرح شديد", "The words count as severe criticism.": "تُعدّ الألفاظ جرحًا شديدًا.",
  "severest criticism": "أشد الجرح", "The severest level. It also holds a few milder-sounding phrases that al-Bukhari uses in this sense, such as «fīhi naẓar».": "أشد مراتب الجرح. وفيها أيضًا عبارات لفظها أخف يستعملها البخاري بهذا المعنى، مثل «فيه نظر».",
  "memory changed": "تغيّر حفظه", "The words say that his memory changed or that he became confused.": "تقول الألفاظ إن حفظه تغيّر أو إنه اختلط.",
  "among the foremost": "من المقدَّمين", "The words rank him high among others, such as a teacher's pupils.": "تقدّمه الألفاظ على غيره، كأصحاب شيخ من الشيوخ.",
  "not among the foremost": "ليس من المقدَّمين", "The words say that he is not one of a teacher's foremost pupils.": "تقول الألفاظ إنه ليس من كبار أصحاب شيخ من الشيوخ.",
  "differed from others": "خالف غيره", "The words say that he contradicted what others transmit.": "تقول الألفاظ إنه خالف الناس في روايته.",
  "no reading given": "بلا قراءة", "The table of readings has no entry for this phrase. This page does not show whether the model used it in another way.": "ليس لهذه العبارة مدخل في جدول القراءات. ولا تبيّن هذه الصفحة هل استعملها النموذج بطريقة أخرى.",
  "misread": "قراءة خاطئة", "That man is:": "وهو:",
  "two men": "رجلان", "several men": "عدة رجال", "This row also holds the biography of:": "في هذه الترجمة أيضًا ترجمة:",
  "The engine did not separate them.": "لم يفصل المحرّك بينهم.",
  "Its Companion mark for this row comes from words in that other biography.": "وعلامة الصحبة التي وضعها المحرّك هنا مأخوذة من ألفاظ في تلك الترجمة الأخرى.",
  "A link leads to the man's own row, where one was found.": "والرابط يفتح ترجمة الرجل نفسه إن وُجدت.",
  "The source denies this word:": "المصدر ينفي هذا اللفظ:", "This word is only a part of what the source says:": "هذا اللفظ جزء فقط مما في المصدر:",
  "The source doubts this word:": "المصدر يشك في هذا اللفظ:", "The source does not say this word of him:": "المصدر لا يقول هذا اللفظ فيه:",
  "The source only asks about this word, and the answer is otherwise:": "ورد هذا اللفظ في المصدر سؤالًا، والجواب بخلافه:",
  "The source says this of another man:": "المصدر يقول هذا في رجل آخر:", "This sentence stands in the biography of another man:": "هذه العبارة في ترجمة رجل آخر:",
  "The word is struck out, and the sentence of the source stands below it.": "اللفظ مشطوب، وتحته عبارة المصدر.",
  "The model did not use these verdicts, so his stored memory and honesty do not depend on them.": "لم يستعمل النموذج هذه الأقوال، فلا يتوقف عليها ما خُزِّن من ضبطه وعدالته.",
  "His stored memory and honesty would be the same without these words.": "ولا يتغير ما خُزِّن من ضبطه وعدالته لو حُذفت هذه الألفاظ.",
  "His stored memory and honesty, and the scores made from them, still use the wrong words.": "وما خُزِّن من ضبطه وعدالته، والدرجات المبنية عليهما، ما زالت تستعمل الألفاظ الخاطئة.",
  "The engine joined another man's biography to this row, so other verdicts here can be about that man too.": "وقد ضمّ المحرّك ترجمة رجل آخر إلى هذه الترجمة، فقد تكون أقوال أخرى هنا في ذلك الرجل أيضًا.",
  "Verdicts without a mark can be wrong too: only some kinds of mistake were searched for.": "وقد يكون في الأقوال التي بلا علامة خطأ أيضًا، فلم يُبحث إلا عن بعض أنواع الأخطاء.",
  "The engine took this word from inside another word:": "أخذ المحرّك هذا اللفظ من داخل كلمة أخرى:",
  "In the source these are the words of another critic:": "هذا في المصدر كلام ناقد آخر:",
  "The critic in the table asked or reported. The answer is another critic's:": "الناقد المذكور في الجدول سائل أو ناقل، والجواب لناقد آخر:",
  "The engine joined several names into one critic. These are the words of one of them:": "جعل المحرّك عدة أسماء ناقدًا واحدًا، وهذا كلام أحدهم:",
  "This is the month Dhu al-Hijja, not a verdict:": "هذا شهر ذي الحجة، وليس حكمًا:",
  "Here the word means a pilgrimage or a year, not a verdict:": "المراد هنا حجّة من الحج أو سنة، لا حكم على الراوي:",
  "These words introduce another man of the same name:": "هذه العبارة تعريف برجل آخر له الاسم نفسه:",
  "Here the word belongs to what is being told. It is not a verdict on him:": "هذا اللفظ هنا من سياق الخبر، وليس حكمًا عليه:",
  "Here the word is part of a name:": "هذا اللفظ هنا جزء من اسم:",
  "Here the word is about an argument. It is not a verdict on him:": "الكلام هنا على دليل أو احتجاج، وليس حكمًا عليه:",
  "The source says this of a hadith, not of him:": "المصدر يقول هذا في حديث، لا في الراوي:",
  "Here the word has another meaning. It is not a verdict on him:": "للفظ هنا معنى آخر، وليس حكمًا عليه:",
  "The source only asks about this word, and the answer is not a yes:": "ورد هذا اللفظ في المصدر سؤالًا، ولم يكن الجواب بنعم:",
  // A30: who is meant by a critic's name
  "This is another name of:": "هذا اسم آخر للناقد:",
  "A pupil and his teacher stand in one name here. The words are the teacher's:": "اجتمع هنا اسم التلميذ واسم شيخه، والكلام للشيخ، وهو:",
  "Several critics stand in one name here:": "اجتمع هنا عدة نقاد في اسم واحد، وهم:",
  "Two names were run together here. The words are those of:": "دُمج هنا اسمان، وصاحب الكلام:",
  "«His father»: a son quotes him. The critic is:": "«أبيه» هنا في كلام ينقله عنه ابنه، والناقد هو:",
  "The name alone does not say who this is. From the passage it is:": "الاسم وحده لا يبيّن المقصود، ويتبيّن من السياق أنه:",
  "The passage shows that these are the words of:": "يتبيّن من السياق أن هذا كلام:",
  "The source does not name this critic.": "لا يسمّي المصدر هذا الناقد.",
  "It is not clear which critic is meant.": "لم يتبيّن أيّ ناقد هو المقصود.",
  "The source means somebody who is not among the critics of the table.": "المقصود في المصدر شخص ليس من نقاد الجدول.",
  "In the source this is not the verdict of a critic.": "ليس هذا في المصدر حكمَ ناقد.",
  "counted twice": "محسوب مرتين",
  "A critic stands here under more than one name, so the model counts him more than once:": "ورد هنا ناقد بأكثر من اسم، فيحسبه النموذج أكثر من مرة:",
  "With one name for each critic most scores would change only very little.": "ولو كان لكل ناقد اسم واحد لما تغيّر أكثر الدرجات إلا قليلًا جدًا.",
  "One reader settled who is meant, and a few names can be wrong.": "وعيّن المقصودَ قارئ واحد، وقد يقع الخطأ في أسماء قليلة.",
  "Those critics are:": "وهم النقاد:", "That critic is:": "وهو الناقد:", "other critic": "ناقد آخر",
  "In a new sample of 60 words the critic in the table was wrong every time, and the name given here was right every time. A few other names can still be wrong.": "وفي عينة جديدة من ٦٠ لفظًا كان الناقد المذكور في الجدول خطأً في كل مرة، وكان الاسم المذكور هنا صوابًا في كل مرة. وقد يبقى الخطأ في أسماء قليلة أخرى.",
  "The passage of the source stands below them.": "وتحتها عبارة المصدر.",
  "The model weighed the words as if the critic in the table had said them. With the right critics most scores would change only very little.": "وقد وزن النموذج هذه الألفاظ كأن قائلها الناقد المذكور في الجدول. ولو نُسبت إلى قائليها لما تغيّر أكثر الدرجات إلا قليلًا جدًا.",
  "This row was put together from several books by likeness of names, so a verdict here can be about another man.": "جُمعت هذه الترجمة من كتب عدة بتشابه الأسماء، فقد يكون قول منها في رجل آخر.",
  "al-Jarh wa al-Taʿdil": "الجرح والتعديل", "Mizan al-Iʿtidal": "ميزان الاعتدال", "Lisan al-Mizan": "لسان الميزان", "al-Kamil": "الكامل", "al-Majruhin": "المجروحين",
  "al-Duʿafaʾ of al-ʿUqayli": "الضعفاء للعقيلي", "al-Tarikh al-Kabir": "التاريخ الكبير", "Tahdhib al-Tahdhib": "تهذيب التهذيب",
  "in general": "عام", "The verdict is about the narrator as a whole.": "الحكم على الراوي عمومًا.",
  "with one teacher": "في شيخ واحد", "The verdict is about what he transmits from one teacher, or his place among that teacher's pupils.": "الحكم على روايته عن شيخ واحد، أو على منزلته بين أصحابه.",
  "except with one teacher": "إلا في شيخ واحد", "The verdict is about everything he transmits except from one teacher.": "الحكم على روايته كلها إلا عن شيخ واحد.",
  "for part of his life": "في مرحلة من حياته", "The words speak of a change in his memory or of his later years.": "تتكلم الألفاظ عن تغيّر حفظه أو عن آخر عمره.",
  "in both entries": "في الترجمتين", "The student's entry names the teacher, and the teacher's entry names the student.": "ترجمة التلميذ تذكر الشيخ، وترجمة الشيخ تذكر التلميذ.",
  "in the student's entry": "في ترجمة التلميذ", "Found in the list of teachers in the student's entry. The teacher's entry did not confirm it.": "وُجدت في قائمة الشيوخ في ترجمة التلميذ، ولم تؤكدها ترجمة الشيخ.",
  "in the teacher's entry": "في ترجمة الشيخ", "Found in the list of students in the teacher's entry. The student's entry did not confirm it.": "وُجدت في قائمة التلاميذ في ترجمة الشيخ، ولم تؤكدها ترجمة التلميذ.",
  "from the earlier graph": "من الشبكة السابقة", "Taken over from an earlier version of the graph, because the lists in one of the two entries were not read.": "نُقلت من نسخة سابقة من الشبكة، لأن قوائم إحدى الترجمتين لم تُقرأ.",
  "named as a relative": "مذكور بالقرابة", "An entry names one of the two only as a relative, such as «his father», and the program worked out who is meant.": "تذكر إحدى الترجمتين أحدهما بقرابته فقط، مثل «أبيه»، واستنتج البرنامج من المقصود.",
  "found on a second search": "وُجدت ببحث ثانٍ", "Missed at first, then found in the list of one of the two entries by a second, targeted search.": "فاتت أولًا، ثم وُجدت في قائمة إحدى الترجمتين ببحث ثانٍ موجَّه.",
  "from a repaired entry": "من ترجمة مُصلَحة", "Kept from one of eight entries that were added or repaired separately.": "أُبقيت من إحدى ثماني تراجم أُضيفت أو أُصلحت على حدة.",
};
const AR_RX = [
  [/^(\d+) chain\(s\) found, (\d+) used in the fusion(?:\.| —) [Cc]orroboration across routes lifted the score from the best single route \((.+)\)\.$/, "وُجد $1 طريق، واستُعمل $2 في الدمج. ورفع تعدد الطرق الدرجة عن درجة أفضل طريق منفرد ($3)."],
  [/^Tahdhib-core score \([^)]*\): ([\d.]+%), after trimming (\d+) post-horizon hop\(s\)\.$/, "درجة تهذيب الكمال (الرواة الموثَّقة أدلتهم فقط): $1، بعد حذف حلقات خارج نطاق تهذيب الكمال، وعددها $2."],
  [/^(\d+) of (\d+) verdicts here hold words of another critic than the one named\.$/, "$1 من $2 من الأقوال هنا فيها ألفاظ لناقد غير المذكور."],
  [/^(\d+) of (\d+) verdicts here hold a word that the source does not say of him\.$/, "$1 من $2 من الأقوال هنا فيها لفظ لا يقوله المصدر في هذا الراوي."],
  [/^over (\S+) narrators\. Negative means agreement\.$/, "وعدد الرواة $1. والقيمة السالبة تعني الاتفاق."],
  [/^(\S+) of (\S+) grade phrases fit no rank and are left out\.$/, "ولم توافق $1 من $2 من عبارات المراتب أي مرتبة، فتُركت."],
  [/^(\d+) units carry the printed number (.+)$/, "الوحدات ذات الرقم المطبوع $2 عددها $1"],
  [/^Showing position (\d+)\. All of them:$/, "وتظهر هنا الوحدة في الموضع $1. وهذه مواضعها كلها:"],
  [/^No unit numbered (\S+) in (.+)\. Numbering follows the printed edition; some numbers are absent\.$/, "لا وحدة برقم $1 في $2. والترقيم هو ترقيم الطبعة، وبعض الأرقام غير موجود فيها."],
  [/^[Nn]o narrator (\S+?)\.?$/, "لا راوي برقم $1."],
  [/^(\S+ \S+) · not found in the index$/, "$1 · غير موجود في الفهرس"],
  [/^(\d+\+?) match\(es\)\.$/, "عدد النتائج: $1."],
  [/^(\d+) match\(es\), showing the 60 who appear in most chains\.$/, "عدد النتائج: $1، ويظهر منها 60 راويًا هم الأكثر ورودًا في الأسانيد."],
  [/^Searching (.+)…$/, "يجري البحث في $1…"],
  [/^Canonical stack: (.+)$/, "البيانات المعتمدة: $1"],
  [/^Index built from data\/canonical in ([\d.]+)s · read-only presentation layer$/, "بُني الفهرس من data/canonical في $1 ثانية · طبقة عرض للقراءة فقط"],
  [/^(\S+) narrators · (\S+) units · read-only presentation of the frozen canonical stack$/, "الرواة: $1 · الوحدات: $2 · عرض للقراءة فقط للبيانات المعتمدة المجمَّدة"],
  [/^([\d.]+) MB received$/, "وصل $1 ميغابايت"],
  [/^Could not load the data: (.+)$/, "تعذّر تحميل البيانات: $1"],
  [/^mean (\S+) ± (\S+)$/, "المتوسط $1 ± $2"],
  [/^memory (\S+)$/, "الضبط $1"],
  [/^teachers \((\d+)\)$/, "الشيوخ ($1)"],
  [/^students \((\d+)\)$/, "التلاميذ ($1)"],
  [/^teachers \((\d+), (\d+) most-used shown\)$/, "الشيوخ ($1، يظهر منهم $2 الأكثر استعمالًا)"],
  [/^students \((\d+), (\d+) most-used shown\)$/, "التلاميذ ($1، يظهر منهم $2 الأكثر استعمالًا)"],
  [/^costliest hop (×[\d.]+)$/, "الحلقة الأشد خفضًا للدرجة $1"],
  [/^P_link, fidelity and honesty are the engine's Layer-3 edge parameters .* tadlis tier instead\. The costliest hop is the one [^;]* is lowest\.$/, "قيم P_link والأمانة والعدالة هي معاملات الروابط في الطبقة 3 من المحرّك (ent20h). وحيث لا رابطة في الطبقة 3 يحسب المحرّك الحلقة من فحص تعاصر الراويين ومرتبة التدليس. والحلقة الأشد خفضًا للدرجة هي التي حاصل ضرب قيمها الثلاث هو الأدنى."],
  [/^P_link, fidelity and honesty are the engine's Layer-3 edge parameters .* tadlis tier instead\. The costliest hop is the one .* is lowest; (\d+) hop\(s\) .* not compared\.$/, "قيم P_link والأمانة والعدالة هي معاملات الروابط في الطبقة 3 من المحرّك (ent20h). وحيث لا رابطة في الطبقة 3 يحسب المحرّك الحلقة من فحص تعاصر الراويين ومرتبة التدليس. والحلقة الأشد خفضًا للدرجة هي التي حاصل ضرب قيمها الثلاث هو الأدنى. ولم تدخل في المقارنة حلقات بلا قيم في الطبقة 3، وعددها $1."],
  [/^P_link, fidelity and honesty are the engine's Layer-3 edge parameters .* tadlis tier instead\. No hop here has Layer-3 values, so no costliest hop is marked\.$/, "قيم P_link والأمانة والعدالة هي معاملات الروابط في الطبقة 3 من المحرّك (ent20h). وحيث لا رابطة في الطبقة 3 يحسب المحرّك الحلقة من فحص تعاصر الراويين ومرتبة التدليس. وليس هنا حلقة لها قيم في الطبقة 3، فلم تُعلَّم حلقة."],
  [/^(\d+) word\(s\)$/, "$1 كلمة"],
  [/^(\d+) of (\d+) links in the stored chains go to the wrong person\.$/, "$1 من $2 من روابط الأسانيد المخزّنة تشير إلى راوٍ غير المقصود."],
  [/^(\d+) of (\d+) links in the stored chains probably go to the wrong person\.$/, "$1 من $2 من روابط الأسانيد المخزّنة تشير على الأرجح إلى راوٍ غير المقصود."],
  [/^In ([\d,]+) of the ([\d,]+) hadiths linked to this row, at least one link to it is probably not meant for this person\.$/, "في $1 من $2 من الأحاديث المربوطة بهذه الترجمة، رابط واحد على الأقل إليها لا يُقصد به على الأرجح صاحب الترجمة."],
  [/^In ([\d,]+) of them this is only probable\.$/, "وهو في $1 منها على الأرجح فقط."],
  [/^In ([\d,]+) of the ([\d,]+) hadiths linked to this row, at least one link to it is not meant for this person\.$/, "في $1 من $2 من الأحاديث المربوطة بهذه الترجمة، رابط واحد على الأقل إليها لا يُقصد به صاحب الترجمة."],
  [/^Chain score: (.+)$/, "درجة السند: $1"],
  [/^\(higher than ([\d.]+)% of this book\)$/, "(أعلى من $1٪ من هذا الكتاب)"],
  [/^(\d+) chain\(s\) found, (\d+) used in the fusion\.?$/, "وُجد $1 طريق، واستُعمل $2 في الدمج."],
  [/^(\d+) of (\d+) stored chains stop before the isnad in the text does\.$/, "$1 من $2 من الأسانيد المخزّنة تقف قبل نهاية الإسناد في النص."],
  [/^(\d+) of (\d+) stored chains do not follow the text at the start or inside\.$/, "$1 من $2 من الأسانيد المخزّنة لا توافق النص في أولها أو في وسطها."],
  [/^Chain (\d+).*first name the engine read.*last name the engine read.*$/, "الطريق $1 (من أول اسم قرأه المحرّك إلى آخر اسم قرأه)"],
  [/^Chain (\d+).*first name the engine read.*$/, "الطريق $1 (من أول اسم قرأه المحرّك إلى الصحابي)"],
  [/^Chain (\d+).*last name the engine read.*$/, "الطريق $1 (من شيخ المصنِّف إلى آخر اسم قرأه المحرّك)"],
  [/^Chain (\d+).*$/, "الطريق $1 (من شيخ المصنِّف إلى الصحابي)"], [/^Route (\d+)$/, "الطريق $1"],
  [/^Teachers \((\d+)\)$/, "الشيوخ ($1)"], [/^Students \((\d+)\)$/, "التلاميذ ($1)"],
  [/^d\. ([\d.]+) AH$/, "ت $1 هـ"],
  [/^Links: (\d+) hop\(s\), all with a graph edge$/, "الروابط: $1 حلقة، كلها لها رابطة في الشبكة"], [/^Links: (\d+) hop\(s\),?$/, "الروابط: $1 حلقة،"],
  [/^(\d+) without a graph edge$/, "$1 بلا رابطة في الشبكة"],
  [/^Printed no\. (\S+) · position (\d+) of (\d+)$/, "الرقم المطبوع $1 · الموضع $2 من $3"],
  [/^(.+) · printed no\. (\S+) · position (\d+) of (\d+)$/, "$1 · الرقم المطبوع $2 · الموضع $3 من $4"],
  [/^Canonical chain \(v61\) · (.+)$/, "السند المعتمد (v61) · $1"], [/^Candidate chain \(proposal\) · (.+)$/, "السند المقترح · $1"],
  [/^Corroboration: the same report in (\d+) book\(s\)$/, "متابعات وشواهد: الخبر نفسه في $1 كتاب"],
  [/^The same report in (\d+) book\(s\), (\d+) units$/, "الخبر نفسه في $1 كتاب، $2 وحدة"],
  [/^Cluster score$/, "درجة المجموعة"], [/^vs best single book$/, "مقابل أفضل كتاب منفرد"],
  [/^Hadiths whose chains include this narrator \(([\d,]+)\)$/, "أحاديث في أسانيدها هذا الراوي ($1)"],
  [/^([\d,]+) \/ ([\d,]+) scored$/, "$1 / $2 لها درجة"],
  [/^No Monte-Carlo interval.*$/, "لم يُحسب نطاق مونت كارلو لهذه الوحدة بعد (البند G يغطي عيّنة طبقية)."],
  [/^Tahdhib-core score \([^)]*\): ([\d.]+%)(.*)$/, "درجة تهذيب الكمال (الرواة الموثَّقة أدلتهم فقط): $1"],
  [/^(?:—|,)? ?the narrator whose reliability most limits this chain\.$/, "، وهو الراوي الذي تحدّ موثوقيته هذا السند أكثر من غيره."],
  [/^\(matn cluster (\d+), (\d+) units\)$/, "(مجموعة المتن $1، $2 وحدة)"],
  [/^: independent routes lift it by ([\d.]+) points$/, ": الطرق المستقلة ترفعها بمقدار $1 نقطة"],
  [/^\(this unit\) · (.+)$/, "(هذه الوحدة) · $1"], [/^Per book: (.+)$/, "لكل كتاب: $1"],
  [/^The text names (\d+) narrator\(s\) that the canonical chain does not carry \(missing, or bound to someone else\):$/, "في النص $1 راوٍ لا يحمله السند المعتمد (ناقص، أو مربوط بغيره):"],
  [/^90% interval from narrator-parameter uncertainty: (.+)$/, "نطاق 90٪ من عدم اليقين في معاملات الرواة: $1"],
  [/^median (.+) · p10 (.+) · p90 (.+)$/, "الوسيط $1 · p10 $2 · p90 $3"],
];
let UI_LANG = "en";
try { UI_LANG = localStorage.getItem("he-lang") === "ar" ? "ar" : "en"; } catch (e) { /* storage blocked: stay in English */ }
function trText(s) {
  const t = s.replace(/\s+/g, " ").trim();
  if (!t) return null;
  if (Object.prototype.hasOwnProperty.call(AR_UI, t)) return s.replace(s.trim(), AR_UI[t]);
  const keep = (out) => s.replace(s.trim(), out);          // keep the node's own leading/trailing spaces
  for (const [rx, rep] of AR_RX) if (rx.test(t)) return keep(bookNamesAr(t.replace(rx, rep)));
  const m = t.match(/^([A-Z][A-Za-z' ]+?) (\S+)$/);          // «Bukhari ٥٢٨» in the corroboration card
  if (m && BOOK_SHORT.includes(m[1]) && !/[A-Za-z]/.test(m[2])) return keep(AR_UI[m[1]] + " " + m[2]);
  return null;
}
const BOOK_SHORT = ["Bukhari", "Muslim", "Abu Dawud", "Tirmidhi", "Nasa'i", "Ibn Majah", "Ahmad", "Muwatta", "Darimi", "Ibn Khuzayma", "Ibn Hibban"];
const BOOK_FULL = ["Sahih al-Bukhari", "Sahih Muslim", "Sunan Abi Dawud", "Jami' al-Tirmidhi", "Sunan al-Nasa'i", "Sunan Ibn Majah", "Musnad Ahmad", "Muwatta Malik", "Sunan al-Darimi", "Sahih Ibn Khuzayma", "Sahih Ibn Hibban"];
function bookNamesAr(x) {   // full names first (A19), or «Sahih al-Bukhari» would become «Sahih al-البخاري»
  const full = BOOK_FULL.reduce((a, b) => a.split(b).join(AR_UI[b]), x);
  return BOOK_SHORT.reduce((a, b) => a.split(b + " ").join(AR_UI[b] + " "), full);
}
// A17: on the Arabic page a number with a sign, "%", "±", "×", a range or a fraction must still read from left to right.
// Each one is wrapped in a left-to-right isolate (U+2066 … U+2069). Text that is still English is left alone. Same code in both builds.
const NUM_RX = /(?:p\d\d )?(?:(?<![\w.,])[-−+±×])?\d+(?:[.,]\d+)*[%٪]?(?:\s*[-−–→…/±×]\s*[-−+±]?\d+(?:[.,]\d+)*[%٪]?)*/g;
function ltrNumbers(s) {
  if (s.includes("\u2066") || (/[A-Za-z]/.test(s) && !/[\u0621-\u064a]/.test(s))) return s;
  return s.replace(NUM_RX, (m) => (/^[\d.,]+$/.test(m) ? m : "\u2066" + m + "\u2069"));
}
// end A17
// A18: a label inside a paragraph whose own sentence has no translation stays English, so that the paragraph is
// in one language and runs one way. Same code in both builds.
function inEnglishParagraph(pe) {
  const block = pe.closest("p, li");
  if (!block || block === pe) return false;
  return [...block.childNodes].some((n) => n.nodeType === 3 && /[A-Za-z]{2,}(?:[ ,]+[A-Za-z]{2,}){2}/.test(n.nodeValue) && !/[\u0621-\u064a]/.test(n.nodeValue) && trText(n.nodeValue) == null);
}
// end A18
// A19: tooltips, placeholders and the labels of the network graph use the same tables. A tooltip such as
// «name · Companion · memory 0.93 · list_resolved» is translated piece by piece. Same code in both builds.
function trTip(v) {
  return ltrNumbers(trText(v) ?? v.split(" · ").map((p) => trText(p) ?? p).join(" · "));
}
function translateAttrs(root) {
  const names = ["title", "placeholder", "aria-label"], sel = names.map((a) => `[${a}]`).join();
  [...(root.matches(sel) ? [root] : []), ...root.querySelectorAll(sel)].forEach((e) => names.forEach((a) => {
    const v = e.getAttribute(a), r = v && trTip(v);
    if (r && r !== v) e.setAttribute(a, r);
  }));
  root.querySelectorAll("svg title").forEach((e) => { e.textContent = trTip(e.textContent); });
}
// end A19
function translateDom(root) {
  if (UI_LANG !== "ar" || !root) return;
  const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
    acceptNode: (n) => {
      const pe = n.parentElement;
      if (!pe || pe.closest("script, style, title")) return NodeFilter.FILTER_REJECT;   // <title>: see translateAttrs
      if (pe.closest(".ui")) return NodeFilter.FILTER_ACCEPT;          // our own words in an Arabic text box
      if (pe.closest(".ar, .raw")) return NodeFilter.FILTER_REJECT;
      // Arabic data cells are left alone, except the UI badges inside them
      if (pe.closest("[dir=rtl]:not(html)") && !pe.closest(".badge")) return NodeFilter.FILTER_REJECT;
      return NodeFilter.FILTER_ACCEPT;
    } });
  const todo = [];
  while (w.nextNode()) { const v = w.currentNode.nodeValue, r = ltrNumbers((inEnglishParagraph(w.currentNode.parentElement) ? null : trText(v)) ?? v); if (r !== v) todo.push([w.currentNode, r]); }
  todo.forEach(([n, r]) => { n.nodeValue = r; });
  translateAttrs(root);
  if (root.querySelectorAll) root.querySelectorAll("option").forEach((o) => { const r = trText(o.textContent); if (r != null) o.textContent = r; });
}
function initLang() {
  const btn = document.getElementById("lang");
  if (btn) {
    btn.textContent = UI_LANG === "ar" ? "English" : "العربية";
    btn.onclick = () => { try { localStorage.setItem("he-lang", UI_LANG === "ar" ? "en" : "ar"); } catch (e) { /* ignore */ } location.reload(); };
  }
  if (UI_LANG !== "ar") return;
  document.documentElement.lang = "ar"; document.documentElement.dir = "rtl";
  translateDom(document.querySelector("header")); translateDom(document.querySelector(".disclaimer"));
  const seen = new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((n) => translateDom(n.nodeType === 1 ? n : n.parentElement))));
  ["app", "foot"].map((id) => document.getElementById(id)).forEach((el) => { seen.observe(el, { childList: true, subtree: true }); translateDom(el); });
}
initLang();

boot().catch((e) => { $app.innerHTML = `<p>Could not load the data: ${esc(e.message)}</p>`; });
}
