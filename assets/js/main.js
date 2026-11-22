(() => {
  'use strict';

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];

  const year = $('#year');
  if (year) year.textContent = String(new Date().getFullYear());

  const header = $('#site-header');
  const updateHeader = () => header?.classList.toggle('is-scrolled', window.scrollY > 24);
  window.addEventListener('scroll', updateHeader, { passive: true });
  updateHeader();

  const menuButton = $('#menu-toggle');
  const mobileNav = $('#mobile-nav');
  const closeMenu = () => {
    if (!menuButton || !mobileNav) return;
    mobileNav.hidden = true;
    menuButton.setAttribute('aria-expanded', 'false');
    menuButton.setAttribute('aria-label', 'Open navigation menu');
  };
  const openMenu = () => {
    if (!menuButton || !mobileNav) return;
    mobileNav.hidden = false;
    menuButton.setAttribute('aria-expanded', 'true');
    menuButton.setAttribute('aria-label', 'Close navigation menu');
  };
  menuButton?.addEventListener('click', () => mobileNav?.hidden ? openMenu() : closeMenu());
  $$('a', mobileNav || document.createElement('nav')).forEach(link => link.addEventListener('click', closeMenu));
  document.addEventListener('keydown', event => { if (event.key === 'Escape') closeMenu(); });
  document.addEventListener('click', event => {
    if (mobileNav && menuButton && !mobileNav.hidden && !mobileNav.contains(event.target) && !menuButton.contains(event.target)) closeMenu();
  });
  window.addEventListener('resize', () => { if (window.innerWidth > 690) closeMenu(); }, { passive: true });

  const filterButtons = $$('.filter[data-filter]');
  const projectCards = $$('.project-card[data-category]');
  const filterCount = $('#filter-count');
  const formatCount = number => String(number).padStart(2, '0');
  filterButtons.forEach(button => button.addEventListener('click', () => {
    const category = button.dataset.filter;
    filterButtons.forEach(item => {
      const isActive = item === button;
      item.classList.toggle('active', isActive);
      item.setAttribute('aria-pressed', String(isActive));
    });
    let visible = 0;
    projectCards.forEach(card => {
      const show = category === 'all' || (card.dataset.category || '').split(' ').includes(category);
      card.hidden = !show;
      if (show) visible++;
    });
    if (filterCount) filterCount.textContent = `Showing ${formatCount(visible)} / ${formatCount(projectCards.length)}`;
  }));

  if ('IntersectionObserver' in window && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    document.documentElement.classList.add('js-enabled');
    const visibleObserver = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          visibleObserver.unobserve(entry.target);
        }
      });
    }, { rootMargin: '0px 0px -30px 0px', threshold: 0.05 });
    $$('.reveal').forEach(element => visibleObserver.observe(element));
  }

  if ('IntersectionObserver' in window) {
    const navLinks = $$('.desktop-nav a');
    const sectionObserver = new IntersectionObserver(entries => {
      const active = entries.filter(entry => entry.isIntersecting).sort((a, b) => b.intersectionRatio - a.intersectionRatio)[0];
      if (!active) return;
      navLinks.forEach(link => link.classList.toggle('is-active', link.getAttribute('href') === `#${active.target.id}`));
    }, { rootMargin: '-22% 0px -60% 0px', threshold: [0, 0.15, 0.3, 0.5] });
    ['work', 'approach', 'background', 'research'].forEach(id => {
      const section = document.getElementById(id);
      if (section) sectionObserver.observe(section);
    });
  }
})();
