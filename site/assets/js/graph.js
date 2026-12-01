(function (global) {
  function stageColor(topic, subjectId) {
    const stage = KGSubjects.stageOfGrade(topic.grade, subjectId || topic.subject);
    if (stage === '小学') return getComputedStyle(document.documentElement).getPropertyValue('--stage-primary').trim() || '#2a9d8f';
    if (stage === '初中') return getComputedStyle(document.documentElement).getPropertyValue('--stage-junior').trim() || '#3a7bd5';
    return getComputedStyle(document.documentElement).getPropertyValue('--stage-senior').trim() || '#c44569';
  }

  function shortLabel(name) {
    const s = String(name || '');
    return s.length > 10 ? s.slice(0, 10) + '…' : s;
  }

  function createGraph(container, opts) {
    opts = opts || {};
    if (typeof cytoscape === 'undefined') throw new Error('cytoscape 未加载');
    if (typeof dagre !== 'undefined' && typeof cytoscapeDagre !== 'undefined') {
      cytoscape.use(cytoscapeDagre);
    }

    const cy = cytoscape({
      container,
      style: [
        {
          selector: 'node',
          style: {
            label: 'data(label)',
            'text-valign': 'center',
            'text-halign': 'center',
            'font-size': 11,
            color: '#fff',
            'text-wrap': 'wrap',
            'text-max-width': 88,
            width: 96,
            height: 36,
            'background-color': 'data(color)',
            'border-width': 2,
            'border-color': '#ffffffaa',
            shape: 'round-rectangle',
          },
        },
        {
          selector: 'node[?current]',
          style: {
            'border-width': 4,
            'border-color': '#111',
            'font-weight': 'bold',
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
            label: shortLabel(t.name),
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
        nodeSep: 28,
        edgeSep: 16,
        rankSep: 48,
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
