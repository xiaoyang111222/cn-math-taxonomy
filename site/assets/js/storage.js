(function (global) {
  const CHILDREN_KEY = 'kg.children.v1';
  const CURRENT_CHILD_KEY = 'kg.currentChild.v1';
  const WRONGBOOK_KEY = 'kg.wrongbook.v1';
  const SETTINGS_KEY = 'kg.settings.v1';

  function read(key, fallback) {
    try {
      const raw = localStorage.getItem(key);
      if (raw == null) return fallback;
      return JSON.parse(raw);
    } catch (_) {
      return fallback;
    }
  }

  function write(key, value) {
    localStorage.setItem(key, JSON.stringify(value));
  }

  function getChildren() {
    return read(CHILDREN_KEY, []);
  }

  function saveChildren(list) {
    write(CHILDREN_KEY, list);
  }

  function getCurrentChildId() {
    return localStorage.getItem(CURRENT_CHILD_KEY) || null;
  }

  function setCurrentChildId(id) {
    if (id) localStorage.setItem(CURRENT_CHILD_KEY, id);
    else localStorage.removeItem(CURRENT_CHILD_KEY);
  }

  function getSession(subjectId) {
    const conf = KGSubjects.SUBJECTS[subjectId] || KGSubjects.SUBJECTS.math;
    return read(conf.sessionKey, null);
  }

  function setSession(subjectId, session) {
    const conf = KGSubjects.SUBJECTS[subjectId] || KGSubjects.SUBJECTS.math;
    if (session == null) localStorage.removeItem(conf.sessionKey);
    else write(conf.sessionKey, session);
  }

  function getWrongbook() {
    return read(WRONGBOOK_KEY, []);
  }

  function addWrongItems(items) {
    const childId = getCurrentChildId();
    const all = getWrongbook();
    const now = Date.now();
    for (const it of items) {
      all.unshift({
        ...it,
        childId: childId || null,
        at: now,
      });
    }
    write(WRONGBOOK_KEY, all.slice(0, 500));
  }

  function clearWrongbook(childId) {
    if (!childId) {
      write(WRONGBOOK_KEY, []);
      return;
    }
    write(WRONGBOOK_KEY, getWrongbook().filter((x) => x.childId !== childId));
  }

  function getSettings() {
    return read(SETTINGS_KEY, { questionsPerTopic: 2 });
  }

  function setSettings(s) {
    write(SETTINGS_KEY, Object.assign(getSettings(), s));
  }

  global.KGStorage = {
    getChildren, saveChildren, getCurrentChildId, setCurrentChildId,
    getSession, setSession, getWrongbook, addWrongItems, clearWrongbook,
    getSettings, setSettings, read, write,
  };
})(window);
