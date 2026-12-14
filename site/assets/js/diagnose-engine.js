(function (global) {
  function normalizeAnswer(s) {
    return String(s == null ? '' : s).trim().replace(/\s+/g, '').toLowerCase();
  }

  function checkAnswer(question, userAnswer) {
    const ua = normalizeAnswer(userAnswer);
    if (!ua) return false;
    if (question.type === 'choice') {
      return normalizeAnswer(question.answer) === ua || normalizeAnswer((question.choices || []).find((c) => c.key === question.answer)?.text) === ua;
    }
    const ans = normalizeAnswer(question.answer);
    if (ua === ans) return true;
    // numeric soft match
    const n1 = Number(ua); const n2 = Number(ans);
    if (!Number.isNaN(n1) && !Number.isNaN(n2) && Math.abs(n1 - n2) < 1e-6) return true;
    return false;
  }

  function pickQuestions(byTopic, topicId, n) {
    const list = (byTopic[topicId] || []).slice();
    if (!list.length) return [];
    // prefer basic/standard
    list.sort((a, b) => {
      const rank = { basic: 0, standard: 1, challenge: 2, advanced: 3 };
      return (rank[a.difficulty] || 9) - (rank[b.difficulty] || 9);
    });
    return list.slice(0, Math.max(1, n || 2));
  }

  function hardPrereqs(topicId) {
    return (KGData.cache.prereqOf[topicId] || [])
      .filter((d) => (d.strength || 'hard') === 'hard')
      .map((d) => d.prerequisiteId);
  }

  function createSession({ subjectId, roots, label, demo }) {
    const settings = KGStorage.getSettings();
    return {
      v: 2,
      subjectId,
      label: label || '',
      roots: roots.slice(),
      queue: roots.slice(),
      tested: {},
      status: {}, // mastered | unstable | weak | skipped
      answers: [],
      wrong: [],
      current: null,
      demo: !!demo,
      questionsPerTopic: settings.questionsPerTopic || 2,
      startedAt: Date.now(),
    };
  }

  async function ensureQuestions(session) {
    return KGData.loadQuestions(session.subjectId);
  }

  function nextQuestion(session, qpack) {
    while (session.queue.length) {
      const topicId = session.queue[0];
      const tested = session.tested[topicId] || { ok: 0, bad: 0, asked: 0, qids: [] };
      const need = session.questionsPerTopic;
      if (tested.asked >= need || session.status[topicId]) {
        session.queue.shift();
        continue;
      }
      const qs = pickQuestions(qpack.byTopic, topicId, need + 2).filter((q) => !tested.qids.includes(q.id));
      if (!qs.length) {
        // no questions — mark skipped and expand prereqs lightly
        session.status[topicId] = 'skipped';
        session.queue.shift();
        continue;
      }
      const q = qs[0];
      session.current = { topicId, questionId: q.id };
      return q;
    }
    session.current = null;
    return null;
  }

  function applyAnswer(session, question, userAnswer, correct) {
    const topicId = question.topicId;
    const tested = session.tested[topicId] || { ok: 0, bad: 0, asked: 0, qids: [] };
    tested.asked += 1;
    tested.qids.push(question.id);
    if (correct) tested.ok += 1;
    else {
      tested.bad += 1;
      session.wrong.push({
        topicId,
        questionId: question.id,
        prompt: question.prompt,
        answer: question.answer,
        userAnswer,
        explanation: question.explanation || '',
        subjectId: session.subjectId,
      });
    }
    session.tested[topicId] = tested;
    session.answers.push({
      topicId, questionId: question.id, userAnswer, correct, at: Date.now(),
    });

    const need = session.questionsPerTopic;
    if (tested.asked >= need || (!correct && tested.bad >= 1 && need <= 2)) {
      let status;
      if (tested.bad === 0 && tested.ok > 0) status = 'mastered';
      else if (tested.ok > 0 && tested.bad > 0) status = 'unstable';
      else status = 'weak';
      session.status[topicId] = status;
      session.queue.shift();
      if (status === 'weak' || status === 'unstable') {
        for (const p of hardPrereqs(topicId)) {
          if (!session.status[p] && !session.queue.includes(p) && KGData.cache.byId[p]) {
            session.queue.push(p);
          }
        }
      }
    }
  }

  function summarize(session) {
    const mastered = []; const unstable = []; const weak = []; const skipped = [];
    for (const [id, st] of Object.entries(session.status)) {
      if (st === 'mastered') mastered.push(id);
      else if (st === 'unstable') unstable.push(id);
      else if (st === 'weak') weak.push(id);
      else skipped.push(id);
    }
    // roots of weakness: weak topics with no weak/unstable prereq also weak
    const weakSet = new Set(weak.concat(unstable));
    const rootCauses = weak.filter((id) => {
      const pre = hardPrereqs(id);
      return pre.every((p) => !weakSet.has(p));
    });
    return { mastered, unstable, weak, skipped, rootCauses };
  }

  function learningPath(session, summary) {
    const focus = summary.rootCauses.concat(summary.weak).slice(0, 12);
    const ids = new Set(focus);
    for (const id of focus) {
      for (const p of hardPrereqs(id)) ids.add(p);
    }
    return [...ids].map((id) => KGData.cache.byId[id]).filter(Boolean);
  }

  global.KGDiagnose = {
    normalizeAnswer, checkAnswer, pickQuestions, createSession,
    ensureQuestions, nextQuestion, applyAnswer, summarize, learningPath, hardPrereqs,
  };
})(window);
