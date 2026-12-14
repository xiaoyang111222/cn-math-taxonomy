(async function () {
  const { subject, conf } = KGNav.mountNav('explore');
  const params = new URLSearchParams(location.search);
  let stage = '全部';
  let gradeFilter = KGSubjects.parseGradeQuery(params.get('grade'), subject);
  let domain = '';
  let query = '';
  let currentId = null;
  let collapsed = false;
  let forceExpand = false;
  let graph = null;

  document.getElementById('toggleSide').addEventListener('click', () => {
    document.getElementById('side').classList.toggle('collapsed');
  });

  const stageBox = document.getElementById('stages');
  for (const s of conf.stages) {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'chip' + (s === stage ? ' active' : '');
    b.textContent = s;
    b.addEventListener('click', () => {
      stage = s;
      stageBox.querySelectorAll('.chip').forEach((x) => x.classList.remove('active'));
      b.classList.add('active');
      if (s !== '全部') gradeFilter = null;
      forceExpand = false;
      renderTree();
    });
    stageBox.appendChild(b);
  }

  const gradeSel = document.getElementById('gradeSel');
  const seenG = new Set();
  for (const c of conf.homeCards) {
    const key = c.grade;
    if (seenG.has(key)) continue;
    seenG.add(key);
    const opt = document.createElement('option');
    opt.value = key;
    opt.textContent = c.label;
    if (gradeFilter && c.filter.grade === gradeFilter.grade && (gradeFilter.semester == null || c.filter.semester === gradeFilter.semester || (!c.filter.semester && !gradeFilter.semester))) {
      opt.selected = true;
    }
    gradeSel.appendChild(opt);
  }
  gradeSel.addEventListener('change', () => {
    gradeFilter = gradeSel.value ? KGSubjects.parseGradeQuery(gradeSel.value, subject) : null;
    forceExpand = false;
    renderTree();
  });

  const domainSel = document.getElementById('domainSel');
  for (const d of conf.domains) {
    const opt = document.createElement('option');
    opt.value = d;
    opt.textContent = d;
    domainSel.appendChild(opt);
  }
  domainSel.addEventListener('change', () => {
    domain = domainSel.value;
    renderTree();
  });

  let searchTimer = null;
  document.getElementById('search').addEventListener('input', (e) => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => {
      query = e.target.value;
      renderTree();
    }, 180);
  });

  document.getElementById('upLayers').addEventListener('change', () => {
    if (currentId) selectTopic(currentId, false);
  });
  document.getElementById('fitBtn').addEventListener('click', () => graph && graph.fit());
  document.getElementById('expandAll').addEventListener('click', () => {
    forceExpand = true;
    renderTree();
    if (currentId) selectTopic(currentId, false);
  });

  await KGData.loadCore();
  graph = KGGraph.createGraph(document.getElementById('cy'), {
    onSelect(id) { selectTopic(id, true); },
  });

  function filteredList() {
    const opts = { stage, domain: domain || undefined, q: query || undefined };
    if (gradeFilter) {
      opts.grade = gradeFilter.grade;
      if (gradeFilter.semester) opts.semester = gradeFilter.semester;
    }
    return KGData.filterTopics(subject, opts);
  }

  function renderTree() {
    const tree = document.getElementById('tree');
    let list = filteredList();
    const expandBtn = document.getElementById('expandAll');
    collapsed = stage === '全部' && !gradeFilter && !query && !domain && list.length > 40 && !forceExpand;
    if (collapsed) {
      expandBtn.style.display = '';
      expandBtn.textContent = `共 ${list.length} 个，点此展开全部`;
      // show one representative per grade card
      const byKey = new Map();
      for (const t of list) {
        const key = KGSubjects.gradeLabel(t, subject);
        if (!byKey.has(key)) byKey.set(key, []);
        byKey.get(key).push(t);
      }
      tree.innerHTML = '';
      for (const [label, items] of byKey) {
        const det = document.createElement('details');
        det.open = false;
        det.innerHTML = `<summary>${label}（${items.length}）</summary>`;
        const wrap = document.createElement('div');
        for (const t of items.slice(0, 30)) wrap.appendChild(topicBtn(t));
        if (items.length > 30) {
          const more = document.createElement('p');
          more.className = 'muted';
          more.textContent = `…另有 ${items.length - 30} 个，展开全部后可浏览`;
          wrap.appendChild(more);
        }
        det.appendChild(wrap);
        tree.appendChild(det);
      }
      return;
    }
    expandBtn.style.display = 'none';

    const groups = new Map();
    for (const t of list) {
      const gLabel = KGSubjects.gradeLabel(t, subject);
      const chapter = t.chapter || '未分章';
      const key = gLabel + ' · ' + chapter;
      if (!groups.has(key)) groups.set(key, []);
      groups.get(key).push(t);
    }
    tree.innerHTML = '';
    for (const [key, items] of groups) {
      const det = document.createElement('details');
      det.open = items.some((t) => t.id === currentId) || groups.size <= 8;
      det.innerHTML = `<summary>${key}（${items.length}）</summary>`;
      const wrap = document.createElement('div');
      for (const t of items) wrap.appendChild(topicBtn(t));
      det.appendChild(wrap);
      tree.appendChild(det);
    }
    if (!list.length) tree.innerHTML = '<p class="muted">无匹配知识点</p>';
  }

  function topicBtn(t) {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'topic-item' + (t.id === currentId ? ' active' : '');
    b.textContent = t.name;
    b.title = t.id;
    b.addEventListener('click', () => selectTopic(t.id, true));
    return b;
  }

  function selectTopic(id, pushHash) {
    id = KGData.resolveAlias(id);
    const topic = KGData.cache.byId[id];
    if (!topic) return;
    currentId = id;
    if (pushHash) {
      history.replaceState(null, '', KGSubjects.withSubject('/explore/#' + id, subject));
    }
    const upRaw = document.getElementById('upLayers').value;
    const up = upRaw === 'all' ? Infinity : Number(upRaw);
    const nb = KGData.localNeighborhood(id, up, 1);
    graph.render(nb, id, { subjectId: subject });
    renderDetail(topic);
    renderTree();
  }

  async function renderDetail(topic) {
    const detail = document.getElementById('detail');
    const prereqs = (KGData.cache.prereqOf[topic.id] || []).map((d) => ({
      ...d, topic: KGData.cache.byId[d.prerequisiteId],
    }));
    const deps = (KGData.cache.dependantsOf[topic.id] || []).map((d) => ({
      ...d, topic: KGData.cache.byId[d.topicId],
    }));
    const stds = (topic.standards || []).map((s) => KGData.cache.standards[s.id]).filter(Boolean);
    let sample = '';
    try {
      const qpack = await KGData.loadQuestions(subject);
      const qs = (qpack.byTopic[topic.id] || []).slice(0, 2);
      sample = qs.map((q) => `
        <div class="sample-q">
          <div>${q.prompt}</div>
          ${q.figure ? `<div class="q-figure">${q.figure}</div>` : ''}
          <details><summary>答案</summary><p>${q.answer}${q.explanation ? ' — ' + q.explanation : ''}</p></details>
        </div>`).join('') || '<p class="muted">暂无样题</p>';
    } catch (_) {
      sample = '<p class="muted">样题加载失败</p>';
    }

    detail.innerHTML = `
      <h2 title="${topic.id}">${topic.name}</h2>
      <div class="detail-meta">
        <span class="pill">${KGSubjects.gradeLabel(topic, subject)}</span>
        <span class="pill">${topic.domain || ''}</span>
        <span class="pill">${topic.type || ''}</span>
        <span class="pill">${topic.id}</span>
      </div>
      <p>${topic.description || ''}</p>
      <h3>掌握标准</h3>
      <ul>${(topic.mastery_criteria || []).map((x) => `<li>${x}</li>`).join('') || '<li class="muted">无</li>'}</ul>
      <h3>课标条目</h3>
      <ul>${stds.map((s) => `<li><strong>${s.id}</strong> ${(s.text || s.title || '').slice(0, 120)}</li>`).join('') || '<li class="muted">无</li>'}</ul>
      <h3>样题</h3>
      ${sample}
      <h3>先修</h3>
      <ul>${prereqs.map((d) => `<li><a href="#${d.prerequisiteId}">${d.topic ? d.topic.name : d.prerequisiteId}</a> <span class="muted">(${d.strength})</span></li>`).join('') || '<li class="muted">无</li>'}</ul>
      <h3>被哪些知识点依赖</h3>
      <ul>${deps.map((d) => `<li><a href="#${d.topicId}">${d.topic ? d.topic.name : d.topicId}</a></li>`).join('') || '<li class="muted">无</li>'}</ul>
      ${(topic.mathLinks || []).length ? `<h3>相关数学知识点</h3><ul>${topic.mathLinks.map((m) => `<li><a href="/explore/#${m.id}">${(KGData.cache.byId[m.id] || {}).name || m.id}</a> <span class="muted">${m.reason || ''}</span></li>`).join('')}</ul>` : ''}
      <p style="margin-top:16px">
        <a class="btn block" href="${KGSubjects.withSubject('/diagnose/?target=' + encodeURIComponent(topic.id), subject)}">诊断这个知识点</a>
      </p>
    `;
    detail.querySelectorAll('a[href^="#"]').forEach((a) => {
      a.addEventListener('click', (e) => {
        e.preventDefault();
        selectTopic(a.getAttribute('href').slice(1), true);
      });
    });
  }

  renderTree();
  const hashId = (location.hash || '').replace(/^#/, '');
  if (hashId) selectTopic(hashId, false);
  else if (gradeFilter) {
    const first = filteredList()[0];
    if (first) selectTopic(first.id, true);
  } else if (subject === 'math') {
    selectTopic('cnm_221', true);
  } else {
    const first = KGData.topicsForSubject(subject)[0];
    if (first) selectTopic(first.id, true);
  }

  window.addEventListener('hashchange', () => {
    const id = (location.hash || '').replace(/^#/, '');
    if (id && id !== currentId) selectTopic(id, false);
  });
})();
