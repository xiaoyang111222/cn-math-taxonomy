/* 11 学科配置：URL、年级文案、学段、session key */
(function (global) {
  const PREFIX = {
    cnm: 'math', cne: 'english', cnc: 'chinese', cnp: 'physics',
    cnd: 'morality', cns: 'science', cnh: 'history', cnb: 'biology',
    cng: 'geography', cnz: 'politics', cnk: 'chemistry',
  };

  const SUBJECTS = {
    math: {
      id: 'math', label: '数学', accent: '#2a9d8f', sessionKey: 'cnmDiagnose.session.v2',
      blurb: '数学：小学一至六年级 · 初中七至九年级 · 高中必修与选择性必修 · 人教版',
      domains: ['数与代数', '图形与几何', '统计与概率', '综合与实践'],
      stages: ['全部', '小学', '初中', '高中'],
      homeCards: [
        ...[1,2,3,4,5,6,7,8,9].map((g) => ({
          label: `${'一二三四五六七八九'[g - 1]}年级`,
          grade: String(g),
          filter: { grade: g },
        })),
        { label: '高一', grade: '高一', filter: { grade: 10 } },
        { label: '高二', grade: '高二', filter: { grade: 11 } },
        { label: '选必一', grade: '选必一', filter: { grade: 12 } },
        { label: '选必二', grade: '选必二', filter: { grade: 13 } },
        { label: '选必三', grade: '选必三', filter: { grade: 14 } },
      ],
    },
    english: {
      id: 'english', label: '英语', accent: '#2a9d8f', sessionKey: 'cneDiagnose.session.v2',
      blurb: '英语：三年级到高中',
      domains: ['语音', '词汇', '语法', '日常表达', '读写'],
      stages: ['全部', '小学', '初中', '高中'],
      homeCards: [
        ...[3, 4, 5, 6, 7, 8].flatMap((g) => {
          const n = '一二三四五六七八九'[g - 1];
          return [
            { label: `${n}上`, grade: `${n}上`, filter: { grade: g, semester: '上' } },
            { label: `${n}下`, grade: `${n}下`, filter: { grade: g, semester: '下' } },
          ];
        }),
        { label: '九全', grade: '九全', filter: { grade: 9 } },
        { label: '必修一', grade: '必修一', filter: { grade: 10 } },
        { label: '必修二', grade: '必修二', filter: { grade: 11 } },
        { label: '必修三', grade: '必修三', filter: { grade: 12 } },
        { label: '选必一', grade: '选必一', filter: { grade: 13 } },
        { label: '选必二', grade: '选必二', filter: { grade: 14 } },
        { label: '选必三', grade: '选必三', filter: { grade: 15 } },
        { label: '选必四', grade: '选必四', filter: { grade: 16 } },
      ],
    },
    chinese: {
      id: 'chinese', label: '语文', accent: '#2a9d8f', sessionKey: 'cncDiagnose.session.v2',
      blurb: '语文：小学一至六年级 · 初中七至九年级 · 高中必修上、下与选必上、中、下 · 统编版',
      domains: ['拼音', '识字写字', '词语', '句子', '阅读理解', '古诗文积累', '习作基础', '文言文阅读', '名著阅读'],
      stages: ['全部', '小学', '初中', '高中'],
      homeCards: [
        ...[1,2,3,4,5,6,7,8,9].flatMap((g) => [
          { label: `${'一二三四五六七八九'[g-1]}上`, grade: `${'一二三四五六七八九'[g-1]}上`, filter: { grade: g, semester: '上' } },
          { label: `${'一二三四五六七八九'[g-1]}下`, grade: `${'一二三四五六七八九'[g-1]}下`, filter: { grade: g, semester: '下' } },
        ]),
        { label: '必修上', grade: '必修上', filter: { grade: 10 } },
        { label: '必修下', grade: '必修下', filter: { grade: 11 } },
        { label: '选必上', grade: '选必上', filter: { grade: 12 } },
        { label: '选必中', grade: '选必中', filter: { grade: 13 } },
        { label: '选必下', grade: '选必下', filter: { grade: 14 } },
      ],
    },
    physics: {
      id: 'physics', label: '物理', accent: '#e67e22', sessionKey: 'cnpDiagnose.session.v2',
      blurb: '物理：初中八至九年级 · 高中必修与选择性必修 · 人教版',
      domains: ['物质', '运动和相互作用', '能量', '跨学科实践'],
      stages: ['全部', '初中', '高中'],
      homeCards: [
        { label: '八上', grade: '八上', filter: { grade: 8, semester: '上' } },
        { label: '八下', grade: '八下', filter: { grade: 8, semester: '下' } },
        { label: '九全', grade: '九全', filter: { grade: 9 } },
        { label: '必修一', grade: '必修一', filter: { grade: 10 } },
        { label: '必修二', grade: '必修二', filter: { grade: 11 } },
        { label: '必修三', grade: '必修三', filter: { grade: 12 } },
        { label: '选必一', grade: '选必一', filter: { grade: 13 } },
        { label: '选必二', grade: '选必二', filter: { grade: 14 } },
        { label: '选必三', grade: '选必三', filter: { grade: 15 } },
      ],
    },
    chemistry: {
      id: 'chemistry', label: '化学', accent: '#2a9d8f', sessionKey: 'cnkDiagnose.session.v2',
      blurb: '化学：初中九年级 · 高中必修第一、二册和选择性必修第一、二、三册 · 人教版',
      domains: ['科学探究与化学实验', '物质的性质与应用', '物质的组成与结构', '物质的化学变化', '化学与社会·跨学科实践'],
      stages: ['全部', '初中', '高中'],
      homeCards: [
        { label: '九上', grade: '九上', filter: { grade: 9, semester: '上' } },
        { label: '九下', grade: '九下', filter: { grade: 9, semester: '下' } },
        { label: '必修一', grade: '必修一', filter: { grade: 10 } },
        { label: '必修二', grade: '必修二', filter: { grade: 11 } },
        { label: '选必一', grade: '选必一', filter: { grade: 12 } },
        { label: '选必二', grade: '选必二', filter: { grade: 13 } },
        { label: '选必三', grade: '选必三', filter: { grade: 14 } },
      ],
    },
    biology: {
      id: 'biology', label: '生物', accent: '#2a9d8f', sessionKey: 'cnbDiagnose.session.v2',
      blurb: '生物：初中七至八年级 · 高中 · 人教版',
      domains: ['生物体的结构层次', '生物的多样性', '生物与环境', '植物的生活', '人体生理与健康', '分子与细胞', '遗传与进化', '稳态与调节', '生物技术与工程'],
      stages: ['全部', '初中', '高中'],
      homeCards: [
        { label: '七上', grade: '七上', filter: { grade: 7, semester: '上' } },
        { label: '七下', grade: '七下', filter: { grade: 7, semester: '下' } },
        { label: '八上', grade: '八上', filter: { grade: 8, semester: '上' } },
        { label: '八下', grade: '八下', filter: { grade: 8, semester: '下' } },
        { label: '必修一', grade: '必修一', filter: { grade: 10 } },
        { label: '必修二', grade: '必修二', filter: { grade: 11 } },
        { label: '选必一', grade: '选必一', filter: { grade: 12 } },
        { label: '选必二', grade: '选必二', filter: { grade: 13 } },
        { label: '选必三', grade: '选必三', filter: { grade: 14 } },
      ],
    },
    history: {
      id: 'history', label: '历史', accent: '#2a9d8f', sessionKey: 'cnhDiagnose.session.v2',
      blurb: '历史：初中七至九年级 · 高中 · 统编版',
      domains: ['中国古代史', '中国近代史', '中国现代史', '世界古代史', '世界近代史', '世界现代史', '国家制度与社会治理', '经济与社会生活', '文化交流与传播'],
      stages: ['全部', '初中', '高中'],
      homeCards: [
        ...[7, 8, 9].flatMap((g) => {
          const n = '一二三四五六七八九'[g - 1];
          return [
            { label: `${n}上`, grade: `${n}上`, filter: { grade: g, semester: '上' } },
            { label: `${n}下`, grade: `${n}下`, filter: { grade: g, semester: '下' } },
          ];
        }),
        { label: '必修一', grade: '必修一', filter: { grade: 10 } },
        { label: '必修二', grade: '必修二', filter: { grade: 11 } },
        { label: '选必一', grade: '选必一', filter: { grade: 12 } },
        { label: '选必二', grade: '选必二', filter: { grade: 13 } },
        { label: '选必三', grade: '选必三', filter: { grade: 14 } },
      ],
    },
    geography: {
      id: 'geography', label: '地理', accent: '#2a9d8f', sessionKey: 'cngDiagnose.session.v2',
      blurb: '地理：初中七至八年级 · 高中 · 人教版',
      domains: ['地球与地图', '世界地理', '中国地理', '自然地理基础', '人文地理基础', '区域发展', '资源环境与国家安全'],
      stages: ['全部', '初中', '高中'],
      homeCards: [
        { label: '七上', grade: '七上', filter: { grade: 7, semester: '上' } },
        { label: '七下', grade: '七下', filter: { grade: 7, semester: '下' } },
        { label: '八上', grade: '八上', filter: { grade: 8, semester: '上' } },
        { label: '八下', grade: '八下', filter: { grade: 8, semester: '下' } },
        { label: '必修一', grade: '必修一', filter: { grade: 10 } },
        { label: '必修二', grade: '必修二', filter: { grade: 11 } },
        { label: '选必一', grade: '选必一', filter: { grade: 12 } },
        { label: '选必二', grade: '选必二', filter: { grade: 13 } },
        { label: '选必三', grade: '选必三', filter: { grade: 14 } },
      ],
    },
    science: {
      id: 'science', label: '科学', accent: '#2a9d8f', sessionKey: 'cnsDiagnose.session.v2',
      blurb: '科学：小学一至六年级',
      domains: ['物质科学', '生命科学', '地球与宇宙科学', '技术与工程'],
      stages: ['全部', '小学'],
      homeCards: [1,2,3,4,5,6].flatMap((g) => [
        { label: `${'一二三四五六'[g-1]}上`, grade: `${'一二三四五六'[g-1]}上`, filter: { grade: g, semester: '上' } },
        { label: `${'一二三四五六'[g-1]}下`, grade: `${'一二三四五六'[g-1]}下`, filter: { grade: g, semester: '下' } },
      ]),
    },
    morality: {
      id: 'morality', label: '道法', accent: '#2a9d8f', sessionKey: 'cndDiagnose.session.v2',
      blurb: '道德与法治：小学一至六年级 · 初中',
      domains: ['生活与安全', '学校生活', '家庭与亲情', '社会规则', '公民与国家', '自然与环境', '法治教育', '国情教育', '生命安全与健康教育', '中华优秀传统文化教育', '革命传统教育'],
      stages: ['全部', '小学', '初中'],
      homeCards: [1,2,3,4,5,6,7,8,9].flatMap((g) => [
        { label: `${'一二三四五六七八九'[g-1]}上`, grade: `${'一二三四五六七八九'[g-1]}上`, filter: { grade: g, semester: '上' } },
        { label: `${'一二三四五六七八九'[g-1]}下`, grade: `${'一二三四五六七八九'[g-1]}下`, filter: { grade: g, semester: '下' } },
      ]),
    },
    politics: {
      id: 'politics', label: '思政', accent: '#2a9d8f', sessionKey: 'cnzDiagnose.session.v2',
      blurb: '思想政治：高中必修与选择性必修 · 统编版',
      domains: ['中国特色社会主义', '经济与社会', '政治与法治', '哲学与文化', '当代国际政治与经济', '法律与生活', '逻辑与思维'],
      stages: ['全部', '高中'],
      homeCards: [
        { label: '必修一', grade: '必修一', filter: { grade: 10 } },
        { label: '必修二', grade: '必修二', filter: { grade: 11 } },
        { label: '必修三', grade: '必修三', filter: { grade: 12 } },
        { label: '必修四', grade: '必修四', filter: { grade: 13 } },
        { label: '选必一', grade: '选必一', filter: { grade: 14 } },
        { label: '选必二', grade: '选必二', filter: { grade: 15 } },
        { label: '选必三', grade: '选必三', filter: { grade: 16 } },
      ],
    },
  };

  const NAV_ORDER = ['math', 'english', 'chinese', 'physics', 'chemistry', 'biology', 'history', 'geography', 'science', 'morality', 'politics'];

  function subjectOfTopic(topic) {
    if (topic && topic.subject) return topic.subject;
    const id = topic && topic.id ? topic.id : String(topic || '');
    const prefix = id.split('_')[0];
    return PREFIX[prefix] || 'math';
  }

  function stageOfGrade(grade, subjectId) {
    const g = Number(grade);
    if (subjectId === 'politics') return '高中';
    if (subjectId === 'science') return '小学';
    if (subjectId === 'physics' || subjectId === 'chemistry' || subjectId === 'biology' || subjectId === 'history' || subjectId === 'geography') {
      return g >= 10 ? '高中' : '初中';
    }
    if (g <= 6) return '小学';
    if (g <= 9) return '初中';
    return '高中';
  }

  function parseSubjectParam(search) {
    const sp = new URLSearchParams(search || location.search);
    const s = (sp.get('subject') || 'math').toLowerCase();
    return SUBJECTS[s] ? s : 'math';
  }

  function withSubject(url, subjectId) {
    const u = new URL(url, location.origin);
    if (!subjectId || subjectId === 'math') u.searchParams.delete('subject');
    else u.searchParams.set('subject', subjectId);
    return u.pathname + u.search + u.hash;
  }

  const CN_NUM = { 一:1, 二:2, 三:3, 四:4, 五:5, 六:6, 七:7, 八:8, 九:9 };
  function parseGradeQuery(raw, subjectId) {
    if (!raw) return null;
    let s = String(raw).trim();
    const aliases = {
      '高一必修': '高一', '高二必修': '高二',
      '选择性必修第一册': '选必一', '选择性必修第二册': '选必二', '选择性必修第三册': '选必三', '选择性必修第四册': '选必四',
      '必修第一册': subjectId === 'chinese' ? '必修上' : '必修一',
      '必修第二册': subjectId === 'chinese' ? '必修下' : '必修二',
      '必修第三册': '必修三', '必修第四册': '必修四',
      '九年级全一册': '九全',
    };
    if (aliases[s]) s = aliases[s];
    const card = (SUBJECTS[subjectId] || SUBJECTS.math).homeCards.find((c) => c.grade === s || c.label === s);
    if (card) return card.filter;
    const m = s.match(/^([一二三四五六七八九])([上下全])$/);
    if (m) return { grade: CN_NUM[m[1]], semester: m[2] === '全' ? '全' : m[2] };
    if (s === '高一') return { grade: 10 };
    if (s === '高二') return { grade: 11 };
    if (/^选必([一二三四])$/.test(s)) {
      const n = CN_NUM[RegExp.$1];
      const base = subjectId === 'english' ? 12 : subjectId === 'physics' ? 12 : 11;
      return { grade: base + n };
    }
    if (/^必修([一二三四])$/.test(s)) return { grade: 9 + CN_NUM[RegExp.$1] };
    if (s === '必修上') return { grade: 10 };
    if (s === '必修下') return { grade: 11 };
    if (s === '选必上') return { grade: 12 };
    if (s === '选必中') return { grade: 13 };
    if (s === '选必下') return { grade: 14 };
    if (s === '九全') return { grade: 9 };
    const n = Number(s);
    if (!Number.isNaN(n)) return { grade: n };
    return null;
  }

  function gradeLabel(topic, subjectId) {
    const sid = subjectId || subjectOfTopic(topic);
    const g = Number(topic.grade);
    const sem = topic.semester || '';
    const cards = SUBJECTS[sid].homeCards;
    const hit = cards.find((c) => c.filter.grade === g && (c.filter.semester == null || c.filter.semester === sem || (sem === '全' && !c.filter.semester)));
    if (hit) return hit.label;
    if (g <= 9) {
      const name = '一二三四五六七八九'[g - 1] || g;
      return sem === '全' ? `${name}全` : `${name}${sem || ''}`;
    }
    return `G${g}${sem || ''}`;
  }

  function hashSubject(hash) {
    const id = String(hash || '').replace(/^#/, '');
    const prefix = id.split('_')[0];
    return PREFIX[prefix] || null;
  }

  global.KGSubjects = {
    SUBJECTS, NAV_ORDER, PREFIX,
    subjectOfTopic, stageOfGrade, parseSubjectParam, withSubject,
    parseGradeQuery, gradeLabel, hashSubject,
  };
})(window);
