(() => {
  const $ = (s, root = document) => root.querySelector(s);
  const $$ = (s, root = document) => [...root.querySelectorAll(s)];

  /* шапка */
  const header = $('[data-header]');
  const onScroll = () => header.classList.toggle('is-scrolled', window.scrollY > 12);
  addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* меню */
  const menu = $('[data-menu]');
  $('[data-menu-open]').addEventListener('click', () => menu.showModal());
  $('[data-menu-close]').addEventListener('click', () => menu.close());
  $$('a, [data-pending]', menu).forEach(el => el.addEventListener('click', () => menu.close()));

  /* текущий раздел в навигации */
  const links = $$('.nav a');
  const spy = new IntersectionObserver(entries => entries.forEach(e => {
    if (!e.isIntersecting) return;
    links.forEach(a => a.getAttribute('href') === '#' + e.target.id
      ? a.setAttribute('aria-current', 'location')
      : a.removeAttribute('aria-current'));
  }), { rootMargin: '-45% 0px -50% 0px' });
  $$('main > section[id]').forEach(s => spy.observe(s));

  /* линии рисуются один раз */
  const pen = new IntersectionObserver(entries => entries.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('is-drawn'); pen.unobserve(e.target); }
  }), { threshold: .2 });
  $$('.draw').forEach(el => pen.observe(el));

  /* схема факторов */
  const plate = $('[data-plate]');
  if (plate) {
    const eye = $('.eye', plate);
    const buttons = $$('[data-factor]', plate);
    let pinned = null;
    const show = key => {
      eye.classList.toggle('has-focus', !!key && key !== 'taste');
      $$('[data-part]', eye).forEach(g => g.classList.toggle('is-on', g.dataset.part === key));
      $$('[data-lead]', plate).forEach(p => p.classList.toggle('is-on', p.dataset.lead === key));
    };
    buttons.forEach(b => {
      b.setAttribute('aria-pressed', 'false');
      b.addEventListener('pointerenter', ev => ev.pointerType === 'mouse' && show(b.dataset.factor));
      b.addEventListener('pointerleave', ev => ev.pointerType === 'mouse' && show(pinned));
      b.addEventListener('focus', () => show(b.dataset.factor));
      b.addEventListener('blur', () => show(pinned));
      b.addEventListener('click', () => {
        pinned = pinned === b.dataset.factor ? null : b.dataset.factor;
        buttons.forEach(x => x.setAttribute('aria-pressed', String(x.dataset.factor === pinned)));
        show(pinned);
      });
    });
  }

  /* верхние / верхние и нижние */
  const accent = $('[data-accent]');
  $$('[data-mode]', accent).forEach(b => b.addEventListener('click', () => {
    accent.dataset.accent = b.dataset.mode;
    $$('[data-mode]', accent).forEach(x => x.setAttribute('aria-pressed', String(x === b)));
  }));

  /* до / после с изогнутой границей */
  $$('[data-compare]').forEach(box => {
    const before = $('.compare__before', box);
    const edge = $('.compare__edge path', box);
    const knob = $('.compare__knob', box);
    const range = $('input', box);
    const STEPS = 24;
    const set = value => {
      const v = Math.max(0, Math.min(100, value));
      const bow = 6 * Math.min(1, v / 12, (100 - v) / 12);
      const pts = Array.from({ length: STEPS + 1 }, (_, i) => {
        const y = i / STEPS;
        return [v + bow * (Math.sin(Math.PI * y) - .64), y * 100];
      });
      before.style.clipPath = `polygon(0 0, ${pts.map(([x, y]) => `${x}% ${y}%`).join(', ')}, 0 100%)`;
      edge.setAttribute('d', 'M' + pts.map(p => p.join(' ')).join('L'));
      knob.style.left = (v + bow * .36) + '%';
      range.value = v;
    };
    const fromPointer = ev => {
      const r = box.getBoundingClientRect();
      set((ev.clientX - r.left) / r.width * 100);
    };
    box.addEventListener('pointerdown', ev => { box.setPointerCapture(ev.pointerId); fromPointer(ev); });
    box.addEventListener('pointermove', ev => box.hasPointerCapture(ev.pointerId) && fromPointer(ev));
    range.addEventListener('input', () => set(+range.value));
    set(50);
  });

  /* просмотр работы крупнее */
  const viewer = $('[data-viewer]');
  $$('[data-zoom]').forEach(b => b.addEventListener('click', () => {
    const source = $('img', b);
    const big = new Image();
    big.src = source.src;
    big.alt = source.alt;
    $('[data-viewer-body]', viewer).replaceChildren(big);
    viewer.showModal();
  }));
  $('[data-viewer-close]').addEventListener('click', () => viewer.close());
  viewer.addEventListener('click', e => e.target === viewer && viewer.close());

  /* карта загружается только по запросу */
  const load = $('[data-map-load]');
  load.addEventListener('click', () => {
    const map = load.closest('[data-map]');
    const frame = document.createElement('iframe');
    frame.src = map.dataset.map;
    frame.title = 'Кабинет на Яндекс.Карте';
    frame.allowFullscreen = true;
    map.replaceChildren(frame);
  });

  /* черновик: неподключённые ссылки */
  const notice = $('[data-notice]');
  $$('[data-pending]').forEach(b => b.addEventListener('click', () => {
    if (!notice) return;
    $('.notice__title', notice).textContent =
      b.dataset.pending === 'telegram' ? 'Связь в Telegram' : 'Онлайн-запись DIKIDI';
    notice.showModal();
  }));

  /* закреплённая кнопка не дублирует кнопки на экране */
  const bar = $('[data-mobile-bar]');
  if (bar) {
    const visible = new Set();
    const watch = new IntersectionObserver(entries => {
      entries.forEach(e => e.isIntersecting ? visible.add(e.target) : visible.delete(e.target));
      bar.classList.toggle('is-hidden', visible.size > 0);
    });
    $$('[data-primary-cta], .flagship .btn, .menu-card .actions, .contact__text .actions').forEach(el => watch.observe(el));
  }

  /* если браузер не умеет одно открытое details, делаем сами */
  if (!('name' in HTMLDetailsElement.prototype)) {
    const all = $$('.qa');
    all.forEach(d => d.addEventListener('toggle', () => d.open && all.forEach(o => o !== d && (o.open = false))));
  }
})();
