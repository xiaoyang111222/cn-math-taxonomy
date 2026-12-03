#!/usr/bin/env python3
"""Import First-Principles Feynman tutorial manuscripts into cn-math-taxonomy.

Generates:
  - data/tutorial-index.json         (lightweight catalog of all books/packs)
  - data/tutorial-map.json           (lightweight topicId -> matched lessons index)
  - data/tutorials/<stage>/<pack>.json  (sharded lazy-loaded lesson packs)
"""
import ast
import glob
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_DIR = os.path.join(ROOT, "data")
TUT_DIR = os.path.join(DATA_DIR, "tutorials")

# Default source paths inside workspace
DEFAULT_INTER = os.path.abspath(os.path.join(ROOT, "..", "artifacts/file_generation/ttl=63d/intermediate"))
DEFAULT_REPO = os.path.join(DEFAULT_INTER, "github_repo_413528")

BOOKS = [
    # (packId, stage, stageLabel, subject, subjectLabel, taxonomySubjects, gradeRange, cfgFile)
    ("junior/math", "junior", "初中底座", "math", "数学", ["math"], (7, 9), "junior_math_cfg.json"),
    ("junior/physics", "junior", "初中底座", "physics", "物理", ["physics"], (8, 9), "junior_phys_cfg.json"),
    ("junior/chemistry", "junior", "初中底座", "chemistry", "化学", ["chemistry"], (9, 9), "junior_chem_cfg.json"),
    ("junior/biology", "junior", "初中底座", "biology", "生物", ["biology"], (7, 8), "junior_bio_cfg.json"),
    ("junior/geography", "junior", "初中底座", "geography", "地理", ["geography"], (7, 8), "junior_geo_cfg.json"),
    ("junior/cs", "junior", "初中底座", "cs", "信息科技", [], None, "junior_cs_cfg.json"),

    ("senior/math", "senior", "高中精讲", "math", "数学", ["math"], (10, 14), "math_fp_cfg.json"),
    ("senior/physics", "senior", "高中精讲", "physics", "物理", ["physics"], (10, 15), "phys_fp_cfg.json"),
    ("senior/chemistry", "senior", "高中精讲", "chemistry", "化学", ["chemistry"], (10, 14), "chem_fp_cfg.json"),
    ("senior/biology", "senior", "高中精讲", "biology", "生物", ["biology"], (7, 14), "bio_fp_cfg.json"),
    ("senior/geography", "senior", "高中精讲", "geography", "地理", ["geography"], (7, 14), "geo_fp_cfg.json"),
    ("senior/chinese", "senior", "高中精讲", "chinese", "语文", ["chinese"], (7, 9), "zh_fp_cfg.json"),
    ("senior/english", "senior", "高中精讲", "english", "英语", ["english"], (7, 16), "en_fp_cfg.json"),

    ("advanced/prob_stats_causal", "advanced", "大学与工程前沿", "prob_stats", "概率统计与因果推断", ["math"], (7, 14), "prob_stats_causal_500p_cfg.json"),
    ("advanced/elec_control", "advanced", "大学与工程前沿", "elec_control", "电子电路与自动控制", ["physics"], (8, 15), "elec_control_500p_cfg.json"),
    ("advanced/math", "advanced", "大学与工程前沿", "math", "大学数学", ["math"], (10, 14), "univ_math_cfg.json"),
    ("advanced/physics", "advanced", "大学与工程前沿", "physics", "大学物理", ["physics"], (10, 15), "univ_phys_cfg.json"),
    ("advanced/chemistry", "advanced", "大学与工程前沿", "chemistry", "大学化学", ["chemistry"], (10, 14), "univ_chem_cfg.json"),
    ("advanced/biology", "advanced", "大学与工程前沿", "biology", "大学生物", [], None, "univ_bio_cfg.json"),
    ("advanced/geography", "advanced", "大学与工程前沿", "geography", "大学地理", [], None, "univ_geo_cfg.json"),
    ("advanced/cs", "advanced", "大学与工程前沿", "cs", "大学计算机科学", [], None, "univ_cs_cfg.json"),
]

STOP_CHARS = set("的一是在不了有和人这中大为上个国我以要他时来用们生到作地于出就分对成会可主发年动同工也能下过子说产种面而方后多定行学法所民得经十三之进着等部度家电力里如水化高自二理起小物现实加量都两体制机当使点从业本去把性好应开它合还因由其些然前外天政四日那社义事平形相全表间样与关各重新线内数正心反你明看原又么利比或但质气第向道命此变条只没结解问意建月公无系军很情者最立代想已通并提直题党程展五果料象员革位入常文总次品式活设及管特件长求老头基资边流路级少图山统接知较将组见计别她手角期根论运农指几九区强放决西被干做必战先回则任取据处队南给色光门即保治北造百规热领七海口东导器压志世金增争济阶油思术极交受联什认六共权收证改清己美再采转更单风切打白教速花带安场身车例真务具万每目至达走积示议声报斗完类八离华名确才科张信马节话米整空元况今集温传土许步群广石记需段研界拉林律叫且究观越织装影算低持音众书布复容儿须际商非验连断深难近矿千周委素技备半办青省列习响约支般史感劳便团往酸历市克何除消构府称太准精值号率族维划选标写存候毛亲快效斯院查江型眼王按格养易置派层片始却专状育厂京识适属圆包火住调满县局照参红细引听该铁价严")


def extract_viz_boxes(inter_dir, repo_dir):
    """Extract flow_box diagrams from gen_*.py scripts keyed by PNG code (e.g. pre_ec13_s01)."""
    boxes_by_code = {}
    search_dirs = [inter_dir, os.path.join(repo_dir, "generators")]
    seen = set()
    for d in search_dirs:
        if not os.path.isdir(d):
            continue
        for py_path in sorted(glob.glob(os.path.join(d, "gen_*.py"))):
            bn = os.path.basename(py_path)
            if bn in seen:
                continue
            seen.add(bn)
            try:
                with open(py_path, "r", encoding="utf-8") as f:
                    src = f.read()
                tree = ast.parse(src, filename=py_path)
            except Exception:
                continue
            is_pre = "_pre" in bn
            for node in tree.body:
                if not isinstance(node, ast.Assign):
                    continue
                if not any(isinstance(t, ast.Name) and t.id == "MODULES" for t in node.targets):
                    continue
                if not isinstance(node.value, (ast.List, ast.Tuple)):
                    continue
                for mod_elt in node.value.elts:
                    if not isinstance(mod_elt, (ast.Tuple, ast.List)) or len(mod_elt.elts) < 3:
                        continue
                    try:
                        mod_id = ast.literal_eval(mod_elt.elts[0])
                    except Exception:
                        continue
                    sc_list = mod_elt.elts[2]
                    if not isinstance(sc_list, (ast.List, ast.Tuple)):
                        continue
                    for s_idx, sc in enumerate(sc_list.elts, 1):
                        if not isinstance(sc, (ast.Tuple, ast.List)) or len(sc.elts) < 3:
                            continue
                        try:
                            kind = ast.literal_eval(sc.elts[1])
                            if kind != "flow_box":
                                continue
                            params_node = sc.elts[2]
                            # Safely extract literal strings inside "boxes"
                            boxes = []
                            if isinstance(params_node, ast.Dict):
                                for k_node, v_node in zip(params_node.keys, params_node.values):
                                    if isinstance(k_node, ast.Constant) and k_node.value == "boxes" and isinstance(v_node, (ast.List, ast.Tuple)):
                                        for b_elt in v_node.elts:
                                            if isinstance(b_elt, (ast.Tuple, ast.List)) and len(b_elt.elts) >= 1:
                                                txt = ast.literal_eval(b_elt.elts[0])
                                                if isinstance(txt, str) and txt.strip():
                                                    boxes.append(txt.strip())
                            if boxes:
                                prefix = "pre_" if is_pre else ""
                                code = f"{prefix}{mod_id.lower()}_s{s_idx:02d}"
                                boxes_by_code[code] = boxes
                        except Exception:
                            continue
    return boxes_by_code


def resolve_cfg(cfg_name, inter_dir, repo_dir):
    for p in [os.path.join(inter_dir, cfg_name), os.path.join(repo_dir, "configs", cfg_name)]:
        if os.path.exists(p):
            return p
    raise FileNotFoundError(f"Config not found: {cfg_name}")


def resolve_md(md_path, inter_dir, repo_dir):
    if os.path.exists(md_path):
        return md_path
    bn = os.path.basename(md_path)
    for p in [os.path.join(inter_dir, bn), os.path.join(repo_dir, "manuscripts", bn)]:
        if os.path.exists(p):
            return p
    raise FileNotFoundError(f"Manuscript not found: {md_path}")


def parse_manuscripts(md_paths, modules_meta, boxes_by_code):
    mod_map = {m[0]: m[1] for m in modules_meta}
    mod_en_map = {m[0]: (m[2] if len(m) > 2 else "") for m in modules_meta}
    lessons = []
    cur = None

    sec_re = re.compile(r"^##\s+\[([A-Za-z0-9_]+)\]\s*(?:场景|情景|案例|专题)?\s*([\d.]+)?\s*(.+)$")
    spk_re = re.compile(r"^\*\*([^*：:]+)[：:]\*\*\s*(.+)$")
    viz_re = re.compile(r"^\[VIZ:\s*([^|\]]+?)(?:\s*\|\s*([^\]]+))?\]$")
    note_re = re.compile(r"^-\s+\*\*([^*：:]+)[：:]\*\*\s*(.+)$")
    feynman_re = re.compile(r"(?:记住这句)?\*\*费曼一句话金句[：:]\*\*\s*(.+)$")

    def flush():
        nonlocal cur
        if not cur:
            return
        if cur["dialogue"] or cur["notes"]:
            lessons.append(cur)
        cur = None

    for md_path in md_paths:
        with open(md_path, "r", encoding="utf-8") as f:
            for raw_line in f:
                line = raw_line.strip()
                if not line or line.startswith("# "):
                    continue
                m = sec_re.match(line)
                if m:
                    flush()
                    mcode = m.group(1).strip()
                    idx_str = (m.group(2) or "").strip()
                    title = m.group(3).strip()
                    lid = f"{mcode.lower()}_{idx_str.replace('.', '_')}" if idx_str else f"{mcode.lower()}_{len(lessons)+1}"
                    cur = {
                        "id": lid,
                        "moduleCode": mcode,
                        "moduleTitle": mod_map.get(mcode, mcode),
                        "moduleEn": mod_en_map.get(mcode, ""),
                        "idx": idx_str,
                        "title": title,
                        "dialogue": [],
                        "feynmanQuote": "",
                        "vizCaption": "",
                        "vizBoxes": [],
                        "notes": [],
                        "topicIds": [],
                    }
                    continue
                if not cur:
                    continue
                vm = viz_re.match(line)
                if vm:
                    fname = vm.group(1).strip()
                    cap = (vm.group(2) or "").strip()
                    code = os.path.splitext(os.path.basename(fname))[0]
                    cur["vizCaption"] = cap
                    if code in boxes_by_code:
                        cur["vizBoxes"] = boxes_by_code[code]
                    continue
                nm = note_re.match(line)
                if nm:
                    cur["notes"].append({"label": nm.group(1).strip(), "text": nm.group(2).strip()})
                    continue
                sm = spk_re.match(line)
                if sm:
                    spk = sm.group(1).strip()
                    txt = sm.group(2).strip()
                    fm = feynman_re.search(txt)
                    if fm:
                        cur["feynmanQuote"] = fm.group(1).strip()
                        before = txt[:fm.start()].strip()
                        if before:
                            cur["dialogue"].append({"speaker": spk, "text": before})
                    else:
                        cur["dialogue"].append({"speaker": spk, "text": txt})
                    continue
                if line.startswith("### "):
                    continue
                # Continuation paragraph for dialogue
                if cur["dialogue"] and not cur["notes"]:
                    cur["dialogue"][-1]["text"] += "\n" + line

    flush()
    # Deduplicate IDs if any collision
    seen_ids = {}
    for les in lessons:
        lid = les["id"]
        if lid in seen_ids:
            seen_ids[lid] += 1
            les["id"] = f"{lid}_{seen_ids[lid]}"
        else:
            seen_ids[lid] = 1
    return lessons


def zh_tokens(text):
    """Extract meaningful Chinese bigrams/trigrams + English/math terms."""
    text = re.sub(r"[`*_~()（）【】\[\]：:，,。！？?!、；;—\-+/=·<>\"'“”‘’\s]+", " ", text or "")
    toks = set()
    for part in text.split():
        if re.match(r"^[A-Za-z0-9_]{2,}$", part):
            toks.add(part.lower())
        else:
            # Chinese 2-grams and 3-grams
            cleaned = "".join(ch for ch in part if "\u4e00" <= ch <= "\u9fff")
            for n in (2, 3):
                for i in range(len(cleaned) - n + 1):
                    g = cleaned[i : i + n]
                    if not all(c in STOP_CHARS for c in g):
                        toks.add(g)
    return toks


def main():
    inter_dir = DEFAULT_INTER
    repo_dir = DEFAULT_REPO

    with open(os.path.join(DATA_DIR, "topics.json"), "r", encoding="utf-8") as f:
        topics = json.load(f)

    # Pre-index taxonomy topics by subject
    topics_by_subj = {}
    topic_tokens = {}
    for t in topics:
        subj = t.get("subject") or "math"
        topics_by_subj.setdefault(subj, []).append(t)
        blob = f"{t.get('name', '')} {t.get('chapter', '')} {t.get('domain', '')}"
        topic_tokens[t["id"]] = zh_tokens(blob)

    print("Extracting structured flow_box visuals from generator scripts...")
    boxes_by_code = extract_viz_boxes(inter_dir, repo_dir)
    print(f"  Extracted {len(boxes_by_code)} flow_box visual specs.")

    os.makedirs(TUT_DIR, exist_ok=True)
    index_books = []
    by_topic = {}  # topicId -> list of {pack, lessonId, title, bookTitle, stage, score}
    books_by_subject = {}

    total_lessons = 0
    total_modules = 0
    total_viz_cards = 0

    for pack_id, stage, stage_label, subj, subj_label, tax_subjs, grade_range, cfg_file in BOOKS:
        cfg_path = resolve_cfg(cfg_file, inter_dir, repo_dir)
        with open(cfg_path, "r", encoding="utf-8") as f:
            cfg = json.load(f)

        md_paths = [resolve_md(m, inter_dir, repo_dir) for m in cfg.get("md_files", [])]
        modules_meta = cfg.get("modules", [])
        lessons = parse_manuscripts(md_paths, modules_meta, boxes_by_code)

        # Match K-12 lessons to taxonomy topics
        if tax_subjs:
            cand_topics = []
            for ts in tax_subjs:
                for t in topics_by_subj.get(ts, []):
                    g = t.get("grade") or 0
                    if grade_range and not (grade_range[0] <= g <= grade_range[1]):
                        continue
                    cand_topics.append(t)

            for les in lessons:
                les_toks = zh_tokens(f"{les['title']} {les['moduleTitle']}")
                if not les_toks:
                    continue
                scored = []
                for t in cand_topics:
                    t_toks = topic_tokens[t["id"]]
                    if not t_toks:
                        continue
                    inter = les_toks & t_toks
                    if not inter:
                        continue
                    # Weighted overlap favoring title match
                    t_name_toks = zh_tokens(t.get("name", ""))
                    name_hits = len(les_toks & t_name_toks)
                    score = len(inter) / (len(t_toks) ** 0.5 + 1.5) + name_hits * 0.45
                    if score >= 1.15 and (name_hits >= 1 or len(inter) >= 3):
                        scored.append((score, t["id"]))
                scored.sort(key=lambda x: -x[0])
                top_ids = [tid for _, tid in scored[:3]]
                les["topicIds"] = top_ids
                for sc, tid in scored[:3]:
                    by_topic.setdefault(tid, []).append({
                        "pack": pack_id,
                        "id": les["id"],
                        "title": les["title"],
                        "book": cfg.get("title", "").split(" · ")[0],
                        "stage": stage,
                        "score": round(sc, 3),
                    })

        # Build module summary list
        mod_counts = {}
        for les in lessons:
            mod_counts[les["moduleCode"]] = mod_counts.get(les["moduleCode"], 0) + 1
        modules_out = [
            {
                "code": m[0],
                "title": m[1],
                "en": m[2] if len(m) > 2 else "",
                "count": mod_counts.get(m[0], 0),
            }
            for m in modules_meta
            if mod_counts.get(m[0], 0) > 0
        ]

        pack_obj = {
            "packId": pack_id,
            "stage": stage,
            "stageLabel": stage_label,
            "subject": subj,
            "subjectLabel": subj_label,
            "title": cfg.get("title", ""),
            "shortTitle": cfg.get("title", "").split(" · ")[0],
            "subtitle": cfg.get("subtitle", ""),
            "coverNote": cfg.get("cover_note", ""),
            "primary": cfg.get("primary", "#0f6e62"),
            "accent": cfg.get("accent", "#d97706"),
            "modules": modules_out,
            "lessons": lessons,
        }

        out_path = os.path.join(TUT_DIR, f"{pack_id}.json")
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(pack_obj, f, ensure_ascii=False, separators=(",", ":"))

        sz_kb = os.path.getsize(out_path) / 1024
        viz_cnt = sum(1 for l in lessons if l["vizBoxes"])
        total_lessons += len(lessons)
        total_modules += len(modules_out)
        total_viz_cards += viz_cnt

        index_entry = {
            "packId": pack_id,
            "stage": stage,
            "stageLabel": stage_label,
            "subject": subj,
            "subjectLabel": subj_label,
            "taxonomySubjects": tax_subjs,
            "title": pack_obj["title"],
            "shortTitle": pack_obj["shortTitle"],
            "subtitle": pack_obj["subtitle"],
            "primary": pack_obj["primary"],
            "accent": pack_obj["accent"],
            "moduleCount": len(modules_out),
            "lessonCount": len(lessons),
            "vizCardCount": viz_cnt,
            "sizeKB": round(sz_kb, 1),
            "path": f"data/tutorials/{pack_id}.json",
        }
        index_books.append(index_entry)
        for ts in tax_subjs:
            books_by_subject.setdefault(ts, []).append({
                "packId": pack_id,
                "shortTitle": pack_obj["shortTitle"],
                "stage": stage,
                "stageLabel": stage_label,
                "lessonCount": len(lessons),
            })

        print(f"  [{pack_id:28s}] {len(modules_out):2d} mods, {len(lessons):3d} lessons, {viz_cnt:3d} viz cards, {sz_kb:6.1f} KB")

    # Trim byTopic to top 3 best-matched lessons per topic (keep tutorial-map.json super lean)
    clean_by_topic = {}
    for tid, items in by_topic.items():
        items.sort(key=lambda x: (-x["score"], x["stage"] != "junior", x["stage"] != "senior"))
        dedup = []
        seen_k = set()
        for it in items:
            k = (it["pack"], it["id"])
            if k in seen_k:
                continue
            seen_k.add(k)
            dedup.append({
                "pack": it["pack"],
                "id": it["id"],
                "title": it["title"],
                "book": it["book"],
                "stage": it["stage"],
            })
            if len(dedup) >= 3:
                break
        clean_by_topic[tid] = dedup

    index_obj = {
        "version": 1,
        "totalBooks": len(index_books),
        "totalModules": total_modules,
        "totalLessons": total_lessons,
        "totalVizCards": total_viz_cards,
        "mappedTopics": len(clean_by_topic),
        "stages": [
            {"id": "junior", "label": "初中底座", "desc": "零基础直观模型与底层思维打通"},
            {"id": "senior", "label": "高中精讲", "desc": "第一性原理推导与全科情景对话"},
            {"id": "advanced", "label": "大学与工程前沿", "desc": "概率因果、电子自控与大学硬核进阶"},
        ],
        "books": index_books,
    }
    with open(os.path.join(DATA_DIR, "tutorial-index.json"), "w", encoding="utf-8") as f:
        json.dump(index_obj, f, ensure_ascii=False, indent=2)

    map_obj = {
        "version": 1,
        "mappedTopics": len(clean_by_topic),
        "byTopic": clean_by_topic,
        "booksBySubject": books_by_subject,
    }
    with open(os.path.join(DATA_DIR, "tutorial-map.json"), "w", encoding="utf-8") as f:
        json.dump(map_obj, f, ensure_ascii=False, separators=(",", ":"))

    idx_kb = os.path.getsize(os.path.join(DATA_DIR, "tutorial-index.json")) / 1024
    map_kb = os.path.getsize(os.path.join(DATA_DIR, "tutorial-map.json")) / 1024
    print(f"\nDONE! {len(index_books)} books, {total_modules} modules, {total_lessons} lessons, {total_viz_cards} native viz cards.")
    print(f"  tutorial-index.json: {idx_kb:.1f} KB")
    print(f"  tutorial-map.json:   {map_kb:.1f} KB ({len(clean_by_topic)} taxonomy topics linked)")


if __name__ == "__main__":
    main()
