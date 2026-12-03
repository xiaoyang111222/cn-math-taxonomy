/* 知识点 -> 费曼精讲软联动查询器：按需异步加载 data/tutorial-map.json，零阻塞主流程。window.CnmTutorials。 */
(function (root) {
  'use strict';

  var mapData = null;
  var loading = null;
  var listeners = [];

  function resolveBase() {
    var path = (typeof location !== 'undefined' && location.pathname) ? location.pathname : '/';
    if (/\/(?:explore|diagnose|children|learn)\//.test(path)) return '../';
    return './';
  }

  function load() {
    if (mapData) return Promise.resolve(mapData);
    if (loading) return loading;
    var url = resolveBase() + 'data/tutorial-map.json';
    loading = fetch(url)
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (data) {
        if (data && typeof data === 'object') {
          mapData = data;
          listeners.slice().forEach(function (fn) {
            try { fn(mapData); } catch (e) { /* ignore */ }
          });
          listeners = [];
        }
        return mapData;
      })
      .catch(function () { return null; });
    return loading;
  }

  function forTopic(topicId) {
    if (!mapData || !mapData.byTopic) return [];
    return mapData.byTopic[String(topicId || '')] || [];
  }

  function booksForSubject(subject) {
    if (!mapData || !mapData.booksBySubject) return [];
    return mapData.booksBySubject[String(subject || 'math')] || [];
  }

  function href(pack, lessonId, fromTopic, from) {
    var base = resolveBase() + 'learn/';
    var q = '?pack=' + encodeURIComponent(pack || '');
    if (lessonId) q += '&lesson=' + encodeURIComponent(lessonId);
    if (fromTopic) q += '&fromTopic=' + encodeURIComponent(fromTopic);
    if (from) q += '&from=' + encodeURIComponent(from);
    return base + q;
  }

  function ready(cb) {
    if (typeof cb !== 'function') return;
    if (mapData) { cb(mapData); return; }
    listeners.push(cb);
    load();
  }

  var api = {
    load: load,
    ready: ready,
    forTopic: forTopic,
    booksForSubject: booksForSubject,
    href: href
  };

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = api;
  }
  if (root) {
    root.CnmTutorials = api;
    if (typeof fetch === 'function') load();
  }
})(typeof window !== 'undefined' ? window : globalThis);
