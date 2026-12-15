'use strict';
(() => {
  const select = s => document.querySelector(s);
  const all = s => [...document.querySelectorAll(s)];
  const menu = select('.menu-toggle'), nav = select('#navigation');
  function closeMenu() { nav?.classList.remove('open'); menu?.setAttribute('aria-expanded','false'); }
  menu?.addEventListener('click', () => {
    const open = nav.classList.toggle('open');
    menu.setAttribute('aria-expanded', String(open));
  });
  all('#navigation a').forEach(a => a.addEventListener('click', closeMenu));
  document.addEventListener('keydown', e => { if (e.key === 'Escape') closeMenu(); });
  window.matchMedia('(min-width:901px)').addEventListener('change', e => { if (e.matches) closeMenu(); });
  const filters = all('.filter'), cards = all('.project-card'), count = select('#filter-count');
  filters.forEach(button => button.addEventListener('click', () => {
    filters.forEach(other => { other.classList.toggle('active', other === button); other.setAttribute('aria-pressed', String(other === button)); });
    let visible = 0;
    cards.forEach(card => {
      const show = button.dataset.filter === 'all' || card.dataset.category === button.dataset.filter;
      card.hidden = !show;
      if (show) visible++;
    });
    if (count) count.textContent = visible + (visible === 1 ? ' project' : ' projects');
  }));
  const year = select('#year');
  if (year) year.textContent = new Date().getFullYear();
})();
