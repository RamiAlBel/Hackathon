// Shared helpers. The target count is never stored anywhere.

function teamKey(name) { return name.trim().replace(/\s+/g, " ").toLowerCase(); }
function cleanTeam(name) { return name.trim().replace(/\s+/g, " "); }
function esc(s) {
  return String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

// Turn a Google Forms pre-filled link into the address to post to and the field ids.
// placeholders maps a name to the dummy value typed when making the link, e.g. {team: "TEAM"}.
function parseFormLink(link, placeholders) {
  const u = new URL(link);
  const action = u.origin + u.pathname.replace(/\/viewform$/, "/formResponse");
  const fields = {};
  for (const [k, v] of u.searchParams) {
    if (!k.startsWith("entry.")) continue;
    for (const [name, dummy] of Object.entries(placeholders)) if (v === dummy) fields[name] = k;
  }
  for (const name of Object.keys(placeholders)) if (!fields[name]) throw new Error(`no field for ${name} in the link`);
  return { action, fields };
}

// Google Forms does not allow reading its reply from another site, so the post is fire-and-forget.
async function postForm(action, data) {
  const body = new URLSearchParams(data);
  await fetch(action, { method: "POST", mode: "no-cors", body });
}

// Minimal RFC 4180 CSV parser (quoted fields, commas and newlines inside quotes).
function parseCsv(text) {
  const rows = []; let row = [], field = "", q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) {
      if (c === '"' && text[i + 1] === '"') { field += '"'; i++; }
      else if (c === '"') q = false;
      else field += c;
    } else if (c === '"') q = true;
    else if (c === ",") { row.push(field); field = ""; }
    else if (c === "\n" || c === "\r") {
      if (c === "\r" && text[i + 1] === "\n") i++;
      row.push(field); rows.push(row); row = []; field = "";
    } else field += c;
  }
  if (field !== "" || row.length) { row.push(field); rows.push(row); }
  return rows.filter(r => r.some(x => x.trim() !== ""));
}

// Column index whose header matches one of the words.
function findCol(header, words) {
  const h = header.map(x => x.toLowerCase());
  for (const w of words) { const i = h.findIndex(x => x.includes(w)); if (i >= 0) return i; }
  return -1;
}
