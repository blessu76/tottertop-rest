(function () {
  var button = document.querySelector('.theme');
  if (!button) return;

  var root = document.documentElement;
  var system = window.matchMedia('(prefers-color-scheme: dark)');
  var key = 'site-theme';

  function isDark() {
    var theme = root.getAttribute('data-theme');
    return theme ? theme === 'dark' : system.matches;
  }

  function updateSwitch() {
    var dark = isDark();
    button.setAttribute('aria-checked', String(dark));
    button.setAttribute('aria-describedby', dark ? 'site-theme-night' : 'site-theme-day');
  }

  button.addEventListener('click', function () {
    var theme = isDark() ? 'light' : 'dark';
    root.setAttribute('data-theme', theme);
    try {
      localStorage.setItem(key, theme);
      try { sessionStorage.removeItem(key); } catch (error) {}
    } catch (error) {
      try { sessionStorage.setItem(key, theme); } catch (error) {}
    }
    updateSwitch();
  });

  if (system.addEventListener) system.addEventListener('change', updateSwitch);
  else system.addListener(updateSwitch);
  window.addEventListener('pageshow', updateSwitch);
  updateSwitch();
  button.hidden = false;
})();
