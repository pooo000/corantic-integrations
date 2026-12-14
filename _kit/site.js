// corantic docs kit: theme, navigation drawer, copy buttons, tabs, table of contents, search, filters.
(() => {
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const root = document.documentElement;
  const store = {
    get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* private mode */ } },
  };

  // theme
  const themeBtn = $('.theme-btn');
  const label = () => themeBtn && themeBtn.setAttribute('aria-label', root.dataset.theme === 'dark' ? 'Switch to light theme' : 'Switch to dark theme');
  label();
  themeBtn && themeBtn.addEventListener('click', () => {
    root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
    store.set('corantic-docs-theme', root.dataset.theme);
    label();
  });

  // navigation drawer on small screens
  const menu = $('.menu-btn'), scrim = $('.scrim');
  const setNav = (open) => {
    document.body.classList.toggle('nav-open', open);
    menu && menu.setAttribute('aria-expanded', String(open));
    menu && menu.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
    if (scrim) scrim.hidden = !open;
  };
  menu && menu.addEventListener('click', () => setNav(!document.body.classList.contains('nav-open')));
  scrim && scrim.addEventListener('click', () => setNav(false));
  const current = $('.sidebar a[aria-current="page"]');
  current && current.scrollIntoView({ block: 'nearest' });

  // copying
  const flash = (btn, text) => {
    const span = btn.querySelector('span') || btn;
    const was = span.textContent;
    span.textContent = text;
    setTimeout(() => { span.textContent = was; }, 1400);
  };
  const copy = async (text, btn) => {
    try { await navigator.clipboard.writeText(text); flash(btn, 'Copied'); }
    catch (e) { flash(btn, 'Press ⌘C'); }
  };
  $$('.code .copy').forEach((btn) => btn.addEventListener('click', () => {
    const box = btn.closest('.code');
    const panel = box.classList.contains('tabs') ? box.querySelector('[role="tabpanel"]:not([hidden])') : box;
    copy(panel.querySelector('pre').innerText.replace(/\n$/, ''), btn);
  }));
  $$('.copy-page').forEach((btn) => btn.addEventListener('click', async () => {
    try { const r = await fetch(btn.dataset.md); copy(await r.text(), btn); }
    catch (e) { flash(btn, 'Try again'); }
  }));

  // tabs: picking one picks the same label everywhere on the page
  const pick = (name) => $$('.tabs').forEach((box) => {
    const tabs = $$('[role="tab"]', box);
    if (!tabs.some((t) => t.dataset.tab === name)) return;
    tabs.forEach((t) => t.setAttribute('aria-selected', String(t.dataset.tab === name)));
    $$('[role="tabpanel"]', box).forEach((p) => { p.hidden = p.dataset.tab !== name; });
  });
  $$('.tabs [role="tab"]').forEach((t) => t.addEventListener('click', () => { pick(t.dataset.tab); store.set('corantic-docs-tab', t.dataset.tab); }));
  const savedTab = store.get('corantic-docs-tab');
  savedTab && pick(savedTab);

  // table of contents follows the reader
  const tocLinks = $$('.toc a');
  if (tocLinks.length && 'IntersectionObserver' in window) {
    const targets = tocLinks.map((a) => document.getElementById(decodeURIComponent(a.hash.slice(1)))).filter(Boolean);
    const seen = new Set();
    const mark = () => {
      const first = targets.find((t) => seen.has(t)) || null;
      if (!first) return;
      tocLinks.forEach((a) => a.classList.toggle('active', a.hash.slice(1) === first.id));
    };
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => (e.isIntersecting ? seen.add(e.target) : seen.delete(e.target)));
      mark();
    }, { rootMargin: '-70px 0px -55% 0px' });
    targets.forEach((t) => io.observe(t));
  }

  // directory filters
  $$('[data-filters]').forEach((bar) => {
    const chips = $$('.chip', bar);
    const cards = $$('[data-cat]', bar.parentElement);
    chips.forEach((chip) => chip.addEventListener('click', () => {
      chips.forEach((c) => c.setAttribute('aria-pressed', String(c === chip)));
      const f = chip.dataset.filter;
      cards.forEach((card) => { card.hidden = f !== 'all' && !card.dataset.cat.split(' ').includes(f); });
    }));
  });

  // search
  const dlg = $('.search');
  if (!dlg) return;
  const input = $('input', dlg), list = $('.search-results', dlg), empty = $('.search-empty', dlg);
  let data = null, items = [], sel = 0, lastFocus = null;
  const load = async () => {
    if (data) return data;
    try { data = await (await fetch('/search.json')).json(); } catch (e) { data = []; }
    return data;
  };
  const escHtml = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const hi = (s, words) => {
    let out = escHtml(s);
    words.forEach((w) => { if (w.length > 1) out = out.replace(new RegExp('(' + w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'ig'), '<mark>$1</mark>'); });
    return out;
  };
  const snippet = (text, words) => {
    const low = text.toLowerCase();
    const at = Math.max(0, ...words.map((w) => low.indexOf(w)).filter((i) => i >= 0).slice(0, 1), 0);
    const start = Math.max(0, at - 40);
    return (start ? '…' : '') + text.slice(start, start + 170);
  };
  const run = async () => {
    const q = input.value.trim().toLowerCase();
    const rows = await load();
    if (!q) { list.innerHTML = ''; empty.hidden = true; items = []; return; }
    const words = q.split(/\s+/).filter(Boolean);
    const scored = [];
    for (const r of rows) {
      const title = r.p.toLowerCase(), sec = (r.s || '').toLowerCase(), text = (r.x || '').toLowerCase();
      let score = 0, all = true;
      for (const w of words) {
        let s = 0;
        if (title.includes(w)) s += title.startsWith(w) ? 12 : 8;
        if (sec.includes(w)) s += sec.startsWith(w) ? 9 : 6;
        if (text.includes(w)) s += 2;
        if (!s) { all = false; break; }
        score += s;
      }
      if (all) scored.push([score + (r.s ? 0 : 1), r]);
    }
    scored.sort((a, b) => b[0] - a[0]);
    const top = scored.slice(0, 12).map((x) => x[1]);
    sel = 0;
    list.innerHTML = top.map((r, i) => `<li role="option" id="sr-${i}" aria-selected="${i === 0}"><a href="${r.u}">` +
      `<span class="r-path">${escHtml(r.g ? r.g + ' / ' + r.p : r.p)}</span>` +
      `<span class="r-title">${hi(r.s || r.p, words)}</span>` +
      (r.x ? `<span class="r-text">${hi(snippet(r.x, words), words)}</span>` : '') + '</a></li>').join('');
    items = $$('li', list);
    empty.hidden = top.length > 0;
    input.setAttribute('aria-activedescendant', items.length ? 'sr-0' : '');
  };
  const move = (d) => {
    if (!items.length) return;
    items[sel].setAttribute('aria-selected', 'false');
    sel = (sel + d + items.length) % items.length;
    items[sel].setAttribute('aria-selected', 'true');
    items[sel].scrollIntoView({ block: 'nearest' });
    input.setAttribute('aria-activedescendant', items[sel].id);
  };
  const open = () => {
    lastFocus = document.activeElement;
    dlg.hidden = false;
    document.body.style.overflow = 'hidden';
    input.focus();
    input.select();
    load();
  };
  const close = () => {
    dlg.hidden = true;
    document.body.style.overflow = '';
    lastFocus && lastFocus.focus && lastFocus.focus();
  };
  $$('[data-open-search]').forEach((b) => b.addEventListener('click', open));
  input.addEventListener('input', run);
  input.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowDown') { e.preventDefault(); move(1); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); move(-1); }
    else if (e.key === 'Enter' && items[sel]) { e.preventDefault(); location.href = items[sel].querySelector('a').href; close(); }
  });
  dlg.addEventListener('click', (e) => { if (e.target === dlg) close(); });
  list.addEventListener('click', (e) => { if (e.target.closest('a')) close(); });
  document.addEventListener('keydown', (e) => {
    const typing = /^(input|textarea|select)$/i.test(e.target.tagName) || e.target.isContentEditable;
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); dlg.hidden ? open() : close(); }
    else if (e.key === '/' && !typing && dlg.hidden) { e.preventDefault(); open(); }
    else if (e.key === 'Escape') { if (!dlg.hidden) close(); else if (document.body.classList.contains('nav-open')) setNav(false); }
  });
  if (/Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent) === false) $$('.search-btn kbd').forEach((k) => { k.textContent = 'Ctrl K'; });
})();
