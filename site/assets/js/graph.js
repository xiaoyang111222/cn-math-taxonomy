(function (global) {
  function stageColor(topic, subjectId) {
    const stage = KGSubjects.stageOfGrade(topic.grade, subjectId || topic.subject);
    if (stage === '小学') return getComputedStyle(document.documentElement).getPropertyValue('--stage-primary').trim() || '#2a9d8f';
    if (stage === '初中') return getComputedStyle(document.documentElement).getPropertyValue('--stage-junior').trim() || '#3a7bd5';
    return getComputedStyle(document.documentElement).getPropertyValue('--stage-senior').trim() || '#c44569';
  }

  /** 按显示宽度估算，裁成最多 2 行，保证落在节点块内 */
  function shortLabel(name, maxWidthPx, maxLines) {
    maxWidthPx = maxWidthPx || 90;
    maxLines = maxLines || 2;
    const s = String(name || '').trim();
    if (!s) return '';
    const canvas = shortLabel._c || (shortLabel._c = document.createElement('canvas'));
    const ctx = canvas.getContext('2d');
    ctx.font = '600 10px "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif';
    const ell = '…';
    const ellW = ctx.measureText(ell).width;

    function fitLine(str, withEllipsis) {
      let out = '';
      for (let i = 0; i < str.length; i++) {
        const trial = out + str[i];
        const limit = withEllipsis && i < str.length - 1 ? maxWidthPx - ellW : maxWidthPx;
        if (ctx.measureText(trial).width > limit) break;
        out = trial;
      }
      if (withEllipsis && out.length < str.length) out += ell;
      return out;
    }

    if (ctx.measureText(s).width <= maxWidthPx) return s;

    const lines = [];
    let rest = s;
    for (let line = 0; line < maxLines && rest; line++) {
      const last = line === maxLines - 1;
      if (!last && ctx.measureText(rest).width <= maxWidthPx) {
        lines.push(rest);
        rest = '';
        break;
      }
      const piece = fitLine(rest, last);
      if (!piece) break;
      lines.push(piece);
      rest = rest.slice(piece.replace(/…$/, '').length);
    }
    return lines.join('\n');
  }

  function createGraph(container, opts) {
    opts = opts || {};
    if (typeof cytoscape === 'undefined') throw new Error('cytoscape 未加载');
    if (typeof dagre !== 'undefined' && typeof cytoscapeDagre !== 'undefined') {
      cytoscape.use(cytoscapeDagre);
    }

    // 节点固定宽高；标签按更保守的内宽裁剪，避免中文/加粗时溢出色块
    const NODE_W = 120;
    const NODE_H = 52;
    const TEXT_MAX = 100;
    const LABEL_W = 78;

    const cy = cytoscape({
      container,
      style: [
        {
          selector: 'node',
          style: {
            label: 'data(label)',
            'text-valign': 'center',
            'text-halign': 'center',
            'font-size': 10,
            'font-family': 'Segoe UI, PingFang SC, Microsoft YaHei, sans-serif',
            'font-weight': 500,
            color: '#fff',
            'text-wrap': 'wrap',
            'text-max-width': LABEL_W,
            'text-overflow': 'ellipsis',
            'line-height': 1.15,
            'text-margin-y': 0,
            'text-outline-width': 0,
            width: NODE_W,
            height: NODE_H,
            'background-color': 'data(color)',
            'border-width': 2,
            'border-color': '#ffffffaa',
            shape: 'round-rectangle',
          },
        },
        {
          selector: 'node[?current]',
          style: {
            'border-width': 3,
            'border-color': '#111',
            'font-weight': 600,
          },
        },
        {
          selector: 'node[?weak]',
          style: {
            'border-width': 4,
            'border-color': '#c0392b',
          },
        },
        {
          selector: 'edge',
          style: {
            width: 2,
            'curve-style': 'bezier',
            'target-arrow-shape': 'triangle',
            'line-color': '#8aa39c',
            'target-arrow-color': '#8aa39c',
          },
        },
        {
          selector: 'edge[strength = "soft"]',
          style: {
            'line-style': 'dashed',
            opacity: 0.75,
          },
        },
      ],
      layout: { name: 'preset' },
      wheelSensitivity: 0.25,
      minZoom: 0.2,
      maxZoom: 2.5,
    });

    function render(neighborhood, currentId, extra) {
      extra = extra || {};
      const subjectId = extra.subjectId;
      const weak = new Set(extra.weakIds || []);
      const elements = [];
      for (const t of neighborhood.topics) {
        elements.push({
          data: {
            id: t.id,
            label: shortLabel(t.name, LABEL_W, 2),
            full: t.name,
            color: stageColor(t, subjectId),
            current: t.id === currentId,
            weak: weak.has(t.id),
          },
        });
      }
      for (const e of neighborhood.edges) {
        if (!neighborhood.nodeIds.includes(e.prerequisiteId) || !neighborhood.nodeIds.includes(e.topicId)) continue;
        elements.push({
          data: {
            id: e.prerequisiteId + '__' + e.topicId,
            source: e.prerequisiteId,
            target: e.topicId,
            strength: e.strength || 'hard',
          },
        });
      }
      cy.elements().remove();
      cy.add(elements);
      const layout = cy.layout({
        name: typeof cytoscapeDagre !== 'undefined' ? 'dagre' : 'breadthfirst',
        rankDir: 'TB',
        nodeSep: 36,
        edgeSep: 16,
        rankSep: 56,
        animate: false,
        fit: true,
        padding: 24,
      });
      layout.run();
      if (currentId && cy.$id(currentId).length) {
        cy.center(cy.$id(currentId));
      }
    }

    cy.on('tap', 'node', function (evt) {
      const id = evt.target.id();
      if (typeof opts.onSelect === 'function') opts.onSelect(id);
    });

    return {
      cy,
      render,
      fit() { cy.fit(undefined, 24); },
      destroy() { cy.destroy(); },
    };
  }

  global.KGGraph = { createGraph, stageColor, shortLabel };
})(window);
