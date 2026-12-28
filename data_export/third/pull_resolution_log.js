// Resolution history of the third cohort (28 Dec 2026). The first pull kept only Sprint and Story Points events, so the
// replay had no resolution events for these sites. Run on any page of the site: await R.pull(['SONAR'], 'sonar_res.json')
window.R = (() => {
  const st = m => { window.__rs = m; };
  async function get(u) {
    for (let a = 0; a < 6; a++) {
      try { const r = await fetch(u); if (r.ok) return r.json(); if (r.status === 429) await new Promise(z => setTimeout(z, 10000)); } catch (e) { }
      await new Promise(z => setTimeout(z, 2000 * (a + 1)));
    }
    return null;
  }
  async function pull(keys, name) {
    try {
      const out = { origin: location.origin, pulled: new Date().toISOString(), log: [], issues: 0, errors: [] };
      const add = (id, hist) => { for (const h of hist) for (const it of h.items) if (/^resolution$/i.test(it.field)) out.log.push([id, it.fromString || '', it.toString || '', h.created]); };
      for (const k of keys) {
        let tok = null;
        do {
          const r = await get('/rest/api/3/search/jql?jql=' + encodeURIComponent(`project="${k}" AND sprint is not EMPTY ORDER BY key ASC`) +
            '&maxResults=100&fields=resolutiondate&expand=changelog' + (tok ? '&nextPageToken=' + encodeURIComponent(tok) : ''));
          if (!r) { out.errors.push('page ' + k); break; }
          for (const is of r.issues) {
            out.issues++; let hist = is.changelog ? is.changelog.histories : [];
            if (is.changelog && is.changelog.total > is.changelog.maxResults) {
              hist = []; let s0 = 0;
              while (true) { const q = await get(`/rest/api/3/issue/${is.id}/changelog?startAt=${s0}&maxResults=100`); if (!q) { out.errors.push(is.key); break; }
                hist = hist.concat(q.values); s0 += q.values.length; if (q.isLast || !q.values.length) break; }
            }
            add(is.id, hist);
          }
          tok = r.nextPageToken; st(k + ' ' + out.issues + ' events ' + out.log.length);
        } while (tok);
      }
      const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify(out)])); a.download = name; document.body.appendChild(a); a.click();
      window.__R = out; st('DONE ' + out.issues + ' events ' + out.log.length + ' errors ' + out.errors.length);
    } catch (e) { st('ERR ' + e); }
  }
  return { pull };
})(); 'R ready'
