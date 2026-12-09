// menu
const btn = document.querySelector('.menu-btn');
const menu = document.getElementById('menu');
if (btn) btn.addEventListener('click', () => {
  const open = document.body.classList.toggle('menu-open');
  btn.setAttribute('aria-expanded', open);
});
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') document.body.classList.remove('menu-open');
});
if (menu) {
  const here = location.pathname.split('/').pop() || 'index.html';
  menu.querySelectorAll('a').forEach(a => { if (a.getAttribute('href') === here) a.classList.add('here'); });
}

// énoncés: filters + search
const entries = document.getElementById('entries');
if (entries) {
  const items = [...entries.querySelectorAll('.entry')];
  const q = document.getElementById('q');
  const buttons = [...document.querySelectorAll('.filters button')];
  let f = new URLSearchParams(location.search).get('f') || '';
  const norm = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  const text = items.map(el => norm(el.querySelector('summary').textContent));
  function apply() {
    const words = norm(q.value).split(/\s+/).filter(Boolean);
    buttons.forEach(b => b.classList.toggle('on', b.dataset.f === f));
    items.forEach((el, i) => {
      const okF = !f || el.dataset.tag === f || el.dataset.kind === f;
      const okQ = words.every(w => text[i].includes(w));
      el.hidden = !(okF && okQ);
    });
  }
  buttons.forEach(b => b.addEventListener('click', () => {
    f = b.dataset.f;
    history.replaceState(null, '', f ? '?f=' + f : location.pathname);
    apply();
  }));
  q.addEventListener('input', apply);
  apply();
}

// toc: highlight the section in view
const toc = document.querySelector('.toc');
if (toc && toc.querySelector('a')) {
  const links = new Map([...toc.querySelectorAll('a')].map(a => [a.getAttribute('href').slice(1), a]));
  const obs = new IntersectionObserver(es => {
    es.forEach(e => {
      if (e.isIntersecting) {
        links.forEach(a => a.classList.remove('on'));
        const a = links.get(e.target.id);
        if (a) a.classList.add('on');
      }
    });
  }, { rootMargin: '0px 0px -75% 0px' });
  links.forEach((_, id) => { const el = document.getElementById(id); if (el) obs.observe(el); });
}
