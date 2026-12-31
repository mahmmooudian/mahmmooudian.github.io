'use strict';
(() => {
  const one = s => document.querySelector(s);
  const all = s => [...document.querySelectorAll(s)];
  const menu = one('.menu-toggle'), sidebar = one('.sidebar'), nav = one('#navigation');
  const mq = window.matchMedia('(max-width:900px)');
  const links = all('#navigation a');
  function closeMenu(restore = false) {
    sidebar?.classList.remove('drawer-open');
    menu?.setAttribute('aria-expanded','false');
    if (restore) menu?.focus();
  }
  function syncMenu() {
    closeMenu();
    if (sidebar) sidebar.inert = mq.matches;
  }
  syncMenu();
  mq.addEventListener('change', syncMenu);
  menu?.addEventListener('click', () => {
    const open = !sidebar.classList.contains('drawer-open');
    sidebar.classList.toggle('drawer-open', open);
    sidebar.inert = !open && mq.matches;
    menu.setAttribute('aria-expanded', String(open));
    if (open) links[0]?.focus();
  });
  links.forEach(a => a.addEventListener('click', () => {
    closeMenu();
    if (mq.matches) sidebar.inert = true;
  }));
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && sidebar?.classList.contains('drawer-open')) {
      closeMenu(true); sidebar.inert = mq.matches;
    }
    if (e.key === '/' && !e.ctrlKey && !e.metaKey && !/^(INPUT|TEXTAREA)$/.test(document.activeElement?.tagName)) {
      const search = one('#project-search');
      if (search) { e.preventDefault(); search.focus(); }
    }
  });
  if (one('#overview') && 'IntersectionObserver' in window) {
    const sections = links.map(a => document.getElementById(a.dataset.section)).filter(Boolean);
    const setActive = () => {
      const threshold = window.innerWidth <= 900 ? 125 : 95;
      let active = sections[0]?.id;
      for (const section of sections) if (section.getBoundingClientRect().top < threshold) active = section.id;
      for (const link of links) {
        const current = link.dataset.section === active;
        link.classList.toggle('nav-active', current);
        if (current) link.setAttribute('aria-current','location'); else link.removeAttribute('aria-current');
      }
    };
    let raf = 0;
    window.addEventListener('scroll',()=>{ if(!raf) raf=requestAnimationFrame(()=>{raf=0;setActive()}) },{passive:true});
    setActive();
  }
  const filters = all('.filter'), cards=all('.project-card'), count=one('#filter-count'), search=one('#project-search'), empty=one('#empty-state');
  let category = 'all';
  function apply() {
    const terms = (search?.value || '').toLowerCase().trim().split(/\s+/).filter(Boolean);
    let visible=0;
    cards.forEach(card=>{
      const show=(category==='all'||card.dataset.category===category)&&terms.every(t=>card.dataset.search.toLowerCase().includes(t));
      card.hidden=!show; if(show) visible++;
    });
    if(count) count.textContent=visible+(visible===1?' project':' projects');
    if(empty) empty.hidden=visible!==0;
  }
  function selectCategory(button){
    category=button.dataset.filter;
    filters.forEach(b=>{b.classList.toggle('active',b===button);b.setAttribute('aria-pressed',String(b===button))});
    apply();
  }
  filters.forEach(b=>b.addEventListener('click',()=>selectCategory(b)));
  search?.addEventListener('input',apply);
  one('#reset-filters')?.addEventListener('click',()=>{if(search) search.value='';selectCategory(filters[0]);search?.focus()});
  const year=one('#year');if(year)year.textContent=new Date().getFullYear();
})();
