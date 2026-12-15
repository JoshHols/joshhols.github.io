(function () {
  'use strict';

  /* ------------------------------------------------------------------------
     1. Accessible Copy Button (Invoker Commands + progressive fallback)
     ------------------------------------------------------------------------ */
  const timers = new WeakMap();
  let lastMessage = '';

  function legacyCopy(text) {
    const previousFocus = document.activeElement;
    const field = Object.assign(document.createElement('textarea'), { value: text });
    field.setAttribute('readonly', '');
    field.style.cssText = 'position:fixed;inset-block-start:0;opacity:0';
    document.body.append(field);
    field.select();
    try {
      return document.execCommand('copy');
    } finally {
      field.remove();
      previousFocus?.focus({ preventScroll: true });
    }
  }

  function report(button, ok) {
    const tip = button.nextElementSibling;
    if (!tip) return;

    clearTimeout(timers.get(button));
    button.removeAttribute('data-copied');
    button.removeAttribute('data-failed');

    let message = ok ? 'Copied' : 'Copy failed';
    if (message === lastMessage) message += '\u00A0';
    lastMessage = message;

    tip.textContent = '';
    void button.offsetWidth;
    button.setAttribute(ok ? 'data-copied' : 'data-failed', '');
    requestAnimationFrame(() => {
      tip.textContent = message;
    });

    timers.set(
      button,
      setTimeout(() => {
        button.removeAttribute('data-copied');
        button.removeAttribute('data-failed');
        tip.textContent = '';
      }, 2000)
    );
  }

  async function copy(button, target) {
    if (!target) return;
    const text = target.matches('input, textarea')
      ? target.value
      : target.textContent.trim();
    if (!text) return;

    try {
      if (!navigator.clipboard?.writeText) {
        throw new Error('Clipboard API unavailable');
      }
      await navigator.clipboard.writeText(text);
      report(button, true);
    } catch {
      if (legacyCopy(text)) {
        report(button, true);
      } else {
        report(button, false);
      }
    }
  }

  if ('CommandEvent' in window) {
    document.addEventListener(
      'command',
      (event) => {
        if (event.command && event.command.startsWith('--copy')) {
          copy(event.source, event.target);
        }
      },
      true
    );
  } else {
    document.addEventListener('click', (event) => {
      if (event.defaultPrevented) return;
      const button = event.target.closest('button[command^="--copy"]');
      if (!button) return;
      const target = document.getElementById(button.getAttribute('commandfor'));
      if (target) copy(button, target);
    });
  }

  /* ------------------------------------------------------------------------
     2. Publications Category Filter & Live Search
     ------------------------------------------------------------------------ */
  const toolbar = document.querySelector('[data-pub-filter]');
  if (!toolbar) return;

  const filterButtons = Array.from(toolbar.querySelectorAll('[data-category]'));
  const searchInput = toolbar.querySelector('[data-pub-search]');
  const statusEl = toolbar.querySelector('[data-pub-status]');
  const yearGroups = Array.from(document.querySelectorAll('.pub-year-group'));
  const items = Array.from(document.querySelectorAll('.pub-item'));
  const emptyEl = document.querySelector('[data-pub-empty]');
  const resetBtn = document.querySelector('[data-pub-reset]');

  let activeCategory = 'all';
  let searchQuery = '';

  function applyFilters() {
    const q = searchQuery.trim().toLowerCase();
    let visibleCount = 0;

    for (const item of items) {
      const cat = item.dataset.category || '';
      const haystack = (item.dataset.search || '').toLowerCase();
      const matchesCategory = activeCategory === 'all' || cat === activeCategory;
      const matchesSearch = !q || haystack.includes(q);
      const visible = matchesCategory && matchesSearch;

      item.hidden = !visible;
      if (visible) visibleCount += 1;
    }

    for (const group of yearGroups) {
      const hasVisible = group.querySelector('.pub-item:not([hidden])') !== null;
      group.hidden = !hasVisible;
    }

    if (statusEl) {
      statusEl.textContent = `Showing ${visibleCount} of ${items.length}`;
    }

    if (emptyEl) {
      emptyEl.hidden = visibleCount > 0;
    }
  }

  for (const btn of filterButtons) {
    btn.addEventListener('click', () => {
      activeCategory = btn.dataset.category || 'all';
      for (const other of filterButtons) {
        other.setAttribute('aria-pressed', String(other === btn));
      }
      applyFilters();
    });
  }

  if (searchInput) {
    searchInput.addEventListener('input', () => {
      searchQuery = searchInput.value;
      applyFilters();
    });
  }

  if (resetBtn) {
    resetBtn.addEventListener('click', () => {
      activeCategory = 'all';
      searchQuery = '';
      if (searchInput) searchInput.value = '';
      for (const btn of filterButtons) {
        btn.setAttribute('aria-pressed', String(btn.dataset.category === 'all'));
      }
      applyFilters();
    });
  }
})();
