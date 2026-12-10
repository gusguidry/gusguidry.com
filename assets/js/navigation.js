(function () {
  var searchBtn = document.getElementById('search-toggle');
  var searchPanel = document.getElementById('search-panel');
  var themeBtn = document.getElementById('theme-toggle');

  if (!searchBtn || !searchPanel || !themeBtn) return;

  function closePanel(btn, panel) {
    panel.classList.add('collapsed');
    btn.setAttribute('aria-expanded', 'false');
    btn.textContent = btn.dataset.open;
  }

  function openPanel(btn, panel) {
    panel.classList.remove('collapsed');
    btn.setAttribute('aria-expanded', 'true');
    btn.textContent = btn.dataset.close;
  }

  function togglePanel(btn, panel) {
    if (panel.classList.contains('collapsed')) openPanel(btn, panel);
    else closePanel(btn, panel);
  }

  // Search: Hugo's built-in client, loaded on first open. Each language gets its own client and index.
  var input = document.getElementById('search-input');
  var statusEl = document.getElementById('search-status');
  var list = document.getElementById('search-results');
  var clientPromise;

  function getClient() {
    if (!clientPromise) {
      clientPromise = import(input.dataset.searchClient).then(function (m) {
        var c = m.createSearch();
        return c.init().then(function () { return c; });
      });
    }
    return clientPromise;
  }

  function render(results) {
    list.textContent = '';
    statusEl.textContent = results.length ? '' : input.dataset.noResults;
    results.forEach(function (r) {
      var li = document.createElement('li');
      var a = document.createElement('a');
      a.href = r.url;
      a.textContent = r.title;
      li.appendChild(a);
      if (r.snippet) {
        var p = document.createElement('p');
        p.textContent = r.snippet;
        li.appendChild(p);
      }
      list.appendChild(li);
    });
  }

  searchBtn.addEventListener('click', function () {
    togglePanel(searchBtn, searchPanel);
    if (input && !searchPanel.classList.contains('collapsed')) {
      getClient();
      input.focus();
    }
  });

  if (input) {
    input.addEventListener('input', function () {
      var q = input.value;
      if (!q.trim()) { list.textContent = ''; statusEl.textContent = ''; return; }
      getClient().then(function (c) { return c.search(q, { limit: 10 }); }).then(function (res) {
        if (q === input.value) render(res.results); // drop answers to stale queries
      });
    });
  }

  // Click outside to close the search panel
  document.addEventListener('click', function (e) {
    if (!searchPanel.classList.contains('collapsed') &&
        !searchPanel.contains(e.target) &&
        !searchBtn.contains(e.target)) {
      closePanel(searchBtn, searchPanel);
    }
  });

  // Escape key closes the search panel
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') {
      if (!searchPanel.classList.contains('collapsed')) closePanel(searchBtn, searchPanel);
    }
  });

  // Theme toggle
  var themes = ['auto', 'light', 'dark'];
  var currentTheme = localStorage.getItem('theme') || 'auto';

  function updateThemeBtn() {
    themeBtn.textContent = (themeBtn.dataset.label || 'Theme: ') +
      (themeBtn.dataset[currentTheme] || currentTheme.charAt(0).toUpperCase() + currentTheme.slice(1));
  }

  updateThemeBtn();

  themeBtn.addEventListener('click', function () {
    currentTheme = themes[(themes.indexOf(currentTheme) + 1) % themes.length];
    localStorage.setItem('theme', currentTheme);
    document.documentElement.setAttribute('data-theme', currentTheme);
    updateThemeBtn();
  });
})();
