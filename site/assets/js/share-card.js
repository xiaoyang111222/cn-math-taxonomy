(function (global) {
  function drawShareCard(opts) {
    const w = 1080; const h = 1920;
    const canvas = document.createElement('canvas');
    canvas.width = w; canvas.height = h;
    const ctx = canvas.getContext('2d');

    const g = ctx.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, '#e8f7f4');
    g.addColorStop(1, '#f7fbfa');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, w, h);

    ctx.fillStyle = '#1a2e2a';
    ctx.font = 'bold 54px sans-serif';
    ctx.fillText('中小学知识图谱', 80, 140);

    ctx.fillStyle = '#2a9d8f';
    ctx.font = 'bold 42px sans-serif';
    ctx.fillText(opts.subjectLabel || '数学', 80, 220);

    ctx.fillStyle = '#5a726c';
    ctx.font = '32px sans-serif';
    ctx.fillText('诊断范围：' + (opts.scope || ''), 80, 290);

    const stats = [
      ['已掌握', (opts.mastered || []).length, '#1e8449'],
      ['不稳', (opts.unstable || []).length, '#d68910'],
      ['薄弱', (opts.weak || []).length, '#c0392b'],
      ['未测', (opts.untested || 0), '#5a726c'],
    ];
    stats.forEach((row, i) => {
      const x = 80 + (i % 2) * 480;
      const y = 380 + Math.floor(i / 2) * 160;
      roundRect(ctx, x, y, 420, 130, 24, '#fff');
      ctx.fillStyle = row[2];
      ctx.font = 'bold 36px sans-serif';
      ctx.fillText(row[0], x + 36, y + 55);
      ctx.fillStyle = '#1a2e2a';
      ctx.font = 'bold 56px sans-serif';
      ctx.fillText(String(row[1]), x + 36, y + 110);
    });

    ctx.fillStyle = '#1a2e2a';
    ctx.font = 'bold 36px sans-serif';
    ctx.fillText('薄弱根因', 80, 780);
    ctx.font = '30px sans-serif';
    ctx.fillStyle = '#5a726c';
    const roots = (opts.rootNames || []).slice(0, 3);
    if (!roots.length) ctx.fillText('暂无明显根因', 80, 840);
    roots.forEach((name, i) => ctx.fillText((i + 1) + '. ' + name, 80, 840 + i * 56));

    ctx.fillStyle = '#1a2e2a';
    ctx.font = 'bold 36px sans-serif';
    ctx.fillText('薄弱章节 / 知识点', 80, 1060);
    ctx.font = '30px sans-serif';
    ctx.fillStyle = '#5a726c';
    const weakNames = (opts.weakNames || []).slice(0, 5);
    weakNames.forEach((name, i) => ctx.fillText('· ' + name, 80, 1120 + i * 50));

    const date = opts.date || new Date().toLocaleDateString('zh-CN');
    ctx.fillStyle = '#8aa39c';
    ctx.font = '28px sans-serif';
    ctx.fillText(date, 80, 1500);

    // QR
    try {
      if (typeof qrcode === 'function') {
        const qr = qrcode(0, 'M');
        qr.addData(opts.qrUrl || (location.origin + '/?from=share'));
        qr.make();
        const cell = 6;
        const size = qr.getModuleCount();
        const qrSize = size * cell;
        const qx = w - qrSize - 80;
        const qy = h - qrSize - 160;
        ctx.fillStyle = '#fff';
        ctx.fillRect(qx - 16, qy - 16, qrSize + 32, qrSize + 32);
        for (let r = 0; r < size; r++) {
          for (let c = 0; c < size; c++) {
            ctx.fillStyle = qr.isDark(r, c) ? '#1a2e2a' : '#fff';
            ctx.fillRect(qx + c * cell, qy + r * cell, cell, cell);
          }
        }
        ctx.fillStyle = '#5a726c';
        ctx.font = '26px sans-serif';
        ctx.fillText('扫码打开本站', qx - 10, qy + qrSize + 40);
      }
    } catch (_) {}

    return canvas;
  }

  function roundRect(ctx, x, y, w, h, r, fill) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
    ctx.fillStyle = fill;
    ctx.fill();
  }

  global.KGShare = { drawShareCard };
})(window);
