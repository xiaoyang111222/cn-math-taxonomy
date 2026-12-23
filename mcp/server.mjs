#!/usr/bin/env node
// cn-math-taxonomy MCP server（最小版，零依赖，stdio 传输）
// 三个只读工具：search_topics / get_topic / get_questions
// 数据默认读本文件上级目录的 data/，可用环境变量 CN_MATH_DATA_DIR 覆盖。
// 只暴露可公开数据层：题库按白名单文件加载，绝不扫盘摄入额外 .json。
import fs from 'node:fs';
import path from 'node:path';
import readline from 'node:readline';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const DATA_DIR = process.env.CN_MATH_DATA_DIR || path.join(HERE, '..', 'data');

const SUBJECTS = {
  math: '数学', chinese: '语文', english: '英语', science: '科学',
  physics: '物理', chemistry: '化学', biology: '生物', history: '历史',
  geography: '地理', morality: '道德与法治', politics: '思想政治',
  ai_literacy: '人工智能素养', coding: '编程',
};
const PREFIX_SUBJECT = {
  cnm: 'math', cnc: 'chinese', cne: 'english', cns: 'science', cnp: 'physics',
  cnk: 'chemistry', cnb: 'biology', cnh: 'history', cng: 'geography',
  cnd: 'morality', cnz: 'politics', cna: 'ai_literacy', cnpr: 'coding',
};
// 课标/教材常用别名 -> 学科 key
const SUBJECT_ALIASES = {
  '生物学': 'biology', '道法': 'morality', '政治': 'politics',
  '思想品德': 'morality', '品德与社会': 'morality',
  '信息技术': 'coding', '信息科技': 'coding', '人工智能': 'ai_literacy',
  'ai-literacy': 'ai_literacy', 'maths': 'math',
};
const SUBJECT_LIST = Object.entries(SUBJECTS).map(([k, v]) => `${k}（${v}）`).join('、');
const SUPPORTED_PROTOCOL_VERSIONS = ['2025-03-26', '2024-11-05'];
const ANNOTATIONS = {
  readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false,
};

// 客户端提前关闭 stdout 时安静退出，不抛未捕获 EPIPE 崩溃。
process.stdout.on('error', (err) => { if (err.code === 'EPIPE') process.exit(0); });

function readJson(p) { return JSON.parse(fs.readFileSync(p, 'utf8')); }

let topics;
let dependencies;
try {
  topics = readJson(path.join(DATA_DIR, 'topics.json'));
  dependencies = readJson(path.join(DATA_DIR, 'dependencies.json'));
  if (!Array.isArray(topics) || !Array.isArray(dependencies)) {
    throw new Error('topics.json / dependencies.json 应为数组');
  }
} catch (e) {
  console.error(`错误：无法读取数据目录 ${DATA_DIR}（需要其中的 topics.json 与 dependencies.json）。`);
  console.error('请确认已完整克隆仓库，或用环境变量 CN_MATH_DATA_DIR 指向 data/ 目录。');
  console.error(`原始错误：${e.message || e}`);
  process.exit(1);
}

const topicById = new Map();
for (const t of topics) {
  if (!t.subject) {
    const prefix = (t.id.match(/^[a-z]+/) || [''])[0];
    t.subject = PREFIX_SUBJECT[prefix] || null;
  }
  topicById.set(t.id, t);
}
const prereqOf = new Map(); // topicId -> [{id, strength, reason}]
const nextOf = new Map();   // prerequisiteId -> [{id, strength}]
for (const d of dependencies) {
  if (!prereqOf.has(d.topicId)) prereqOf.set(d.topicId, []);
  prereqOf.get(d.topicId).push({ id: d.prerequisiteId, strength: d.strength, reason: d.reason || null });
  if (!nextOf.has(d.prerequisiteId)) nextOf.set(d.prerequisiteId, []);
  nextOf.get(d.prerequisiteId).push({ id: d.topicId, strength: d.strength });
}

// 搜索索引：字段预先小写化（大小写不敏感），名称预拆字符二元组供模糊匹配。
function bigrams(s) {
  const set = new Set();
  for (let i = 0; i + 1 < s.length; i++) set.add(s.slice(i, i + 2));
  return set;
}
const searchIndex = topics.map((t) => {
  const name = String(t.name || '').toLowerCase();
  return {
    t, name, nameBigrams: bigrams(name),
    chapter: String(t.chapter || '').toLowerCase(),
    domain: String(t.domain || '').toLowerCase(),
    description: String(t.description || '').toLowerCase(),
  };
});

// 题库白名单：优先读 questions/index.json 的 subjects.*.file 清单；
// index 缺失/不可用时回退固定 13 学科文件名。绝不扫盘摄入额外 .json，
// 避免误放进 questions/ 的草稿或不可公开数据被静默载入暴露。
function questionFiles(qdir) {
  try {
    const index = readJson(path.join(qdir, 'index.json'));
    const subjects = index && index.subjects;
    let entries = [];
    if (Array.isArray(subjects)) entries = subjects;
    else if (subjects && typeof subjects === 'object') entries = Object.values(subjects);
    const files = [];
    for (const e of entries) {
      const f = e && typeof e === 'object' ? e.file : (typeof e === 'string' ? e : null);
      if (typeof f !== 'string' || !f.trim()) continue;
      const base = path.basename(f.trim()); // 防路径穿越，只取文件名
      if (base.endsWith('.json') && base !== 'index.json' && !files.includes(base)) files.push(base);
    }
    if (files.length) return files;
  } catch { /* index 不可用，走固定白名单 */ }
  return Object.keys(SUBJECTS).map((s) => `${s}.json`);
}

let questionsByTopic = null;
function loadQuestions() {
  if (questionsByTopic) return questionsByTopic;
  // 先写局部 Map，全部成功后才赋给模块变量；失败抛错且不污染缓存，后续调用可重试。
  const map = new Map();
  const qdir = path.join(DATA_DIR, 'questions');
  for (const file of questionFiles(qdir)) {
    const raw = readJson(path.join(qdir, file));
    const list = Array.isArray(raw) ? raw : raw && raw.questions;
    if (!Array.isArray(list)) throw new Error(`题库文件格式异常：questions/${file}`);
    for (const q of list) {
      if (!map.has(q.topicId)) map.set(q.topicId, []);
      map.get(q.topicId).push(q);
    }
  }
  questionsByTopic = map;
  return questionsByTopic;
}

function brief(t) {
  return {
    id: t.id, name: t.name, subject: t.subject,
    subject_name: SUBJECTS[t.subject] || t.subject,
    grade: t.grade, semester: t.semester, chapter: t.chapter, domain: t.domain,
  };
}

function normalizeSubject(s) {
  if (s === undefined || s === null) return null;
  if (typeof s !== 'string') throw new Error(`subject 须为字符串，合法学科：${SUBJECT_LIST}`);
  const key = s.trim().toLowerCase();
  if (!key) return null;
  if (Object.hasOwn(SUBJECTS, key)) return key;
  for (const [k, v] of Object.entries(SUBJECTS)) if (v === s.trim()) return k;
  if (Object.hasOwn(SUBJECT_ALIASES, key)) return SUBJECT_ALIASES[key];
  throw new Error(`未知学科：${s}（合法学科：${SUBJECT_LIST}，或中文名如「数学」「生物学」）`);
}

function normalizeGrade(grade) {
  if (grade === undefined || grade === null) return null;
  let n;
  if (typeof grade === 'number') n = grade;
  else if (typeof grade === 'string' && /^\d+$/.test(grade.trim())) n = Number(grade.trim());
  else throw new Error('grade 须为 1-16 的整数（13-16 为高中必修/选择性必修册次口径）');
  if (!Number.isInteger(n) || n < 1 || n > 16) {
    throw new Error('grade 须为 1-16 的整数（13-16 为高中必修/选择性必修册次口径）');
  }
  return n;
}

// limit 非有限数字/<=0/布尔时回退默认值；大数截到上限（用 Number 而非 parseInt，1e21 不会变 1）。
function normalizeLimit(limit, def, max) {
  if (limit === undefined || limit === null || typeof limit === 'boolean') return def;
  const n = Number(limit);
  if (!Number.isFinite(n) || n <= 0) return def;
  return Math.min(Math.max(Math.floor(n), 1), max);
}

function searchTopics({ query, subject, grade, limit }) {
  if (typeof query !== 'string' || !query.trim()) throw new Error('query 须为非空字符串');
  const q = query.trim().toLowerCase();
  const subj = normalizeSubject(subject);
  const g = normalizeGrade(grade);
  const lim = normalizeLimit(limit, 10, 50);
  const terms = q.split(/\s+/).filter(Boolean);
  const qBigrams = terms.length === 1 ? bigrams(q) : null;
  const scored = [];
  for (const e of searchIndex) {
    const t = e.t;
    if (subj && t.subject !== subj) continue;
    if (g !== null && t.grade !== g) continue;
    let score = 0;
    if (terms.length > 1) {
      // 多词（空格拆分）：全部词都命中才计分，避免无关结果混入。
      let allHit = true;
      for (const term of terms) {
        let s = 0;
        if (e.name === term) s += 40;
        else if (e.name.includes(term)) s += 25;
        if (e.chapter.includes(term)) s += 10;
        if (e.domain.includes(term)) s += 8;
        if (e.description.includes(term)) s += 5;
        if (s === 0) { allHit = false; break; }
        score += s;
      }
      if (!allHit) continue;
    } else {
      if (e.name === q) score += 100;
      else if (e.name.includes(q)) score += 50;
      if (e.chapter.includes(q)) score += 20;
      if (e.domain.includes(q)) score += 15;
      if (e.description.includes(q)) score += 10;
      if (!e.name.includes(q) && q.length >= 3) {
        // 无空格长词模糊匹配：字符二元组覆盖率计分，使「分数加减法」能命中
        // 「同分母分数的加减法」。阈值：至少命中 2 个二元组且覆盖率 >= 0.5，
        // 避免单个常见二元组（如「分数」）让无关知识点乱命中。
        let matched = 0;
        for (const bg of qBigrams) if (e.nameBigrams.has(bg)) matched++;
        const coverage = qBigrams.size ? matched / qBigrams.size : 0;
        if (matched >= 2 && coverage >= 0.5) score += Math.round(30 * coverage);
      }
    }
    if (score > 0) scored.push({ score, t });
  }
  scored.sort((a, b) => b.score - a.score || a.t.grade - b.t.grade || a.t.id.localeCompare(b.t.id));
  return {
    query: query.trim(), total_matched: scored.length,
    results: scored.slice(0, lim).map(({ t }) => ({ ...brief(t), description: t.description })),
  };
}

function getTopic({ id }) {
  const t = topicById.get(String(id || '').trim());
  if (!t) throw new Error(`知识点不存在：${id}（先用 search_topics 查 id）`);
  const link = (x) => {
    const o = topicById.get(x.id);
    return o ? { ...brief(o), strength: x.strength, ...(x.reason ? { reason: x.reason } : {}) }
             : { id: x.id, strength: x.strength };
  };
  return {
    ...brief(t),
    type: t.type, description: t.description,
    mastery_criteria: t.mastery_criteria || [],
    diagnostic_question: t.diagnostic_question || null,
    standards: t.standards || [],
    prerequisites: (prereqOf.get(t.id) || []).map(link),
    next_topics: (nextOf.get(t.id) || []).map(link),
  };
}

function getQuestions({ topic_id, limit, include_answers }) {
  const t = topicById.get(String(topic_id || '').trim());
  if (!t) throw new Error(`知识点不存在：${topic_id}（先用 search_topics 查 id）`);
  const lim = normalizeLimit(limit, 4, 20);
  // 只有布尔 true（或未传、走默认 true）才带答案；"false" 等非布尔值一律按 false 处理，防泄题。
  const withAnswers = include_answers === undefined ? true : include_answers === true;
  const all = loadQuestions().get(t.id) || [];
  return {
    topic: brief(t), total: all.length,
    questions: all.slice(0, lim).map((q) => {
      const choices = Array.isArray(q.choices) ? q.choices : null;
      // hideChoiceText 题原前端只显示形状图、隐藏选项文字；纯文本透出文字会透底，
      // 故保留 key、text 置占位，并补标 hide_choice_text: true 供客户端跳过/慎用。
      const hideChoiceText = q.hideChoiceText === true;
      const out = {
        id: q.id, type: q.type, difficulty: q.difficulty, prompt: q.prompt,
        ...(choices ? {
          choices: choices.map((c) => ({ key: c.key, text: hideChoiceText ? '[图片选项]' : c.text })),
        } : {}),
        has_figure: Boolean(q.figure || (choices && choices.some((c) => c && c.figure))),
        ...(hideChoiceText ? { hide_choice_text: true } : {}),
      };
      if (withAnswers) { out.answer = q.answer; out.explanation = q.explanation; }
      return out;
    }),
  };
}

const TOOLS = [
  {
    name: 'search_topics',
    description: '按关键词搜索中小学知识点（13 学科、4,422 个知识点）。大小写不敏感，支持空格分词与中文长词模糊匹配（如「分数加减法」）。返回知识点 id、名称、学科、年级、章节与简介。查到 id 后可用 get_topic 看详情与先修关系，用 get_questions 取题。',
    inputSchema: {
      type: 'object',
      properties: {
        query: { type: 'string', description: '关键词，如「分数加减法」「光合作用」；多词可用空格分隔' },
        subject: { type: 'string', description: '可选学科过滤：math/chinese/english/science/physics/chemistry/biology/history/geography/morality/politics/ai_literacy/coding，或中文名如「数学」「生物学」；未知学科会报错' },
        grade: { type: 'integer', description: '可选年级过滤，1-16 的整数；13-16 为高中必修/选择性必修册次口径（不是实际年级）' },
        limit: { type: 'integer', description: '返回条数上限，默认 10，最大 50；非法值回退默认' },
      },
      required: ['query'],
    },
    annotations: ANNOTATIONS,
    handler: searchTopics,
  },
  {
    name: 'get_topic',
    description: '按 id 查一个知识点的详情：简介、掌握标准、诊断题、课标条目，以及先修知识点（学它之前要先会什么）和后继知识点（学会它能接着学什么）。注意 diagnostic_question 含参考答案，先让学生作答时不要直接展示。',
    inputSchema: {
      type: 'object',
      properties: { id: { type: 'string', description: '知识点 id，如 cnm_p169，先用 search_topics 查' } },
      required: ['id'],
    },
    annotations: ANNOTATIONS,
    handler: getTopic,
  },
  {
    name: 'get_questions',
    description: '按知识点 id 取配套练习题（题干、选项、答案、解析）。include_answers 设为 false 时只给题目不给答案，适合先让学生作答。has_figure: true 表示原题含图（题干或选项配图），但本纯文本接口不返回图片，题干提到「如图」时需谨慎使用；hide_choice_text: true 表示选项本为图片、文字已隐藏占位，纯文本客户端应跳过或慎用这类题。',
    inputSchema: {
      type: 'object',
      properties: {
        topic_id: { type: 'string', description: '知识点 id，如 cnm_p169' },
        limit: { type: 'integer', description: '取题数上限，默认 4，最大 20；非法值回退默认' },
        include_answers: { type: 'boolean', description: '是否带答案与解析，默认 true；只有布尔 true 才带答案，非布尔值按 false 处理' },
      },
      required: ['topic_id'],
    },
    annotations: ANNOTATIONS,
    handler: getQuestions,
  },
];

function send(obj) {
  try {
    process.stdout.write(JSON.stringify(obj) + '\n');
  } catch (e) {
    if (e && e.code === 'EPIPE') process.exit(0);
    throw e;
  }
}
function sendError(id, code, message) {
  send({ jsonrpc: '2.0', id, error: { code, message } });
}
function isPlainObject(v) {
  return v !== null && typeof v === 'object' && !Array.isArray(v);
}

const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
rl.on('line', (line) => {
  line = line.trim();
  if (!line) return;
  let id = null;
  try {
    let msg;
    try {
      msg = JSON.parse(line);
    } catch {
      sendError(null, -32700, 'Parse error');
      return;
    }
    if (!isPlainObject(msg)) {
      sendError(null, -32600, 'Invalid Request');
      return;
    }
    const { method, params } = msg;
    id = msg.id;
    // notification（无 id，或 id 为 null）静默；id 为 0 或 "" 是正常请求，必须响应。
    if (id === undefined || id === null) return;
    if (method === 'initialize') {
      const clientVersion = isPlainObject(params) ? params.protocolVersion : undefined;
      send({
        jsonrpc: '2.0', id,
        result: {
          // 不盲目回显：客户端版本在支持清单内才回显，否则回自身最新版本。
          protocolVersion: SUPPORTED_PROTOCOL_VERSIONS.includes(clientVersion)
            ? clientVersion : SUPPORTED_PROTOCOL_VERSIONS[0],
          capabilities: { tools: {} },
          serverInfo: { name: 'cn-math-taxonomy', version: '0.1.0' },
        },
      });
    } else if (method === 'ping') {
      send({ jsonrpc: '2.0', id, result: {} });
    } else if (method === 'tools/list') {
      send({
        jsonrpc: '2.0', id,
        result: { tools: TOOLS.map(({ handler, ...rest }) => rest) },
      });
    } else if (method === 'tools/call') {
      // 未知工具 / 参数缺失属协议层错误，回 JSON-RPC -32602，不走 isError。
      if (!isPlainObject(params) || typeof params.name !== 'string' || !params.name) {
        sendError(id, -32602, 'Invalid params: tools/call 需要 params.name');
        return;
      }
      const tool = TOOLS.find((t) => t.name === params.name);
      if (!tool) {
        sendError(id, -32602, `未知工具：${params.name}`);
        return;
      }
      if (params.arguments !== undefined && !isPlainObject(params.arguments)) {
        sendError(id, -32602, 'Invalid params: arguments 须为对象');
        return;
      }
      try {
        const result = tool.handler(params.arguments || {});
        send({
          jsonrpc: '2.0', id,
          result: { content: [{ type: 'text', text: JSON.stringify(result, null, 2) }] },
        });
      } catch (e) {
        // 业务错误（知识点不存在、参数值非法等）走 isError。
        send({
          jsonrpc: '2.0', id,
          result: { content: [{ type: 'text', text: String(e.message || e) }], isError: true },
        });
      }
    } else {
      sendError(id, -32601, `不支持的方法：${method}`);
    }
  } catch (e) {
    // 兜底：单条异常输入不打崩常驻进程。
    try { sendError(id, -32603, String((e && e.message) || e)); } catch { /* stdout 已不可用 */ }
  }
});
