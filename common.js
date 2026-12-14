// Shared by index.html and reveal.html. No secrets in here: the target count is never stored,
// and answers are encrypted with public_key.json, whose private half only the organiser holds.
const REPO = "RamiAlBel/Hackathon";
const TEAM_RE = /^[\p{L}\p{N}][\p{L}\p{N} ._'&+-]{1,38}[\p{L}\p{N}.!)]$/u;

function teamKey(name) { return name.trim().replace(/\s+/g, " ").toLowerCase(); }
function cleanTeam(name) { return name.trim().replace(/\s+/g, " "); }

async function loadData(file, fallback) {
  try {
    const r = await fetch(`data/${file}?t=${Date.now()}`, { cache: "no-store" });
    if (!r.ok) return fallback;
    return await r.json();
  } catch (e) { return fallback; }
}

function b64(buf) {
  let s = ""; const b = new Uint8Array(buf);
  for (let i = 0; i < b.length; i++) s += String.fromCharCode(b[i]);
  return btoa(s);
}
function unb64(s) { return Uint8Array.from(atob(s), c => c.charCodeAt(0)); }

// Hybrid encryption: a fresh AES-GCM key encrypts the answer, RSA-OAEP wraps that key.
async function encryptAnswer(obj) {
  const jwk = await (await fetch(`public_key.json?t=${Date.now()}`, { cache: "no-store" })).json();
  const rsa = await crypto.subtle.importKey("jwk", jwk, { name: "RSA-OAEP", hash: "SHA-256" }, false, ["encrypt"]);
  const aes = await crypto.subtle.generateKey({ name: "AES-GCM", length: 256 }, true, ["encrypt"]);
  const raw = await crypto.subtle.exportKey("raw", aes);
  const wrapped = await crypto.subtle.encrypt({ name: "RSA-OAEP" }, rsa, raw);
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const ct = await crypto.subtle.encrypt({ name: "AES-GCM", iv }, aes, new TextEncoder().encode(JSON.stringify(obj)));
  return ["KIWI1", b64(wrapped), b64(iv), b64(ct)].join(".");
}

async function decryptAnswer(token, rsaPrivate) {
  const [tag, w, iv, ct] = token.split(".");
  if (tag !== "KIWI1") throw new Error("unknown format");
  const raw = await crypto.subtle.decrypt({ name: "RSA-OAEP" }, rsaPrivate, unb64(w));
  const aes = await crypto.subtle.importKey("raw", raw, "AES-GCM", false, ["decrypt"]);
  const pt = await crypto.subtle.decrypt({ name: "AES-GCM", iv: unb64(iv) }, aes, unb64(ct));
  return JSON.parse(new TextDecoder().decode(pt));
}

function newIssueUrl(title, body) {
  return `https://github.com/${REPO}/issues/new?title=${encodeURIComponent(title)}&body=${encodeURIComponent(body)}`;
}

function fmtTime(iso) {
  if (!iso) return "";
  return new Date(iso).toLocaleString([], { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit", second: "2-digit" });
}

function esc(s) {
  return String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}
