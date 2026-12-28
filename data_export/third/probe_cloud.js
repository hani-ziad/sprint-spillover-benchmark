// Which projects of a public Jira Cloud site have at least 300 issues ever in a sprint (counts only; no sprint, log or label is read).
window.__pb = 'run'; (async () => { try {
  const c = async q => { const r = await fetch('/rest/api/3/search/approximate-count', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Atlassian-Token': 'no-check' }, body: JSON.stringify({ jql: q }) }); return r.ok ? (await r.json()).count : -r.status; };
  const all = await c('sprint is not EMPTY'); let ps = [], s = 0, l = false;
  while (!l) { const r = await fetch('/rest/api/3/project/search?maxResults=100&startAt=' + s); if (!r.ok) break; const j = await r.json(); ps = ps.concat(j.values.map(p => p.key)); l = j.isLast; s += j.values.length; if (!j.values.length) break; }
  const out = []; if (all > 0) for (const k of ps) { const a = await c('project="' + k + '" AND sprint is not EMPTY'); if (a >= 300) out.push(k + ':' + a); }
  window.__pb = location.host.split('.')[0] + ' all ' + all + ' projects ' + ps.length + ' | ' + out.join(' ');
} catch (e) { window.__pb = 'ERR ' + e; } })();
