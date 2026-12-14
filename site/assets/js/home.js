(async function () {
  if (KGNav.redirectHashIfNeeded()) return;
  const { subject, conf } = KGNav.mountNav('home');
  const app = document.getElementById('app');
  try {
    await KGData.loadCore();
    await KGData.loadQuestions(subject).catch(() => null);
    const stats = KGData.statsForSubject(subject);
    app.innerHTML = `
      <section class="hero">
        <h1>中小学·高中知识图谱</h1>
        <p class="muted">${conf.blurb}</p>
      </section>
      <section class="steps">
        <div class="card"><strong>1. 选知识点</strong><span class="muted">按年级浏览，或搜索具体概念</span></div>
        <div class="card"><strong>2. 自适应答题</strong><span class="muted">答错会沿先修边回溯到根因</span></div>
        <div class="card"><strong>3. 学习路径</strong><span class="muted">看清薄弱点与推荐路径</span></div>
      </section>
      <section class="grid-stats">
        <div class="card stat-card"><div class="num">${stats.topics.toLocaleString()}</div><div class="lbl">知识点</div></div>
        <div class="card stat-card"><div class="num">${stats.edges.toLocaleString()}</div><div class="lbl">先修边</div></div>
        <div class="card stat-card"><div class="num">${stats.questions.toLocaleString()}</div><div class="lbl">题目</div></div>
        <div class="card stat-card"><div class="num">${stats.standards.toLocaleString()}</div><div class="lbl">课标条目</div></div>
      </section>
      <div class="cta-row">
        <a class="btn" href="${KGSubjects.withSubject('/diagnose/', subject)}">开始诊断</a>
        <a class="btn secondary" href="${KGSubjects.withSubject('/explore/', subject)}">浏览知识图谱</a>
        ${subject === 'math' ? `<a class="btn ghost" href="/explore/#cnm_221">先看看「配方法」</a>` : ''}
      </div>
      <h2 class="section-title">${conf.label} · 年级入口</h2>
      <div class="grade-grid" id="grades"></div>
    `;
    const box = document.getElementById('grades');
    for (const card of conf.homeCards) {
      const a = document.createElement('a');
      a.className = 'grade-card';
      const q = new URLSearchParams();
      if (subject !== 'math') q.set('subject', subject);
      q.set('grade', card.grade);
      a.href = `/explore/?${q.toString()}`;
      const count = KGData.filterTopics(subject, card.filter).length;
      a.innerHTML = `<strong>${card.label}</strong><span>${count} 个知识点</span>`;
      box.appendChild(a);
    }
  } catch (e) {
    app.innerHTML = `<div class="card"><p>加载失败：${e.message}</p><p class="muted">请用 <code>npm run site</code> 启动本地服务后再打开。</p></div>`;
  }
})();
