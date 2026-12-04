(function (global) {
  function currentPage() {
    const p = location.pathname.replace(/\/+$/, '') || '/';
    if (p.endsWith('/explore') || p.includes('/explore/')) return 'explore';
    if (p.endsWith('/diagnose') || p.includes('/diagnose/')) return 'diagnose';
    if (p.endsWith('/children') || p.includes('/children/')) return 'children';
    if (p.endsWith('/wrongbook') || p.includes('/wrongbook/')) return 'wrongbook';
    if (p.endsWith('/english') || p.includes('/english/')) return 'english';
    if (p.endsWith('/iq') || p.includes('/iq/')) return 'iq';
    return 'home';
  }

  function redirectHashIfNeeded() {
    const hash = location.hash || '';
    if (!hash || hash === '#') return false;
    const id = hash.slice(1);
    if (!/^(cnm|cne|cnc|cnp|cnd|cns|cnh|cnb|cng|cnz|cnk)_/.test(id)) return false;
    const page = currentPage();
    if (page !== 'home') return false;
    const subject = KGSubjects.hashSubject(hash) || 'math';
    const url = KGSubjects.withSubject('/explore/' + hash, subject);
    location.replace(url);
    return true;
  }

  function mountNav(active) {
    const subject = KGSubjects.parseSubjectParam();
    const conf = KGSubjects.SUBJECTS[subject];
    const page = active || currentPage();
    const nav = document.createElement('header');
    nav.className = 'site-nav';
    nav.innerHTML = `
      <a class="brand" href="${KGSubjects.withSubject('/', subject)}">中小学知识图谱</a>
      <nav class="nav-links" aria-label="主导航">
        <a data-page="home" href="${KGSubjects.withSubject('/', subject)}">首页</a>
        <a data-page="explore" href="${KGSubjects.withSubject('/explore/', subject)}">知识图谱</a>
        <a data-page="diagnose" href="${KGSubjects.withSubject('/diagnose/', subject)}">诊断</a>
        <a data-page="english" href="/english/">每日一句</a>
        <a data-page="wrongbook" href="/wrongbook/">错题本</a>
        <a data-page="children" href="/children/">孩子档案</a>
        <a href="https://github.com/xiaoyang111222/cn-math-taxonomy" target="_blank" rel="noopener">关于</a>
      </nav>
      <div class="subject-switch" id="subjectSwitch"></div>
    `;
    document.body.prepend(nav);
    nav.querySelectorAll('.nav-links a[data-page]').forEach((a) => {
      if (a.getAttribute('data-page') === page) a.classList.add('active');
    });
    const sw = nav.querySelector('#subjectSwitch');
    for (const id of KGSubjects.NAV_ORDER) {
      const s = KGSubjects.SUBJECTS[id];
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.textContent = s.label;
      if (id === subject) btn.classList.add('active');
      if (id === 'physics') btn.style.setProperty('--primary', s.accent);
      btn.addEventListener('click', () => {
        const next = KGSubjects.withSubject(location.pathname + location.hash, id);
        // preserve grade/target query when sensible
        const sp = new URLSearchParams(location.search);
        const u = new URL(next, location.origin);
        if (sp.get('grade')) u.searchParams.set('grade', sp.get('grade'));
        if (sp.get('target')) u.searchParams.set('target', sp.get('target'));
        if (sp.get('demo')) u.searchParams.set('demo', sp.get('demo'));
        location.href = u.pathname + u.search + u.hash;
      });
      sw.appendChild(btn);
    }

    if (page === 'home') {
      const banner = document.createElement('a');
      banner.className = 'iq-banner';
      banner.href = '/iq/';
      banner.textContent = '儿童智商测试（本地演示入口）→';
      nav.after(banner);
    }

    if ('serviceWorker' in navigator) {
      navigator.serviceWorker.register('/sw.js').catch(() => {});
    }
    return { subject, conf, page };
  }

  global.KGNav = { mountNav, currentPage, redirectHashIfNeeded };
})(window);
