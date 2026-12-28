// Status history of the committed test issues (SELECTION.md, addendum 4), Jira Cloud or Server.
// Run on any page of the site: S.pull(idsUrl, 'redhat_status.json'); progress in window.__ss
window.S = (() => {
  const st = m => { window.__ss = m; }, cloud = /atlassian\.net$/.test(location.hostname);
  async function get(u) {
    for (let a = 0; a < 6; a++) {
      try { const r = await fetch(u); if (r.ok) return r.json(); if (r.status === 400) return { bad: (await r.text()).slice(0, 200) }; if (r.status === 429) await new Promise(z => setTimeout(z, 10000)); } catch (e) { }
      await new Promise(z => setTimeout(z, 2000 * (a + 1)));
    }
    return null;
  }
  async function pull(ids, name) {
    try {
      if (typeof ids === 'string') ids = await (await fetch(ids)).json();
      const out = { origin: location.origin, pulled: new Date().toISOString(), cats: {}, now: [], log: [], errors: [], asked: ids.length };
      for (const s of (await get('/rest/api/2/status')) || []) out.cats[s.name] = s.statusCategory.key;
      const add = (is, hist) => { out.now.push([is.id, is.fields.status.name, is.fields.status.statusCategory.key]);
        for (const h of hist) for (const it of h.items) if (/^status$/i.test(it.field)) out.log.push([is.id, it.fromString || '', it.toString || '', h.created]); };
      const parts = []; for (let i = 0; i < ids.length; i += 100) parts.push(ids.slice(i, i + 100));
      let done = 0;
      const work = async () => { while (parts.length) {
        const p = parts.shift(), q = encodeURIComponent('id in (' + p.join(',') + ')');
        const r = await get(cloud ? '/rest/api/3/search/jql?jql=' + q + '&maxResults=100&fields=status&expand=changelog' : '/rest/api/2/search?jql=' + q + '&maxResults=100&fields=status&expand=changelog&validateQuery=false');
        if (!r || r.bad) { out.errors.push([p[0], r ? r.bad : 'none']); continue; }
        for (const is of r.issues) { const c = is.changelog || { histories: [] }; let hist = c.histories;
          if (cloud && c.total > c.maxResults) { hist = []; let s0 = 0;
            while (true) { const z = await get(`/rest/api/3/issue/${is.id}/changelog?startAt=${s0}&maxResults=100`); if (!z || !z.values) { out.errors.push([is.id, 'log']); break; } hist = hist.concat(z.values); s0 += z.values.length; if (z.isLast || !z.values.length) break; } }
          add(is, hist); }
        done += p.length; st(done + '/' + ids.length + ' events ' + out.log.length + ' errors ' + out.errors.length); } };
      await Promise.all([work(), work(), work()]);
      const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify(out)])); a.download = name; document.body.appendChild(a); a.click();
      window.__S = out; st('DONE issues ' + out.now.length + ' of ' + ids.length + ' events ' + out.log.length + ' errors ' + out.errors.length + ' ' + JSON.stringify(out.errors.slice(0, 2)));
    } catch (e) { st('ERR ' + e); }
  }
  return { pull };
})(); 'S ready'
