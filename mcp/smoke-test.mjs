#!/usr/bin/env node
// 冒烟测试：拉起 server.mjs，走 MCP stdio 协议依次调用三个工具并断言，
// 并覆盖协议防崩（null/非法 JSON/数组输入）、搜索大小写与模糊匹配、
// include_answers 非布尔不泄答案、未知工具 -32602、协议版本不盲目回显等。
import { spawn } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const child = spawn(process.execPath, [path.join(HERE, 'server.mjs')], { stdio: ['pipe', 'pipe', 'inherit'] });

let finished = false;
const waiters = []; // {pred, resolve, reject, label, timer}
function waitFor(pred, label) {
  return new Promise((resolve, reject) => {
    const w = { pred, resolve, reject, label };
    w.timer = setTimeout(() => {
      const i = waiters.indexOf(w);
      if (i >= 0) waiters.splice(i, 1);
      reject(new Error(`超时等待响应：${label}`));
    }, 10000);
    waiters.push(w);
  });
}
function failAll(err) {
  while (waiters.length) {
    const w = waiters.shift();
    clearTimeout(w.timer);
    w.reject(err);
  }
}
// 整体超时：服务挂起时失败退出，而不是永久等待。
const overallTimer = setTimeout(() => {
  console.error('FAIL: 冒烟测试整体超时');
  child.kill();
  process.exit(1);
}, 30000);
child.on('error', (err) => failAll(err));
child.on('exit', (code, signal) => {
  if (!finished) failAll(new Error(`server 提前退出（code=${code} signal=${signal}）`));
});
child.stdin.on('error', () => { /* 子进程退出由 exit 处理 */ });

let buf = '';
child.stdout.setEncoding('utf8');
child.stdout.on('data', (chunk) => {
  buf += chunk;
  let i;
  while ((i = buf.indexOf('\n')) >= 0) {
    const line = buf.slice(0, i); buf = buf.slice(i + 1);
    if (!line.trim()) continue;
    const msg = JSON.parse(line);
    const idx = waiters.findIndex((w) => w.pred(msg));
    if (idx >= 0) {
      const [w] = waiters.splice(idx, 1);
      clearTimeout(w.timer);
      w.resolve(msg);
    }
  }
});
let nextId = 1;
function call(method, params) {
  const id = nextId++;
  const p = waitFor((msg) => msg.id === id, `${method} id=${id}`);
  child.stdin.write(JSON.stringify({ jsonrpc: '2.0', id, method, params }) + '\n');
  return p;
}
function raw(line, label) {
  const p = waitFor((msg) => msg.id === null, label);
  child.stdin.write(line + '\n');
  return p;
}
function notify(method) {
  child.stdin.write(JSON.stringify({ jsonrpc: '2.0', method }) + '\n');
}
function assert(cond, label) {
  if (!cond) { console.error('FAIL:', label); child.kill(); process.exit(1); }
  console.log('ok -', label);
}
const toolText = (res) => JSON.parse(res.result.content[0].text);
const toolCall = (name, args) => call('tools/call', { name, arguments: args });

try {
  const init = await call('initialize', { protocolVersion: '2024-11-05', capabilities: {}, clientInfo: { name: 'smoke', version: '0' } });
  assert(init.result.serverInfo.name === 'cn-math-taxonomy', 'initialize 返回 serverInfo');
  assert(init.result.protocolVersion === '2024-11-05', 'initialize 回显受支持的协议版本');
  notify('notifications/initialized');

  const list = await call('tools/list');
  const names = list.result.tools.map((t) => t.name);
  assert(JSON.stringify(names) === JSON.stringify(['search_topics', 'get_topic', 'get_questions']), `tools/list 三工具：${names.join(', ')}`);

  const search = toolText(await toolCall('search_topics', { query: '分数', subject: '数学', limit: 5 }));
  assert(search.total_matched > 0 && search.results.length > 0, `search_topics「分数」命中 ${search.total_matched} 条`);
  console.log('  首条：', search.results[0].id, search.results[0].name);

  const fuzzy = toolText(await toolCall('search_topics', { query: '分数加减法', limit: 5 }));
  assert(fuzzy.total_matched > 0, `search_topics「分数加减法」模糊命中 ${fuzzy.total_matched} 条`);

  const upper = toolText(await toolCall('search_topics', { query: 'AI', limit: 1 }));
  const lower = toolText(await toolCall('search_topics', { query: 'ai', limit: 1 }));
  assert(upper.total_matched === lower.total_matched,
    `search_topics 大小写不敏感：「AI」与「ai」均命中 ${upper.total_matched} 条`);

  const firstId = search.results[0].id;
  const topic = toolText(await toolCall('get_topic', { id: firstId }));
  assert(topic.id === firstId && Array.isArray(topic.prerequisites) && Array.isArray(topic.next_topics),
    `get_topic ${firstId}：先修 ${topic.prerequisites.length} 个，后继 ${topic.next_topics.length} 个`);

  const qs = toolText(await toolCall('get_questions', { topic_id: firstId, limit: 2 }));
  assert(qs.total > 0 && qs.questions.length > 0 && 'answer' in qs.questions[0],
    `get_questions ${firstId}：共 ${qs.total} 题，取 ${qs.questions.length} 题带答案`);

  const noAns = toolText(await toolCall('get_questions', { topic_id: firstId, limit: 1, include_answers: false }));
  assert(!('answer' in noAns.questions[0]) && !('explanation' in noAns.questions[0]),
    'get_questions include_answers=false 不带答案与解析');

  const strFalse = toolText(await toolCall('get_questions', { topic_id: firstId, limit: 2, include_answers: 'false' }));
  assert(strFalse.questions.every((q) => !('answer' in q) && !('explanation' in q)),
    'get_questions include_answers="false"（字符串）不泄答案与解析');

  const bad = await toolCall('get_topic', { id: 'nope_404' });
  assert(bad.result.isError === true, 'get_topic 不存在的 id 返回 isError');

  const unknown = await toolCall('unknown_tool', {});
  assert(unknown.error && unknown.error.code === -32602, '未知工具回 JSON-RPC -32602');

  const noParams = await call('tools/call', null);
  assert(noParams.error && noParams.error.code === -32602, 'tools/call params=null 回 JSON-RPC -32602');

  const future = await call('initialize', { protocolVersion: '2099-99-99', capabilities: {}, clientInfo: { name: 'smoke', version: '0' } });
  assert(future.result.protocolVersion === '2025-03-26', 'initialize 不盲目回显未知协议版本，回自身最新 2025-03-26');

  const ping = await call('ping');
  assert(ping.result && Object.keys(ping.result).length === 0, 'ping 正常');

  const nullRes = await raw('null', 'null 输入');
  assert(nullRes.error && nullRes.error.code === -32600, 'null 输入回 -32600');
  const pingAfterNull = await call('ping');
  assert(pingAfterNull.result !== undefined, 'null 输入后进程存活，ping 正常');

  const badJson = await raw('{bad json', '非法 JSON 输入');
  assert(badJson.error && badJson.error.code === -32700, '非法 JSON 回 -32700');

  const arrRes = await raw('[]', '数组输入');
  assert(arrRes.error && arrRes.error.code === -32600, '数组输入回 -32600');

  const scalarRes = await raw('123', '标量输入');
  assert(scalarRes.error && scalarRes.error.code === -32600, '标量输入回 -32600');

  const finalPing = await call('ping');
  assert(finalPing.result !== undefined, '异常输入后进程仍存活，ping 正常');
} catch (e) {
  console.error('FAIL:', e.message || e);
  child.kill();
  process.exit(1);
}

finished = true;
clearTimeout(overallTimer);
child.kill();
console.log('SMOKE TEST PASSED');
