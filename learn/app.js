/* 费曼精讲独立板块前端逻辑（零构建依赖，按需懒加载 data/tutorials/*.json） */
(function () {
  'use strict';

  var ROOT_EL = document.getElementById('learn-root');
  var BOX_ACCENTS = ['#0f6e62', '#2563eb', '#7c3aed', '#059669', '#d97706'];
  var state = {
    index: null,
    packCache: {},
    stageFilter: 'all',
    query: '',
    sideQuery: '',
    sideOpen: false
  };

  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function renderRich(s) {
    var html = esc(s);
    html = html.replace(/`([^`]+)`/g, '<code>$1</code>');
    html = html.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
    html = html.replace(/\n/g, '<br>');
    return html;
  }

  function parseParams() {
    var sp = new URLSearchParams(window.location.search);
    return {
      pack: sp.get('pack') || '',
      lesson: sp.get('lesson') || '',
      stage: sp.get('stage') || '',
      fromTopic: sp.get('fromTopic') || '',
      from: sp.get('from') || ''
    };
  }

  function subjectOfTopicId(id) {
    id = String(id || '');
    if (id.indexOf('cne_') === 0) return 'english';
    if (id.indexOf('cnp_') === 0) return 'physics';
    if (id.indexOf('cnc_') === 0) return 'chinese';
    if (id.indexOf('cns_') === 0) return 'science';
    if (id.indexOf('cnd_') === 0) return 'morality';
    if (id.indexOf('cnh_') === 0) return 'history';
    if (id.indexOf('cng_') === 0) return 'geography';
    if (id.indexOf('cnb_') === 0) return 'biology';
    if (id.indexOf('cnk_') === 0) return 'chemistry';
    return 'math';
  }

  function exploreHref(topicId) {
    var subj = subjectOfTopicId(topicId);
    var q = subj === 'math' ? '' : '?subject=' + encodeURIComponent(subj);
    return '../explore/' + q + '#' + encodeURIComponent(topicId);
  }

  function diagnoseHref(topicId) {
    var subj = subjectOfTopicId(topicId);
    var q = '?target=' + encodeURIComponent(topicId);
    if (subj !== 'math') q += '&subject=' + encodeURIComponent(subj);
    return '../diagnose/' + q;
  }

  function learnHref(packId, lessonId, extra) {
    var q = '?pack=' + encodeURIComponent(packId);
    if (lessonId) q += '&lesson=' + encodeURIComponent(lessonId);
    if (extra && extra.fromTopic) q += '&fromTopic=' + encodeURIComponent(extra.fromTopic);
    if (extra && extra.from) q += '&from=' + encodeURIComponent(extra.from);
    return './' + q;
  }

  async function fetchJson(url) {
    var res = await fetch(url);
    if (!res.ok) throw new Error('HTTP ' + res.status + ' (' + url + ')');
    return res.json();
  }

  async function ensureIndex() {
    if (!state.index) {
      state.index = await fetchJson('../data/tutorial-index.json');
    }
    return state.index;
  }

  async function ensurePack(packId) {
    if (state.packCache[packId]) return state.packCache[packId];
    var idx = await ensureIndex();
    var meta = (idx.books || []).find(function (b) { return b.packId === packId; });
    if (!meta) throw new Error('未找到教程分册：' + packId);
    var data = await fetchJson('../' + meta.path);
    state.packCache[packId] = data;
    return data;
  }

  function renderShelf() {
    var idx = state.index;
    var books = idx.books || [];
    var q = state.query.trim().toLowerCase();
    var doneTotal = window.CnmLearn ? window.CnmLearn.totalDone() : 0;
    var last = window.CnmLearn ? window.CnmLearn.getLast() : null;

    var html = [];
    html.push('<section class="shelf-hero">');
    html.push('<h1>全学科第一性原理 · 费曼情景对话精讲</h1>');
    html.push('<p>从初中底座、高中全科到大学数理与工程前沿，用生活直觉对话、结构化思维图解与四维精讲，把每个薄弱知识点彻底讲透。</p>');
    html.push('<div class="shelf-stats">');
    html.push('<div class="shelf-stat"><strong>' + idx.totalBooks + '</strong>册精讲</div>');
    html.push('<div class="shelf-stat"><strong>' + idx.totalModules + '</strong>大模块</div>');
    html.push('<div class="shelf-stat"><strong>' + idx.totalLessons + '</strong>节费曼对话</div>');
    html.push('<div class="shelf-stat"><strong>' + idx.totalVizCards + '</strong>张原生图解</div>');
    html.push('<div class="shelf-stat"><strong>' + doneTotal + '</strong>节已学完</div>');
    html.push('</div>');
    html.push('</section>');

    if (last && last.pack && last.lesson) {
      html.push('<div class="shelf-continue">');
      html.push('<div class="shelf-continue-meta">上次学到：<strong>' + esc(last.title || last.lesson) + '</strong></div>');
      html.push('<a class="reader-btn" href="' + learnHref(last.pack, last.lesson) + '">继续精讲 →</a>');
      html.push('</div>');
    }

    html.push('<div class="shelf-controls">');
    html.push('<div class="stage-filter" role="tablist">');
    var tabs = [{ id: 'all', label: '全部学段' }].concat(idx.stages || []);
    tabs.forEach(function (st) {
      var cls = 'stage-btn' + (state.stageFilter === st.id ? ' on' : '');
      html.push('<button type="button" class="' + cls + '" data-stage="' + esc(st.id) + '">' + esc(st.label) + '</button>');
    });
    html.push('</div>');
    html.push('<input id="shelf-q" class="shelf-search" type="search" placeholder="搜索学科或书名，如 概率、电路、物理…" value="' + esc(state.query) + '">');
    html.push('</div>');

    var stagesToShow = (idx.stages || []).filter(function (st) {
      return state.stageFilter === 'all' || state.stageFilter === st.id;
    });

    var shownAny = false;
    stagesToShow.forEach(function (st) {
      var list = books.filter(function (b) {
        if (b.stage !== st.id) return false;
        if (!q) return true;
        var hay = (b.title + ' ' + b.subjectLabel + ' ' + b.subtitle).toLowerCase();
        return hay.indexOf(q) >= 0;
      });
      if (!list.length) return;
      shownAny = true;
      html.push('<section class="stage-section">');
      html.push('<div class="stage-section-head"><h2>' + esc(st.label) + '</h2><span>' + esc(st.desc) + '（' + list.length + ' 册）</span></div>');
      html.push('<div class="book-grid">');
      list.forEach(function (b) {
        var done = window.CnmLearn ? window.CnmLearn.countDoneInPack(b.packId) : 0;
        var pct = b.lessonCount ? Math.min(100, Math.round((done / b.lessonCount) * 100)) : 0;
        html.push('<a class="book-card" style="--book-color:' + esc(b.primary || '#0f6e62') + '" href="' + learnHref(b.packId) + '">');
        html.push('<div class="book-card-top"><span class="book-badge">' + esc(b.subjectLabel) + '</span><span class="book-size">' + b.moduleCount + ' 模块 · ' + b.lessonCount + ' 节</span></div>');
        html.push('<h3>' + esc(b.shortTitle) + '</h3>');
        html.push('<p>' + esc(b.subtitle) + '</p>');
        html.push('<div class="book-meta"><span>已学 ' + done + ' / ' + b.lessonCount + ' 节</span><span>进入精讲 →</span></div>');
        html.push('<div class="book-progress-bar"><div class="book-progress-fill" style="width:' + pct + '%"></div></div>');
        html.push('</a>');
      });
      html.push('</div></section>');
    });

    if (!shownAny) {
      html.push('<div class="learn-loading">没有匹配的教程分册，换个关键词试试。</div>');
    }

    ROOT_EL.innerHTML = html.join('');
    document.title = '费曼精讲 · 中小学·高中知识图谱';

    ROOT_EL.querySelectorAll('.stage-btn').forEach(function (btn) {
      btn.addEventListener('click', function () {
        state.stageFilter = btn.getAttribute('data-stage') || 'all';
        renderShelf();
      });
    });
    var qEl = document.getElementById('shelf-q');
    if (qEl) {
      qEl.addEventListener('input', function () {
        state.query = qEl.value;
        renderShelf();
        var nextQ = document.getElementById('shelf-q');
        if (nextQ) { nextQ.focus(); nextQ.setSelectionRange(nextQ.value.length, nextQ.value.length); }
      });
    }
  }

  function renderReader(pack, params) {
    var lessons = pack.lessons || [];
    if (!lessons.length) {
      ROOT_EL.innerHTML = '<div class="learn-error">该分册暂无内容。</div>';
      return;
    }
    var curIdx = lessons.findIndex(function (l) { return l.id === params.lesson; });
    if (curIdx < 0) curIdx = 0;
    var cur = lessons[curIdx];
    var prev = curIdx > 0 ? lessons[curIdx - 1] : null;
    var next = curIdx < lessons.length - 1 ? lessons[curIdx + 1] : null;
    var isDone = window.CnmLearn ? window.CnmLearn.isDone(pack.packId, cur.id) : false;

    if (window.CnmLearn) {
      window.CnmLearn.noteLast(pack.packId, cur.id, cur.title);
    }

    var extra = { fromTopic: params.fromTopic, from: params.from };
    var sq = state.sideQuery.trim().toLowerCase();

    var html = [];
    html.push('<div class="reader-topbar">');
    html.push('<div class="reader-crumb"><a href="./">← 返回精讲书架</a><span>/</span><span>' + esc(pack.stageLabel) + '</span><span>/</span><strong>' + esc(pack.shortTitle) + '</strong></div>');
    html.push('<button type="button" id="mobile-toc-toggle" class="reader-btn secondary mobile-toc-btn">' + (state.sideOpen ? '收起目录' : '展开目录') + '</button>');
    html.push('</div>');

    if (params.fromTopic) {
      var fromLabel = params.from === 'diagnose' ? '自适应诊断薄弱点' : '知识图谱节点';
      html.push('<div class="reader-context-banner">');
      html.push('<span>来自 ' + fromLabel + '（<code>' + esc(params.fromTopic) + '</code>）的针对性补学精讲</span>');
      html.push('<div style="display:flex;gap:8px;flex-wrap:wrap">');
      html.push('<a class="reader-btn secondary" href="' + exploreHref(params.fromTopic) + '">回图谱查看</a>');
      html.push('<a class="reader-btn" href="' + diagnoseHref(params.fromTopic) + '">学完了，去复测 →</a>');
      html.push('</div></div>');
    }

    html.push('<div class="reader-layout" style="--book-color:' + esc(pack.primary || '#0f6e62') + '">');

    // Left sidebar
    html.push('<aside class="reader-sidebar' + (state.sideOpen ? ' open' : '') + '">');
    html.push('<input id="side-q" class="reader-side-search" type="search" placeholder="在本书内筛选章节或关键词…" value="' + esc(state.sideQuery) + '">');
    var byMod = {};
    lessons.forEach(function (l) {
      byMod[l.moduleCode] = byMod[l.moduleCode] || [];
      byMod[l.moduleCode].push(l);
    });
    (pack.modules || []).forEach(function (m) {
      var list = (byMod[m.code] || []).filter(function (l) {
        if (!sq) return true;
        return (l.title + ' ' + m.title).toLowerCase().indexOf(sq) >= 0;
      });
      if (!list.length) return;
      var openAttr = (sq || m.code === cur.moduleCode) ? ' open' : '';
      html.push('<details class="mod-group"' + openAttr + '>');
      html.push('<summary>' + esc(m.code + ' · ' + m.title) + ' (' + list.length + ')</summary>');
      html.push('<ul class="mod-lesson-list">');
      list.forEach(function (l) {
        var active = l.id === cur.id ? ' class="active"' : '';
        var done = window.CnmLearn && window.CnmLearn.isDone(pack.packId, l.id);
        html.push('<li class="mod-lesson-item"><a' + active + ' href="' + learnHref(pack.packId, l.id, extra) + '"><span class="lesson-tick">' + (done ? '✓' : '·') + '</span><span>' + esc((l.idx ? l.idx + ' ' : '') + l.title) + '</span></a></li>');
      });
      html.push('</ul></details>');
    });
    html.push('</aside>');

    // Main article
    html.push('<article class="reader-article">');
    html.push('<div class="lesson-head">');
    html.push('<div><div class="lesson-kicker">' + esc(cur.moduleCode + ' · ' + cur.moduleTitle) + '</div><h1 class="lesson-title">' + esc((cur.idx ? cur.idx + ' ' : '') + cur.title) + '</h1></div>');
    html.push('<button type="button" id="toggle-done-btn" class="reader-btn' + (isDone ? ' done' : ' secondary') + '">' + (isDone ? '✓ 已学完' : '标记已学完') + '</button>');
    html.push('</div>');

    // Dialogue bubbles
    html.push('<div class="dialogue-list">');
    (cur.dialogue || []).forEach(function (turn, idx) {
      var isStudent = turn.speaker === '小敏' || turn.speaker === '学生' || idx % 2 === 0;
      var cls = isStudent ? 'student' : 'teacher';
      html.push('<div class="dlg-bubble ' + cls + '"><div class="dlg-speaker">' + esc(turn.speaker) + '</div><div>' + renderRich(turn.text) + '</div></div>');
    });
    html.push('</div>');

    // Feynman Quote
    if (cur.feynmanQuote) {
      html.push('<div class="feynman-quote"><div class="feynman-quote-label">费曼一句话金句</div><div class="feynman-quote-text">' + renderRich(cur.feynmanQuote) + '</div></div>');
    }

    // Native structured visual cards
    if (cur.vizBoxes && cur.vizBoxes.length) {
      html.push('<section class="viz-panel">');
      html.push('<h2 class="viz-panel-title">核心结构图解：' + esc(cur.vizCaption || cur.title) + '</h2>');
      html.push('<div class="viz-boxes">');
      cur.vizBoxes.forEach(function (btxt, i) {
        var acc = BOX_ACCENTS[i % BOX_ACCENTS.length];
        html.push('<div class="viz-box" style="--box-accent:' + acc + '"><span class="viz-box-step">0' + (i + 1) + '</span><div>' + renderRich(btxt) + '</div></div>');
      });
      html.push('</div></section>');
    }

    // 4-Dimension Core Notes
    if (cur.notes && cur.notes.length) {
      html.push('<section class="notes-section"><h3>四维核心精讲</h3><div class="notes-grid">');
      cur.notes.forEach(function (n) {
        html.push('<div class="note-card"><strong>' + esc(n.label) + '</strong><div>' + renderRich(n.text) + '</div></div>');
      });
      html.push('</div></section>');
    }

    // Linked taxonomy topics
    if (cur.topicIds && cur.topicIds.length) {
      html.push('<section class="linked-topics"><h3>关联知识图谱节点（去探索或直接检测）</h3><div class="topic-pills">');
      cur.topicIds.forEach(function (tid) {
        html.push('<span class="topic-pill"><code>' + esc(tid) + '</code><a href="' + exploreHref(tid) + '">图谱</a><span>·</span><a href="' + diagnoseHref(tid) + '">诊断</a></span>');
      });
      html.push('</div></section>');
    }

    // Prev / Next pager
    html.push('<nav class="lesson-pager" aria-label="章节翻页">');
    if (prev) {
      html.push('<a class="pager-link prev" href="' + learnHref(pack.packId, prev.id, extra) + '"><small>← 上一节</small>' + esc(prev.title) + '</a>');
    }
    if (next) {
      html.push('<a class="pager-link next" href="' + learnHref(pack.packId, next.id, extra) + '"><small>下一节 →</small>' + esc(next.title) + '</a>');
    }
    html.push('</nav>');

    html.push('</article></div>');

    ROOT_EL.innerHTML = html.join('');
    document.title = cur.title + ' · ' + pack.shortTitle + ' · 费曼精讲';

    var doneBtn = document.getElementById('toggle-done-btn');
    if (doneBtn) {
      doneBtn.addEventListener('click', function () {
        if (window.CnmLearn) {
          window.CnmLearn.toggleDone(pack.packId, cur.id);
        }
        renderReader(pack, params);
      });
    }
    var tocBtn = document.getElementById('mobile-toc-toggle');
    if (tocBtn) {
      tocBtn.addEventListener('click', function () {
        state.sideOpen = !state.sideOpen;
        renderReader(pack, params);
      });
    }
    var sqEl = document.getElementById('side-q');
    if (sqEl) {
      sqEl.addEventListener('input', function () {
        state.sideQuery = sqEl.value;
        renderReader(pack, params);
        var nextSq = document.getElementById('side-q');
        if (nextSq) { nextSq.focus(); nextSq.setSelectionRange(nextSq.value.length, nextSq.value.length); }
      });
    }
  }

  async function boot() {
    try {
      var params = parseParams();
      if (params.stage) state.stageFilter = params.stage;
      await ensureIndex();
      if (params.pack) {
        ROOT_EL.innerHTML = '<div class="learn-loading">正在加载精讲分册…</div>';
        var pack = await ensurePack(params.pack);
        renderReader(pack, params);
      } else {
        renderShelf();
      }
    } catch (err) {
      ROOT_EL.innerHTML = '<div class="learn-error">加载失败：' + esc(err && err.message ? err.message : String(err)) + ' <br><br><a class="reader-btn secondary" href="./">返回书架</a></div>';
    }
  }

  boot();
})();
