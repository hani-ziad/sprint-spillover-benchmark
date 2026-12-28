// Resolution history of public Jira Server projects (28 Dec 2026), same scan as pull_jira_browser.js.
// Run on a page of the site: R.pull(['COMPASS', ...], 'mongodb_res.json'); progress in window.__rs
window.R = (() => {
  const st = m => { window.__rs = m; };
  async function pull(keys, name) {
    try {
      const out = { origin: location.origin, pulled: new Date().toISOString(), log: [], issues: 0, truncated: [], errors: [] };
      for (const k of keys) {
        let s = 0, total = 1;
        while (s < total) {
          let r = null;
          for (let a = 0; a < 6 && !r; a++) {
            try { const q = await fetch('/rest/api/2/search?jql=' + encodeURIComponent('project=' + k + ' ORDER BY key ASC') + '&maxResults=200&startAt=' + s + '&expand=changelog&fields=resolutiondate');
              if (q.ok) r = await q.json(); else await new Promise(z => setTimeout(z, 4000 * (a + 1))); } catch (e) { await new Promise(z => setTimeout(z, 4000 * (a + 1))); }
          }
          if (!r) { out.errors.push(k + s); break; }
          total = r.total;
          for (const is of r.issues) { out.issues++; const c = is.changelog || { histories: [] };
            if (c.total > c.maxResults) out.truncated.push(is.key);
            for (const h of c.histories) for (const it of h.items) if (/^resolution$/i.test(it.field)) out.log.push([is.id, it.fromString || '', it.toString || '', h.created]); }
          s += r.issues.length; st(k + ' ' + s + '/' + total + ' events ' + out.log.length); if (!r.issues.length) break;
        }
      }
      const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify(out)])); a.download = name; document.body.appendChild(a); a.click();
      window.__R = out; st('DONE ' + out.issues + ' events ' + out.log.length + ' truncated ' + out.truncated.length + ' errors ' + out.errors.length);
    } catch (e) { st('ERR ' + e); }
  }
  return { pull };
})(); 'R ready'
