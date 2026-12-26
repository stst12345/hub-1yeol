/* 모두의 도구함(허브) — 언어 토글 · 테마 · 카테고리 필터 · 검색 (의존성 0) */
(function () {
  'use strict';

  var META = {
    ko: {
      title: '모두의 도구함 — 무료 도구 & 돈 되는 금융 정보 | @o_fast82',
      desc: '연말정산·청약·대출 계산기부터 커뮤니티·게임·업무 도구까지, 직접 만든 무료 웹서비스 24종과 krfinanceman 금융 정보를 한 화면에 모았어요. 가입·설치 없이 무료.',
      ogTitle: '모두의 도구함 — 무료 도구 & 돈 되는 금융 정보',
      ogDesc: '무료 계산기·커뮤니티·업무 도구 24종과 돈 되는 금융 정보를 한 곳에. @o_fast82가 직접 만든 무료 서비스 모음.',
      results: function (n) { return n + '개'; },
      unit: { money: '개', fun: '개', tools: '개', blog: '개' },
      themeDark: '다크 모드로 전환',
      themeLight: '라이트 모드로 전환'
    },
    en: {
      title: 'Tool Hub — Free Tools & Money-Smart Finance | @o_fast82',
      desc: '24 free web tools — tax, loan and housing calculators, communities, mini games and everyday utilities — plus money guides for Korea, all in one place. No sign-up needed.',
      ogTitle: 'Tool Hub — Free Tools & Money-Smart Finance',
      ogDesc: '24 free web tools and money guides for Korea in one place — calculators, communities, games and everyday utilities built by @o_fast82.',
      results: function (n) { return n + ' results'; },
      unit: { money: 'sites', fun: 'sites', tools: 'sites', blog: 'blogs' },
      themeDark: 'Switch to dark mode',
      themeLight: 'Switch to light mode'
    }
  };

  var html = document.documentElement;
  var defaultLang = html.getAttribute('data-default-lang') === 'en' ? 'en' : 'ko';
  var state = { lang: defaultLang, filter: 'all', query: '' };

  function toArray(list) { return Array.prototype.slice.call(list); }
  function byId(id) { return document.getElementById(id); }

  var cards = toArray(document.querySelectorAll('.card'));
  var groups = toArray(document.querySelectorAll('.group'));
  var tabs = toArray(document.querySelectorAll('.tab'));
  var langBtns = toArray(document.querySelectorAll('.lang-btn'));
  var searchInput = byId('searchInput');
  var searchClear = byId('searchClear');
  var resultCount = byId('resultCount');
  var emptyBox = byId('empty');
  var emptyReset = byId('emptyReset');
  var themeBtn = byId('themeToggle');

  cards.forEach(function (c) {
    c.setAttribute('data-search', (c.getAttribute('data-search') || '').toLowerCase());
  });

  function norm(s) {
    return String(s == null ? '' : s).toLowerCase().replace(/\s+/g, ' ').trim();
  }

  function setMeta(attr, key, val) {
    var el = document.querySelector('meta[' + attr + '="' + key + '"]');
    if (el) el.setAttribute('content', val);
  }

  /* ---------- 언어 ---------- */
  function initialLang() {
    var saved = null;
    try { saved = localStorage.getItem('hub_lang'); } catch (e) {}
    if (saved === 'ko' || saved === 'en') return saved;
    if (defaultLang === 'en') return 'en';
    var nav = (navigator.language || 'ko').toLowerCase();
    return nav.indexOf('ko') === 0 ? 'ko' : 'en';
  }

  function applyLang(lang) {
    state.lang = lang;
    html.setAttribute('lang', lang);
    var m = META[lang];
    document.title = m.title;
    setMeta('name', 'description', m.desc);
    setMeta('property', 'og:title', m.ogTitle);
    setMeta('property', 'og:description', m.ogDesc);

    toArray(document.querySelectorAll('[data-ko][data-en]')).forEach(function (el) {
      el.textContent = el.getAttribute('data-' + lang);
    });
    toArray(document.querySelectorAll('[data-ko-placeholder][data-en-placeholder]')).forEach(function (el) {
      el.setAttribute('placeholder', el.getAttribute('data-' + lang + '-placeholder'));
    });
    toArray(document.querySelectorAll('[data-ko-aria][data-en-aria]')).forEach(function (el) {
      el.setAttribute('aria-label', el.getAttribute('data-' + lang + '-aria'));
    });

    langBtns.forEach(function (b) {
      var on = b.getAttribute('data-lang') === lang;
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      b.classList.toggle('is-active', on);
    });

    updateThemeUi();
    render();
  }

  /* ---------- 렌더 (필터 + 검색) ---------- */
  function render() {
    var q = norm(state.query);
    if (q && state.filter !== 'all') state.filter = 'all';
    var tokens = q ? q.split(' ') : [];
    var visible = {};
    var total = 0;

    cards.forEach(function (c) {
      var cat = c.getAttribute('data-cat');
      var ok = state.filter === 'all' || state.filter === cat;
      if (ok && tokens.length) {
        var hay = c.getAttribute('data-search');
        for (var i = 0; i < tokens.length; i++) {
          if (hay.indexOf(tokens[i]) === -1) { ok = false; break; }
        }
      }
      c.hidden = !ok;
      if (ok) {
        visible[cat] = (visible[cat] || 0) + 1;
        total++;
      }
    });

    var m = META[state.lang];
    groups.forEach(function (g) {
      var cat = g.getAttribute('data-cat');
      var n = visible[cat] || 0;
      g.hidden = n === 0;
      var countEl = g.querySelector('.group-count');
      if (countEl) countEl.textContent = state.lang === 'ko' ? n + '개' : n + ' ' + (m.unit[cat] || '');
    });

    resultCount.textContent = m.results(total);
    emptyBox.hidden = total !== 0;
    searchClear.hidden = searchInput.value.length === 0;

    tabs.forEach(function (t) {
      var on = t.getAttribute('data-filter') === state.filter;
      t.setAttribute('aria-selected', on ? 'true' : 'false');
      t.tabIndex = on ? 0 : -1;
    });
  }

  function clearSearch(keepFilter) {
    searchInput.value = '';
    state.query = '';
    if (!keepFilter) state.filter = 'all';
    render();
  }

  /* ---------- 검색 ---------- */
  if (searchInput) {
    searchInput.addEventListener('input', function () {
      state.query = searchInput.value;
      render();
    });
    searchInput.addEventListener('keydown', function (ev) {
      if (ev.key === 'Escape' && searchInput.value) {
        ev.preventDefault();
        clearSearch(true);
        searchInput.focus();
      }
    });
  }
  if (searchClear) {
    searchClear.addEventListener('click', function () {
      clearSearch(true);
      if (searchInput) searchInput.focus();
    });
  }
  if (emptyReset) {
    emptyReset.addEventListener('click', function () {
      clearSearch(false);
      if (searchInput) searchInput.focus();
    });
  }

  /* ---------- 카테고리 탭 ---------- */
  tabs.forEach(function (t) {
    t.addEventListener('click', function () {
      state.filter = t.getAttribute('data-filter');
      if (searchInput && searchInput.value) {
        searchInput.value = '';
        state.query = '';
      }
      render();
    });
    t.addEventListener('keydown', function (ev) {
      var idx = tabs.indexOf(t);
      var next = null;
      if (ev.key === 'ArrowRight') next = tabs[(idx + 1) % tabs.length];
      else if (ev.key === 'ArrowLeft') next = tabs[(idx - 1 + tabs.length) % tabs.length];
      else if (ev.key === 'Home') next = tabs[0];
      else if (ev.key === 'End') next = tabs[tabs.length - 1];
      if (next) {
        ev.preventDefault();
        next.focus();
        next.click();
      }
    });
  });

  /* ---------- 언어 버튼 ---------- */
  langBtns.forEach(function (b) {
    b.addEventListener('click', function () {
      var lang = b.getAttribute('data-lang');
      if (lang === state.lang) return;
      try { localStorage.setItem('hub_lang', lang); } catch (e) {}
      applyLang(lang);
    });
  });

  /* ---------- 테마 ---------- */
  function currentTheme() {
    return html.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
  }
  function updateThemeUi() {
    if (!themeBtn) return;
    var dark = currentTheme() === 'dark';
    var icon = themeBtn.querySelector('.theme-icon');
    if (icon) icon.textContent = dark ? '☀️' : '🌙';
    themeBtn.setAttribute('aria-label', dark ? META[state.lang].themeLight : META[state.lang].themeDark);
    themeBtn.setAttribute('aria-pressed', dark ? 'true' : 'false');
    var tc = document.querySelector('meta[name="theme-color"]');
    if (tc) tc.setAttribute('content', dark ? '#081120' : '#0b1f3a');
  }
  if (themeBtn) {
    themeBtn.addEventListener('click', function () {
      var next = currentTheme() === 'dark' ? 'light' : 'dark';
      html.setAttribute('data-theme', next);
      try { localStorage.setItem('hub_theme', next); } catch (e) {}
      updateThemeUi();
    });
  }
  try {
    var mq = window.matchMedia('(prefers-color-scheme: dark)');
    var onScheme = function (ev) {
      var saved = null;
      try { saved = localStorage.getItem('hub_theme'); } catch (e) {}
      if (saved !== 'light' && saved !== 'dark') {
        html.setAttribute('data-theme', ev.matches ? 'dark' : 'light');
        updateThemeUi();
      }
    };
    if (mq.addEventListener) mq.addEventListener('change', onScheme);
    else if (mq.addListener) mq.addListener(onScheme);
  } catch (e) {}

  /* ---------- 시작 ---------- */
  applyLang(initialLang());
})();
