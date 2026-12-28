'use strict';

(() => {
  const root = document.documentElement;
  function theme() {
    try {
      const preference = localStorage.getItem('opentree.theme');
      if (preference === 'dark' || preference === 'light') root.dataset.theme = preference;
      else delete root.dataset.theme;
    } catch { /* The CSS system preference still works with storage disabled. */ }
  }
  theme();
  window.addEventListener('storage', theme);

  const filters = document.querySelector('.filters');
  const options = Array.from(filters.querySelectorAll('button[data-filter]'));
  const cards = Array.from(document.querySelectorAll('.work [data-area]'));
  const count = document.getElementById('count');

  function applyFilter(value) {
    const current = options.find(b => b.dataset.filter === value) || options[0];
    options.forEach(b => b.setAttribute('aria-pressed', String(b === current)));
    let visible = 0;
    for (const item of cards) {
      item.hidden = current.dataset.filter !== 'all' && current.dataset.filter !== item.dataset.area;
      if (!item.hidden) visible++;
    }
    count.textContent = visible + (visible === 1 ? ' task' : ' tasks') + ' shown for ' + current.textContent + '.';
  }

  function fromLink() {
    if (location.hash.startsWith('#tasks-')) applyFilter(location.hash.slice(7));
    else if (!location.hash || location.hash === '#tasks') applyFilter('all');
  }
  options.forEach(button => button.addEventListener('click', () => {
    const value = button.dataset.filter;
    applyFilter(value);
    const target = value === 'all' ? '#tasks' : '#tasks-' + value;
    if (location.hash !== target) {
      try { history.pushState(null, '', target); } catch { /* Filtering still works in a file preview. */ }
    }
  }));
  window.addEventListener('hashchange', fromLink);
  filters.hidden = false;
  fromLink();
  if (options.some(button => location.hash === '#tasks-' + button.dataset.filter)) {
    document.getElementById('tasks').scrollIntoView();
  }

  const copy = document.getElementById('copy');
  const prompt = document.getElementById('brief');
  const status = document.getElementById('copied');
  copy.hidden = false;
  copy.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(prompt.textContent);
      status.textContent = 'Developer prompt copied.';
    } catch {
      const range = document.createRange();
      range.selectNodeContents(prompt);
      const selection = window.getSelection();
      if (selection) {
        selection.removeAllRanges();
        selection.addRange(range);
      }
      status.textContent = 'Copy the highlighted prompt using your device’s Copy command.';
    }
  });
})();
