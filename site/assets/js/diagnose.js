(async function () {
  const { subject, conf } = KGNav.mountNav('diagnose');
  const app = document.getElementById('app');
  const params = new URLSearchParams(location.search);
  const demo = params.get('demo') === '1';
  const target = params.get('target');
  const gradeQ = params.get('grade');

  await KGData.loadCore();
  const qpack = await KGData.loadQuestions(subject);

  let session = KGStorage.getSession(subject);
  if (demo || target || gradeQ) {
    // auto-start overrides saved session when URL specifies scope
    session = null;
  }

  if (session && session.subjectId === subject && !session.done) {
    await resumeOrAsk(session);
  } else if (target || gradeQ || demo) {
    await startFromUrl();
  } else {
    renderStart();
  }

  async function startFromUrl() {
    let roots = [];
    let label = '';
    if (target) {
      const id = KGData.resolveAlias(target);
      if (!KGData.cache.byId[id]) {
        app.innerHTML = `<div class="card">找不到知识点 ${target}</div>`;
        return;
      }
      roots = [id];
      label = KGData.cache.byId[id].name;
    } else if (gradeQ) {
      const filter = KGSubjects.parseGradeQuery(gradeQ, subject);
      roots = KGData.filterTopics(subject, filter || {}).map((t) => t.id);
      label = gradeQ;
    } else if (demo) {
      roots = ['cnm_221'];
      label = '配方法（演示）';
    }
    if (!roots.length) {
      app.innerHTML = `<div class="card">该范围没有知识点</div>`;
      return;
    }
    // demo: limit breadth for speed
    if (demo && roots.length > 1) roots = roots.slice(0, 1);
    session = KGDiagnose.createSession({ subjectId: subject, roots, label, demo });
    // for whole-book, only seed roots; backlog grows via prereq expansion on wrong answers
    // But whole-book should test many topics — enqueue all as initial queue
    session.queue = roots.slice();
    if (demo) session.questionsPerTopic = 1;
    KGStorage.setSession(subject, session);
    await runQuiz();
  }

  function renderStart() {
    const existing = KGStorage.getSession(subject);
    app.innerHTML = `
      <section class="diag-start">
        <h1>诊断 · ${conf.label}</h1>
        <p class="muted">选择知识点或整册开始。答错会沿硬先修边回溯。</p>
        ${existing && !existing.done ? `<div class="card" style="margin-bottom:12px">
          <p>发现未完成的诊断：${existing.label || ''}（已测 ${Object.keys(existing.status||{}).length} 个点）</p>
          <div class="cta-row">
            <button class="btn" id="resumeBtn" type="button">继续</button>
            <button class="btn secondary" id="discardBtn" type="button">放弃并重新开始</button>
          </div>
        </div>` : ''}
        <div class="search-row">
          <input class="input" id="q" placeholder="搜索知识点" />
          <div class="chip-row" id="stages"></div>
        </div>
        <h2>按年级整册诊断</h2>
        <div class="grade-grid" id="books"></div>
        <h2>按知识点</h2>
        <div class="book-groups" id="groups"></div>
      </section>
    `;
    if (existing && !existing.done) {
      document.getElementById('resumeBtn').onclick = () => resumeOrAsk(existing);
      document.getElementById('discardBtn').onclick = () => {
        KGStorage.setSession(subject, null);
        renderStart();
      };
    }
    const stages = document.getElementById('stages');
    let stage = '全部';
    for (const s of conf.stages) {
      const b = document.createElement('button');
      b.className = 'chip' + (s === stage ? ' active' : '');
      b.textContent = s;
      b.onclick = () => {
        stage = s;
        stages.querySelectorAll('.chip').forEach((x) => x.classList.remove('active'));
        b.classList.add('active');
        paintTopics();
      };
      stages.appendChild(b);
    }
    const books = document.getElementById('books');
    for (const c of conf.homeCards) {
      const a = document.createElement('a');
      a.className = 'grade-card';
      const qs = new URLSearchParams();
      if (subject !== 'math') qs.set('subject', subject);
      qs.set('grade', c.grade);
      a.href = `/diagnose/?${qs}`;
      a.innerHTML = `<strong>${c.label}</strong><span>整册诊断</span>`;
      books.appendChild(a);
    }
    const qInput = document.getElementById('q');
    qInput.addEventListener('input', () => paintTopics());
    function paintTopics() {
      const list = KGData.filterTopics(subject, { stage, q: qInput.value });
      const box = document.getElementById('groups');
      const byChapter = new Map();
      for (const t of list.slice(0, 400)) {
        const key = KGSubjects.gradeLabel(t, subject) + ' · ' + (t.chapter || '');
        if (!byChapter.has(key)) byChapter.set(key, []);
        byChapter.get(key).push(t);
      }
      box.innerHTML = '';
      let i = 0;
      for (const [key, items] of byChapter) {
        const det = document.createElement('details');
        det.open = i < 2;
        i++;
        det.innerHTML = `<summary>${key}（${items.length}）</summary>`;
        for (const t of items) {
          const row = document.createElement('div');
          row.className = 'topic-pick';
          row.innerHTML = `<span>${t.name}<div class="muted">${t.id}</div></span>`;
          const btn = document.createElement('button');
          btn.className = 'btn secondary';
          btn.type = 'button';
          btn.textContent = '诊断';
          btn.onclick = () => {
            location.href = KGSubjects.withSubject('/diagnose/?target=' + encodeURIComponent(t.id), subject);
          };
          row.appendChild(btn);
          det.appendChild(row);
        }
        box.appendChild(det);
      }
    }
    paintTopics();
  }

  async function resumeOrAsk(s) {
    session = s;
    await runQuiz();
  }

  async function runQuiz() {
    const q = KGDiagnose.nextQuestion(session, qpack);
    KGStorage.setSession(subject, session);
    if (!q) {
      session.done = true;
      KGStorage.setSession(subject, session);
      if (session.wrong.length) KGStorage.addWrongItems(session.wrong);
      return showResult();
    }
    const topic = KGData.cache.byId[q.topicId];
    const testedCount = Object.keys(session.status).length;
    const totalHint = Math.max(session.roots.length, testedCount + session.queue.length);
    const pct = Math.min(100, Math.round((testedCount / totalHint) * 100));
    app.innerHTML = `
      <div class="card quiz-card">
        <div class="muted">${session.label || conf.label} · ${topic ? topic.name : q.topicId}</div>
        <div class="progress-bar"><span style="width:${pct}%"></span></div>
        <div class="prompt">${q.prompt}${q.figure ? `<div class="q-figure">${q.figure}</div>` : ''}</div>
        <div id="answerArea"></div>
        <div class="cta-row" style="margin-top:16px">
          <button class="btn" id="submitBtn" type="button">提交</button>
          <button class="btn secondary" id="quitBtn" type="button">结束并查看结果</button>
        </div>
        <p class="muted" id="feedback"></p>
      </div>
    `;
    const area = document.getElementById('answerArea');
    let userAnswer = '';
    if (q.type === 'choice' && Array.isArray(q.choices)) {
      const box = document.createElement('div');
      box.className = 'choices';
      for (const c of q.choices) {
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'choice-btn';
        b.textContent = `${c.key}. ${c.text}`;
        b.onclick = () => {
          box.querySelectorAll('.choice-btn').forEach((x) => x.classList.remove('selected'));
          b.classList.add('selected');
          userAnswer = c.key;
        };
        box.appendChild(b);
      }
      area.appendChild(box);
    } else {
      area.innerHTML = `<div class="numeric-row"><input class="input" id="numAns" placeholder="输入答案" /><button class="btn secondary" type="button" id="okNum">确定</button></div>`;
      const input = document.getElementById('numAns');
      input.focus();
      document.getElementById('okNum').onclick = () => { userAnswer = input.value; doSubmit(); };
      input.addEventListener('keydown', (e) => { if (e.key === 'Enter') { userAnswer = input.value; doSubmit(); } });
    }

    async function doSubmit() {
      if (q.type !== 'choice') userAnswer = (document.getElementById('numAns') || {}).value || userAnswer;
      if (!String(userAnswer || '').trim()) {
        document.getElementById('feedback').textContent = '请先作答';
        return;
      }
      const correct = KGDiagnose.checkAnswer(q, userAnswer);
      KGDiagnose.applyAnswer(session, q, userAnswer, correct);
      KGStorage.setSession(subject, session);
      document.getElementById('feedback').textContent = correct ? '✓ 正确' : `✗ 不正确。参考答案：${q.answer}`;
      document.getElementById('submitBtn').disabled = true;
      setTimeout(() => runQuiz(), correct ? 400 : 900);
    }
    document.getElementById('submitBtn').onclick = doSubmit;
    document.getElementById('quitBtn').onclick = () => {
      session.done = true;
      KGStorage.setSession(subject, session);
      if (session.wrong.length) KGStorage.addWrongItems(session.wrong);
      showResult();
    };
  }

  function showResult() {
    const summary = KGDiagnose.summarize(session);
    const name = (id) => (KGData.cache.byId[id] || {}).name || id;
    app.innerHTML = `
      <h1>诊断结果</h1>
      <p class="muted">${conf.label} · ${session.label || ''} · ${new Date(session.startedAt).toLocaleString()}</p>
      <div class="result-grid">
        <div class="card result-card mastered"><h3>已掌握 ${summary.mastered.length}</h3><ul>${summary.mastered.slice(0,8).map((id)=>`<li>${name(id)}</li>`).join('') || '<li class="muted">无</li>'}</ul></div>
        <div class="card result-card unstable"><h3>不稳 ${summary.unstable.length}</h3><ul>${summary.unstable.slice(0,8).map((id)=>`<li>${name(id)}</li>`).join('') || '<li class="muted">无</li>'}</ul></div>
        <div class="card result-card weak"><h3>薄弱 ${summary.weak.length}</h3><ul>${summary.weak.slice(0,8).map((id)=>`<li>${name(id)}</li>`).join('') || '<li class="muted">无</li>'}</ul></div>
        <div class="card result-card roots"><h3>薄弱根因 ${summary.rootCauses.length}</h3><ul>${summary.rootCauses.slice(0,8).map((id)=>`<li>${name(id)}</li>`).join('') || '<li class="muted">暂无</li>'}</ul></div>
      </div>
      <h2>学习路径图</h2>
      <div id="resultCy"></div>
      <div class="cta-row">
        <button class="btn" id="shareBtn" type="button">生成分享图</button>
        <button class="btn secondary" id="exportBtn" type="button">导出 JSON</button>
        <button class="btn secondary" id="printBtn" type="button">打印</button>
        <a class="btn ghost" href="${KGSubjects.withSubject('/diagnose/', subject)}">再测一次</a>
        <a class="btn ghost" href="/wrongbook/">查看错题本</a>
      </div>
    `;
    const focusId = summary.rootCauses[0] || summary.weak[0] || session.roots[0];
    if (focusId) {
      const pathTopics = KGDiagnose.learningPath(session, summary);
      const ids = new Set(pathTopics.map((t) => t.id).concat(session.roots));
      const nb = KGData.localNeighborhood(focusId, 3, 1);
      // merge path nodes
      for (const id of ids) {
        if (!nb.nodeIds.includes(id) && KGData.cache.byId[id]) {
          nb.nodeIds.push(id);
          nb.topics.push(KGData.cache.byId[id]);
        }
      }
      const g = KGGraph.createGraph(document.getElementById('resultCy'), {});
      g.render(nb, focusId, { subjectId: subject, weakIds: summary.weak.concat(summary.rootCauses) });
    }

    document.getElementById('exportBtn').onclick = () => {
      const blob = new Blob([JSON.stringify({ session, summary }, null, 2)], { type: 'application/json' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = `diagnose-${subject}-${Date.now()}.json`;
      a.click();
    };
    document.getElementById('printBtn').onclick = () => window.print();
    document.getElementById('shareBtn').onclick = () => {
      const canvas = KGShare.drawShareCard({
        subjectLabel: conf.label,
        scope: session.label || '',
        mastered: summary.mastered,
        unstable: summary.unstable,
        weak: summary.weak,
        untested: Math.max(0, session.roots.length - Object.keys(session.status).length),
        rootNames: summary.rootCauses.map(name),
        weakNames: summary.weak.map(name),
        qrUrl: location.origin + '/?from=share',
      });
      const modal = document.createElement('div');
      modal.className = 'share-modal';
      modal.innerHTML = `<div class="inner"><h3>分享图</h3><img alt="分享图" /><div class="cta-row"><a class="btn" id="dlShare" download="share.png">下载</a><button class="btn secondary" id="closeShare" type="button">关闭</button></div><p class="muted">手机可长按图片保存</p></div>`;
      const img = modal.querySelector('img');
      img.src = canvas.toDataURL('image/png');
      modal.querySelector('#dlShare').href = img.src;
      modal.querySelector('#closeShare').onclick = () => modal.remove();
      modal.addEventListener('click', (e) => { if (e.target === modal) modal.remove(); });
      document.body.appendChild(modal);
    };
  }
})();
