(function (global) {
  const cache = {
    topics: null,
    deps: null,
    standards: null,
    aliases: null,
    questions: {},
    qIndex: null,
  };

  async function fetchJson(url) {
    const res = await fetch(url);
    if (!res.ok) throw new Error('加载失败：' + url);
    return res.json();
  }

  async function loadCore() {
    if (cache.topics && cache.deps) return cache;
    const [topics, deps, standards, aliases] = await Promise.all([
      fetchJson('/data/topics.json'),
      fetchJson('/data/dependencies.json'),
      fetchJson('/data/cn-curriculum-standards.json'),
      fetchJson('/data/id-aliases.json').catch(() => ({})),
    ]);
    const byId = Object.create(null);
    for (const t of topics) {
      t.subject = KGSubjects.subjectOfTopic(t);
      byId[t.id] = t;
    }
    const prereqOf = Object.create(null);
    const dependantsOf = Object.create(null);
    for (const d of deps) {
      (prereqOf[d.topicId] || (prereqOf[d.topicId] = [])).push(d);
      (dependantsOf[d.prerequisiteId] || (dependantsOf[d.prerequisiteId] = [])).push(d);
    }
    const stdById = Object.create(null);
    const stdList = Array.isArray(standards) ? standards : (standards.items || standards.standards || []);
    for (const s of stdList) stdById[s.id] = s;

    cache.topics = topics;
    cache.deps = deps;
    cache.byId = byId;
    cache.prereqOf = prereqOf;
    cache.dependantsOf = dependantsOf;
    cache.standards = stdById;
    cache.aliases = aliases && aliases.aliases ? aliases.aliases : aliases;
    return cache;
  }

  async function loadQuestions(subjectId) {
    if (cache.questions[subjectId]) return cache.questions[subjectId];
    if (!cache.qIndex) cache.qIndex = await fetchJson('/data/questions/index.json');
    const meta = cache.qIndex.subjects[subjectId];
    if (!meta) {
      cache.questions[subjectId] = [];
      return [];
    }
    const list = await fetchJson('/data/questions/' + meta.file);
    const byTopic = Object.create(null);
    for (const q of list) {
      (byTopic[q.topicId] || (byTopic[q.topicId] = [])).push(q);
    }
    cache.questions[subjectId] = { list, byTopic };
    return cache.questions[subjectId];
  }

  function resolveAlias(id) {
    if (!id) return id;
    const map = cache.aliases || {};
    const hit = map[id];
    if (!hit) return id;
    if (Array.isArray(hit)) return hit[0];
    if (typeof hit === 'string') return hit;
    if (hit && hit[0]) return hit[0];
    return id;
  }

  function topicsForSubject(subjectId) {
    return (cache.topics || []).filter((t) => t.subject === subjectId && !t.external);
  }

  function filterTopics(subjectId, opts) {
    opts = opts || {};
    let list = topicsForSubject(subjectId);
    if (opts.stage && opts.stage !== '全部') {
      list = list.filter((t) => KGSubjects.stageOfGrade(t.grade, subjectId) === opts.stage);
    }
    if (opts.grade != null) list = list.filter((t) => Number(t.grade) === Number(opts.grade));
    if (opts.semester) list = list.filter((t) => (t.semester || '') === opts.semester || (opts.semester === '全' && (t.semester === '全' || !t.semester)));
    if (opts.domain) list = list.filter((t) => t.domain === opts.domain);
    if (opts.q) {
      const q = String(opts.q).trim().toLowerCase();
      list = list.filter((t) => t.id.toLowerCase().includes(q) || (t.name || '').toLowerCase().includes(q) || (t.chapter || '').toLowerCase().includes(q));
    }
    return list;
  }

  function statsForSubject(subjectId) {
    const topics = topicsForSubject(subjectId);
    const ids = new Set(topics.map((t) => t.id));
    let edges = 0;
    for (const d of cache.deps || []) if (ids.has(d.topicId) && ids.has(d.prerequisiteId)) edges++;
    let std = 0;
    const seen = new Set();
    for (const t of topics) {
      for (const s of t.standards || []) {
        if (!seen.has(s.id)) { seen.add(s.id); std++; }
      }
    }
    const qMeta = cache.qIndex && cache.qIndex.subjects[subjectId];
    return {
      topics: topics.length,
      edges,
      questions: qMeta ? qMeta.count : 0,
      standards: std,
    };
  }

  function localNeighborhood(topicId, upLayers, downLayers) {
    upLayers = upLayers == null ? 2 : upLayers;
    downLayers = downLayers == null ? 1 : downLayers;
    const nodes = new Set([topicId]);
    const edges = [];
    let frontier = [topicId];
    if (upLayers === Infinity || upLayers > 50) {
      const stack = [topicId];
      const seen = new Set([topicId]);
      while (stack.length) {
        const id = stack.pop();
        for (const d of cache.prereqOf[id] || []) {
          edges.push(d);
          nodes.add(d.prerequisiteId);
          if (!seen.has(d.prerequisiteId)) {
            seen.add(d.prerequisiteId);
            stack.push(d.prerequisiteId);
          }
        }
      }
    } else {
      for (let layer = 0; layer < upLayers; layer++) {
        const next = [];
        for (const id of frontier) {
          for (const d of cache.prereqOf[id] || []) {
            edges.push(d);
            nodes.add(d.prerequisiteId);
            next.push(d.prerequisiteId);
          }
        }
        frontier = next;
      }
    }
    frontier = [topicId];
    for (let layer = 0; layer < downLayers; layer++) {
      const next = [];
      for (const id of frontier) {
        for (const d of cache.dependantsOf[id] || []) {
          edges.push(d);
          nodes.add(d.topicId);
          next.push(d.topicId);
        }
      }
      frontier = next;
    }
    const uniq = [];
    const seenE = new Set();
    for (const e of edges) {
      const k = e.prerequisiteId + '->' + e.topicId + ':' + e.strength;
      if (seenE.has(k)) continue;
      seenE.add(k);
      uniq.push(e);
    }
    return {
      nodeIds: [...nodes],
      edges: uniq,
      topics: [...nodes].map((id) => cache.byId[id]).filter(Boolean),
    };
  }

  global.KGData = {
    loadCore, loadQuestions, resolveAlias, topicsForSubject, filterTopics,
    statsForSubject, localNeighborhood, cache,
  };
})(window);
