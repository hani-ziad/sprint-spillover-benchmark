// Pull for the second confirmation (29 Dec 2026): pull_jira_cloud_any.js, unchanged except that the resolution and status
// events are kept in the same pass (P.log, P.slog).
// Same steps as data_export/redhat/pull_jira_cloud.js; the Sprint and Story Points field ids are looked up,
// the story-point condition of the screen is dropped (see SELECTION.md), and every step runs in the background
// and writes its progress to window.__st so it can be polled. Run on any page of the site, no login:
//   J.init() -> J.screen() -> J.eraGap(keys) -> J.pull(keys) -> J.download('name.json.gz')
window.J = (() => {
  let SPRINT = null, SP = null;
  const st = m => { window.__st = m; };
  async function get(u) {
    for (let a = 0; a < 6; a++) {
      try { const r = await fetch(u); if (r.ok) return r.json(); if (r.status === 429) await new Promise(z => setTimeout(z, 10000)); }
      catch (e) { }
      await new Promise(z => setTimeout(z, 2000 * (a + 1)));
    }
    return null;
  }
  async function count(jql) {
    const r = await fetch('/rest/api/3/search/approximate-count', { method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-Atlassian-Token': 'no-check' }, body: JSON.stringify({ jql }) });
    return r.ok ? (await r.json()).count : -1;
  }
  async function* search(jql, fields, expand) {
    let tok = null;
    do {
      const r = await get('/rest/api/3/search/jql?jql=' + encodeURIComponent(jql) + '&maxResults=100&fields=' + fields +
        (expand ? '&expand=' + expand : '') + (tok ? '&nextPageToken=' + encodeURIComponent(tok) : ''));
      if (!r) return;
      for (const is of r.issues) yield is;
      tok = r.nextPageToken;
    } while (tok);
  }
  async function init() {
    const f = await get('/rest/api/3/field');
    const s = f.find(x => x.schema && x.schema.custom === 'com.pyxis.greenhopper.jira:gh-sprint');
    const p = f.find(x => /^story points$/i.test(x.name)) || f.find(x => /^story point estimate$/i.test(x.name));
    SPRINT = s && s.id; SP = p ? p.id : 'customfield_00000';
    st('init sprint ' + SPRINT + ' points ' + SP); return window.__st;
  }
  async function screen() {
    try {
      let projs = [], start = 0, last = false;
      while (!last) { const r = await get('/rest/api/3/project/search?maxResults=100&startAt=' + start); if (!r) break;
        projs = projs.concat(r.values.map(p => p.key)); last = r.isLast; start += r.values.length; if (!r.values.length) break; }
      const cand = [];
      for (const k of projs) { const a = await count(`project="${k}" AND sprint is not EMPTY`); if (a >= 300) cand.push([k, a]); }
      const S = {}; let n = 0;
      for (const [k] of cand) for await (const is of search(`project="${k}" AND sprint is not EMPTY ORDER BY key ASC`, SPRINT + ',' + SP)) {
        n++; if (n % 500 === 0) st('screen ' + k + ' ' + n);
        for (const s of (is.fields[SPRINT] || [])) {
          const x = S[s.id] || (S[s.id] = { s, proj: {}, n: 0 }); x.proj[k] = (x.proj[k] || 0) + 1; x.n++; } }
      const out = {};
      for (const x of Object.values(S)) {
        const { s } = x; if (s.state !== 'closed' || !s.startDate || !s.endDate || !s.completeDate) continue;
        if ((Date.parse(s.endDate) - Date.parse(s.startDate)) / 864e5 > 60) continue;
        const [k, m] = Object.entries(x.proj).sort((a, b) => b[1] - a[1])[0];
        const o = out[k] || (out[k] = { sprints: 0, shared: 0 }); o.sprints++; if (m / x.n < 0.8) o.shared++;
      }
      window.__screen = cand.map(([k, a]) => ({ key: k, sprintIssues: a, ...(out[k] || { sprints: 0, shared: 0 }) }));
      st('SCREEN DONE ' + window.__screen.map(r => r.key + ':' + r.sprintIssues + ':' + r.sprints + ':' + r.shared).join(' '));
    } catch (e) { st('SCREEN ERR ' + e); }
  }
  async function eraGap(keys) {
    try {
      const out = [];
      for (const k of keys) {
        const hi = await get('/rest/api/3/search/jql?jql=' + encodeURIComponent(`project="${k}" ORDER BY key DESC`) + '&maxResults=1&fields=created');
        const lo = await get('/rest/api/3/search/jql?jql=' + encodeURIComponent(`project="${k}" AND sprint is not EMPTY ORDER BY key ASC`) + '&maxResults=1&fields=created');
        const maxn = +hi.issues[0].key.split('-')[1], minn = +lo.issues[0].key.split('-')[1];
        const vis = await count(`project="${k}" AND key >= "${k}-${minn}"`);
        out.push(k + ':' + (1 - vis / (maxn - minn + 1)).toFixed(3));
      }
      window.__gap = out; st('GAP DONE ' + out.join(' '));
    } catch (e) { st('GAP ERR ' + e); }
  }
  async function pull(projects) {
    try {
      const P = { origin: location.origin, pulled: new Date().toISOString(), sprintField: SPRINT, pointsField: SP, issues: [], errors: [], scanned: {}, log: [], slog: [] };
      const keep = it => /^sprint$/i.test(it.field) || /^story points?$/i.test(it.field) || it.fieldId === SPRINT || it.fieldId === SP;
      const fields = 'issuetype,status,priority,created,resolutiondate,assignee,resolution,timeoriginalestimate,' + SPRINT + ',' + SP;
      for (const k of projects) {
        let total = 0;
        for await (const is of search(`project="${k}" AND sprint is not EMPTY ORDER BY key ASC`, fields, 'changelog')) {
          total++; if (total % 200 === 0) st('pull ' + k + ' ' + total + ' all ' + P.issues.length);
          const f = is.fields; let hist = is.changelog ? is.changelog.histories : [];
          if (is.changelog && is.changelog.total > is.changelog.maxResults) {
            hist = []; let s0 = 0;
            while (true) { const r = await get(`/rest/api/3/issue/${is.id}/changelog?startAt=${s0}&maxResults=100`); if (!r) { P.errors.push(is.key); break; }
              hist = hist.concat(r.values); s0 += r.values.length; if (r.isLast || !r.values.length) break; }
          }
          for (const h of hist) for (const it of h.items) { if (/^resolution$/i.test(it.field)) P.log.push([is.id, it.fromString || '', it.toString || '', h.created]); if (/^status$/i.test(it.field)) P.slog.push([is.id, it.fromString || '', it.toString || '', h.created]); }
          const ch = []; for (const h of hist) for (const it of h.items) if (keep(it))
            ch.push([h.id, /sprint/i.test(it.field) ? 'Sprint' : 'Story Points', it.from, it.to, it.fromString, it.toString, h.created]);
          P.issues.push({ p: k, id: is.id, k: is.key, t: f.issuetype && f.issuetype.name, s: f.status && f.status.name,
            pr: f.priority && f.priority.name, c: f.created, r: f.resolutiondate, res: f.resolution && f.resolution.name,
            a: f.assignee && f.assignee.accountId, oe: f.timeoriginalestimate, sp: f[SP],
            spr: (f[SPRINT] || []).map(s => ({ id: s.id, name: s.name, state: s.state, boardId: s.boardId,
              startDate: s.startDate, endDate: s.endDate, completeDate: s.completeDate })), ch });
        }
        P.scanned[k] = { total };
      }
      window.__P = P; st('PULL DONE ' + P.issues.length + ' errors ' + P.errors.length);
    } catch (e) { st('PULL ERR ' + e); }
  }
  async function download(name) {
    const gz = await new Response(new Blob([JSON.stringify(window.__P)]).stream().pipeThrough(new CompressionStream('gzip'))).blob();
    const a = document.createElement('a'); a.href = URL.createObjectURL(gz); a.download = name; document.body.appendChild(a); a.click();
    return gz.size;
  }
  return { init, screen, eraGap, pull, download };
})(); 'J ready'
