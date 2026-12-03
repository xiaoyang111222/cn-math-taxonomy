/* 费曼精讲本地学习进度：独立存储键 cnmLearn.local.v1，零侵入既有盲区与档案结构。window.CnmLearn。 */
(function (root) {
  'use strict';
  var KEY = 'cnmLearn.local.v1';

  function storage() {
    try {
      return typeof localStorage !== 'undefined' ? localStorage : null;
    } catch (e) {
      return null;
    }
  }

  function readStore() {
    var st = storage();
    if (!st) return { v: 1, done: {}, last: null };
    try {
      var raw = JSON.parse(st.getItem(KEY));
      if (!raw || typeof raw !== 'object' || raw.v !== 1 || !raw.done || typeof raw.done !== 'object') {
        return { v: 1, done: {}, last: null };
      }
      return raw;
    } catch (e) {
      return { v: 1, done: {}, last: null };
    }
  }

  function writeStore(obj) {
    var st = storage();
    if (!st) return false;
    try {
      st.setItem(KEY, JSON.stringify(obj));
      return true;
    } catch (e) {
      return false;
    }
  }

  function lessonKey(packId, lessonId) {
    return String(packId || '') + '::' + String(lessonId || '');
  }

  function isDone(packId, lessonId) {
    var s = readStore();
    return !!s.done[lessonKey(packId, lessonId)];
  }

  function setDone(packId, lessonId, flag) {
    var s = readStore();
    var k = lessonKey(packId, lessonId);
    if (flag) {
      s.done[k] = new Date().toISOString();
    } else {
      delete s.done[k];
    }
    return writeStore(s);
  }

  function toggleDone(packId, lessonId) {
    var next = !isDone(packId, lessonId);
    setDone(packId, lessonId, next);
    return next;
  }

  function noteLast(packId, lessonId, title) {
    var s = readStore();
    s.last = {
      pack: String(packId || ''),
      lesson: String(lessonId || ''),
      title: String(title || ''),
      at: new Date().toISOString()
    };
    return writeStore(s);
  }

  function getLast() {
    return readStore().last || null;
  }

  function countDoneInPack(packId) {
    var s = readStore();
    var prefix = String(packId || '') + '::';
    var n = 0;
    Object.keys(s.done).forEach(function (k) {
      if (k.indexOf(prefix) === 0) n++;
    });
    return n;
  }

  function totalDone() {
    return Object.keys(readStore().done).length;
  }

  var api = {
    KEY: KEY,
    lessonKey: lessonKey,
    isDone: isDone,
    setDone: setDone,
    toggleDone: toggleDone,
    noteLast: noteLast,
    getLast: getLast,
    countDoneInPack: countDoneInPack,
    totalDone: totalDone
  };

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = api;
  }
  if (root) {
    root.CnmLearn = api;
  }
})(typeof window !== 'undefined' ? window : globalThis);
