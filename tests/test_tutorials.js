#!/usr/bin/env node
/* 费曼精讲独立板块与软联动测试 */
'use strict';
const assert = require('assert');
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');

// Mock localStorage for learn-progress.js
const mem = {};
global.localStorage = {
  getItem: (k) => (Object.prototype.hasOwnProperty.call(mem, k) ? mem[k] : null),
  setItem: (k, v) => { mem[k] = String(v); },
  removeItem: (k) => { delete mem[k]; }
};

const Learn = require(path.join(ROOT, 'assets/learn-progress.js'));

let passed = 0;
function test(name, fn) {
  fn();
  passed++;
  console.log('  ok   ' + name);
}

test('CnmLearn 初始状态为空且可记录完成进度', () => {
  assert.equal(Learn.totalDone(), 0);
  assert.equal(Learn.isDone('junior/math', 'j01_1_1'), false);
  assert.equal(Learn.toggleDone('junior/math', 'j01_1_1'), true);
  assert.equal(Learn.isDone('junior/math', 'j01_1_1'), true);
  assert.equal(Learn.countDoneInPack('junior/math'), 1);
  assert.equal(Learn.totalDone(), 1);
  assert.equal(Learn.toggleDone('junior/math', 'j01_1_1'), false);
  assert.equal(Learn.totalDone(), 0);
});

test('CnmLearn 记录最近阅读位置', () => {
  Learn.noteLast('advanced/elec_control', 'ec01_1_1', '水路类比第一课');
  const last = Learn.getLast();
  assert.ok(last);
  assert.equal(last.pack, 'advanced/elec_control');
  assert.equal(last.lesson, 'ec01_1_1');
  assert.equal(last.title, '水路类比第一课');
});

test('tutorial-index.json 包含全部 3 个学段与 21 册精讲', () => {
  const idx = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/tutorial-index.json'), 'utf8'));
  assert.equal(idx.totalBooks, 21);
  assert.ok(idx.totalLessons >= 3200);
  const stages = new Set(idx.stages.map((s) => s.id));
  assert.ok(stages.has('junior') && stages.has('senior') && stages.has('advanced'));
  const packIds = new Set(idx.books.map((b) => b.packId));
  assert.ok(packIds.has('advanced/prob_stats_causal'));
  assert.ok(packIds.has('advanced/elec_control'));
});

test('tutorial-map.json 存在且关联到真实知识点', () => {
  const tmap = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/tutorial-map.json'), 'utf8'));
  assert.ok(tmap.mappedTopics >= 400);
  const sampleTid = Object.keys(tmap.byTopic)[0];
  assert.ok(sampleTid && tmap.byTopic[sampleTid].length > 0);
});

test('核心页面导航均包含精讲独立板块入口', () => {
  for (const rel of ['index.html', 'explore/index.html', 'diagnose/index.html', 'children/index.html', 'learn/index.html']) {
    const html = fs.readFileSync(path.join(ROOT, rel), 'utf8');
    assert.match(html, /精讲/, rel + ' 缺少精讲入口');
  }
});

console.log('\n' + passed + ' passed');
