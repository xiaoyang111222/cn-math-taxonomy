#!/usr/bin/env node
/* 本地预览：/ → site/，/data/ → data/ */
'use strict';

const http = require('http');
const fs = require('fs');
const path = require('path');
const { URL } = require('url');

const ROOT = path.resolve(__dirname, '..');
const SITE = path.join(ROOT, 'site');
const DATA = path.join(ROOT, 'data');
const PORT = Number(process.env.PORT || 4173);

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.ico': 'image/x-icon',
  '.webmanifest': 'application/manifest+json; charset=utf-8',
  '.map': 'application/json; charset=utf-8',
  '.txt': 'text/plain; charset=utf-8',
};

function safeJoin(base, reqPath) {
  const decoded = decodeURIComponent(reqPath.split('?')[0]);
  const cleaned = path.normalize(decoded).replace(/^([/\\])+/, '');
  const full = path.join(base, cleaned);
  if (!full.startsWith(base)) return null;
  return full;
}

function send(res, code, body, type) {
  res.writeHead(code, {
    'Content-Type': type || 'text/plain; charset=utf-8',
    'Cache-Control': 'no-cache',
  });
  res.end(body);
}

function sendFile(res, filePath) {
  fs.readFile(filePath, (err, buf) => {
    if (err) {
      send(res, 404, 'Not Found');
      return;
    }
    const ext = path.extname(filePath).toLowerCase();
    send(res, 200, buf, MIME[ext] || 'application/octet-stream');
  });
}

function resolvePath(urlPath) {
  if (urlPath === '/data' || urlPath.startsWith('/data/')) {
    const rel = urlPath === '/data' ? '' : urlPath.slice('/data/'.length);
    let file = safeJoin(DATA, rel || '');
    if (!file) return null;
    if (fs.existsSync(file) && fs.statSync(file).isDirectory()) {
      file = path.join(file, 'index.json');
    }
    return file;
  }

  let rel = urlPath === '/' ? 'index.html' : urlPath.replace(/^\//, '');
  let file = safeJoin(SITE, rel);
  if (!file) return null;
  if (fs.existsSync(file) && fs.statSync(file).isDirectory()) {
    file = path.join(file, 'index.html');
  } else if (!path.extname(file) && fs.existsSync(file + '.html')) {
    file = file + '.html';
  } else if (!path.extname(file) && fs.existsSync(path.join(file, 'index.html'))) {
    file = path.join(file, 'index.html');
  }
  return file;
}

const server = http.createServer((req, res) => {
  try {
    const u = new URL(req.url || '/', 'http://127.0.0.1');
    const file = resolvePath(u.pathname);
    if (!file || !fs.existsSync(file) || fs.statSync(file).isDirectory()) {
      send(res, 404, 'Not Found');
      return;
    }
    sendFile(res, file);
  } catch (e) {
    send(res, 500, String(e && e.message ? e.message : e));
  }
});

server.listen(PORT, () => {
  console.log(`本地站点 http://127.0.0.1:${PORT}/`);
  console.log(`知识图谱 http://127.0.0.1:${PORT}/explore/#cnm_221`);
  console.log(`诊断演示 http://127.0.0.1:${PORT}/diagnose/?target=cnm_221&demo=1`);
});
