#!/usr/bin/env node
/* 跨平台本地测试入口：自动找 Python 3，报告写到系统临时目录。
 * CI（ubuntu）仍直接用 python3；本脚本供 package.json 的 npm test 使用。 */
'use strict';

const { spawnSync } = require('child_process');
const os = require('os');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const REPORT_BASENAME = 'cn-math-taxonomy-verification-report.json';

/** 与 CI / 原 npm test 对齐的步骤（相对仓库根目录）。bin: 'python' | 'node' */
const STEPS = [
  { bin: 'python', file: 'tests/test_jmor_safety.py' },
  { bin: 'python', file: 'tests/test_enj_pending.py' },
  { bin: 'node', file: 'tests/test_ci_workflow.js' },
  { bin: 'node', file: 'tests/test_question_ids.js' },
  { bin: 'python', file: 'tests/test_zhj_keep_hs.py' },
  { bin: 'python', file: 'tests/test_verify_exact.py' },
  { bin: 'python', file: 'scripts/validate.py' },
  { bin: 'python', file: 'scripts/check_figures.py' },
  {
    bin: 'python',
    file: 'scripts/verify_questions.py',
    args: ['--report', path.join(os.tmpdir(), REPORT_BASENAME)],
  },
  { bin: 'python', file: 'scripts/check_doc_numbers.py' },
];

function findPython3() {
  const candidates =
    process.platform === 'win32'
      ? [
          { cmd: 'py', prefix: ['-3'] },
          { cmd: 'python3', prefix: [] },
          { cmd: 'python', prefix: [] },
        ]
      : [
          { cmd: 'python3', prefix: [] },
          { cmd: 'python', prefix: [] },
          { cmd: 'py', prefix: ['-3'] },
        ];

  for (const c of candidates) {
    const probe = spawnSync(
      c.cmd,
      [...c.prefix, '-c', 'import sys; assert sys.version_info[0] >= 3; print(sys.executable)'],
      { encoding: 'utf8', cwd: ROOT }
    );
    if (probe.status !== 0) continue;
    const exe = String(probe.stdout || '')
      .trim()
      .split(/\r?\n/)
      .filter(Boolean)
      .pop();
    if (exe) return { cmd: exe, prefix: [] };
  }
  return null;
}

function runStep(python, step) {
  const file = path.join(ROOT, step.file);
  const extra = step.args || [];
  let cmd;
  let args;
  if (step.bin === 'node') {
    cmd = process.execPath;
    args = [file, ...extra];
  } else {
    cmd = python.cmd;
    args = [...python.prefix, file, ...extra];
  }
  console.log(`> ${step.bin === 'node' ? 'node' : 'python3'} ${step.file}${extra.length ? ' ' + extra.join(' ') : ''}`);
  const r = spawnSync(cmd, args, { cwd: ROOT, stdio: 'inherit' });
  if (r.error) {
    console.error(r.error.message);
    process.exit(1);
  }
  if (r.status !== 0) process.exit(r.status == null ? 1 : r.status);
}

function main() {
  const python = findPython3();
  if (!python) {
    console.error('未找到 Python 3。请安装 Python 3，或确保 py/python3 在 PATH 中。');
    process.exit(1);
  }
  console.log('使用 Python:', python.cmd);
  for (const step of STEPS) runStep(python, step);
  console.log('\nnpm test 全部通过');
}

if (require.main === module) main();

module.exports = { STEPS, REPORT_BASENAME, ROOT };
