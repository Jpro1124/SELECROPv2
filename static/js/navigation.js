(() => {
  const toggle = document.getElementById('menu-toggle');
  const collapse = document.getElementById('sidebar-toggle');
  const sidebar = document.getElementById('sidebar');
  const backdrop = document.getElementById('menu-backdrop');
  const shell = document.querySelector('.app-shell');
  const brand = document.querySelector('.mobile-brand');
  const mapNavigation = document.body.dataset.page === 'assess';
  const media = window.matchMedia('(max-width: 650px)');
  let collapsed = false;
  try { collapsed = localStorage.getItem('selecrop.sidebar.collapsed') === 'true'; } catch (_) {}
  function setCollapsed(value) {
    collapsed = value;
    document.body.classList.toggle('sidebar-collapsed', collapsed && !mapNavigation && !media.matches);
    collapse.setAttribute('aria-expanded', String(!collapsed));
    collapse.setAttribute('aria-label', collapsed ? 'Expand sidebar' : 'Collapse sidebar');
    collapse.title = collapsed ? 'Expand sidebar' : 'Collapse sidebar';
    try { localStorage.setItem('selecrop.sidebar.collapsed', String(collapsed)); } catch (_) {}
    window.dispatchEvent(new Event('selecrop:layout'));
  }
  function setOpen(open, restoreFocus = false) {
    sidebar.classList.toggle('open', open);
    sidebar.inert = (mapNavigation || media.matches) && !open;
    shell.inert = open;
    if (brand) brand.inert = open;
    toggle.setAttribute('aria-expanded', String(open));
    toggle.setAttribute('aria-label', open ? 'Menu, close navigation' : 'Menu, open navigation');
    document.getElementById('menu-icon').textContent = open ? '×' : '☰';
    backdrop.hidden = !open;
    if (open) sidebar.querySelector('a').focus();
    else if (restoreFocus) toggle.focus();
  }
  collapse.addEventListener('click', () => setCollapsed(!collapsed));
  toggle.addEventListener('click', () => setOpen(!sidebar.classList.contains('open'), true));
  backdrop.addEventListener('click', () => setOpen(false, true));
  document.addEventListener('keydown', event => {
    if (!sidebar.classList.contains('open')) return;
    if (event.key === 'Escape') {
      event.preventDefault();
      setOpen(false, true);
    }
    if (event.key === 'Tab') {
      const links = [toggle, ...[...sidebar.querySelectorAll('a, button:not([disabled])')].filter(node => node.getClientRects().length)];
      if (event.shiftKey && document.activeElement === links[0]) { event.preventDefault(); links.at(-1).focus(); }
      else if (!event.shiftKey && document.activeElement === links.at(-1)) { event.preventDefault(); links[0].focus(); }
    }
  });
  media.addEventListener('change', () => {
    if (!mapNavigation) setOpen(false);
    setCollapsed(collapsed);
  });
  setOpen(false); setCollapsed(collapsed);
})();
