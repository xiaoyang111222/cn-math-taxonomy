#!/usr/bin/env python3
"""Validate tutorial-index.json, tutorial-map.json, and all sharded data/tutorials/*/*.json packs."""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_DIR = os.path.join(ROOT, "data")


def fail(msg):
    print(f"FAIL: {msg}", file=sys.stderr)
    sys.exit(1)


def main():
    topics_path = os.path.join(DATA_DIR, "topics.json")
    index_path = os.path.join(DATA_DIR, "tutorial-index.json")
    map_path = os.path.join(DATA_DIR, "tutorial-map.json")

    for p in (topics_path, index_path, map_path):
        if not os.path.exists(p):
            fail(f"Missing required file: {p}")

    with open(topics_path, "r", encoding="utf-8") as f:
        valid_topic_ids = {t["id"] for t in json.load(f)}

    with open(index_path, "r", encoding="utf-8") as f:
        idx = json.load(f)

    with open(map_path, "r", encoding="utf-8") as f:
        tmap = json.load(f)

    books = idx.get("books", [])
    if not books:
        fail("tutorial-index.json has no books")

    seen_packs = set()
    all_lesson_keys = set()
    counted_lessons = 0
    counted_modules = 0

    for b in books:
        pid = b.get("packId")
        if not pid or pid in seen_packs:
            fail(f"Invalid or duplicate packId: {pid}")
        seen_packs.add(pid)
        rel_path = b.get("path", "")
        full_path = os.path.join(ROOT, rel_path)
        if not os.path.exists(full_path):
            fail(f"Pack file missing: {rel_path}")
        sz_mb = os.path.getsize(full_path) / (1024 * 1024)
        if sz_mb > 2.0:
            fail(f"Pack file too large ({sz_mb:.2f} MB > 2.0 MB): {rel_path}")

        with open(full_path, "r", encoding="utf-8") as f:
            pack = json.load(f)

        lessons = pack.get("lessons", [])
        modules = pack.get("modules", [])
        if len(lessons) != b.get("lessonCount"):
            fail(f"Lesson count mismatch in {pid}: index={b.get('lessonCount')} actual={len(lessons)}")
        if len(modules) != b.get("moduleCount"):
            fail(f"Module count mismatch in {pid}: index={b.get('moduleCount')} actual={len(modules)}")

        counted_lessons += len(lessons)
        counted_modules += len(modules)

        seen_lids = set()
        for l in lessons:
            lid = l.get("id")
            if not lid or lid in seen_lids:
                fail(f"Duplicate or missing lesson id in {pid}: {lid}")
            seen_lids.add(lid)
            all_lesson_keys.add((pid, lid))
            if not l.get("title"):
                fail(f"Empty title in {pid}:{lid}")
            if not l.get("dialogue") and not l.get("notes"):
                fail(f"Empty content in {pid}:{lid}")
            for tid in l.get("topicIds", []):
                if tid not in valid_topic_ids:
                    fail(f"Invalid topicId '{tid}' in {pid}:{lid}")

    if counted_lessons != idx.get("totalLessons"):
        fail(f"totalLessons mismatch: index={idx.get('totalLessons')} actual={counted_lessons}")
    if counted_modules != idx.get("totalModules"):
        fail(f"totalModules mismatch: index={idx.get('totalModules')} actual={counted_modules}")

    by_topic = tmap.get("byTopic", {})
    for tid, refs in by_topic.items():
        if tid not in valid_topic_ids:
            fail(f"tutorial-map.json references unknown topicId: {tid}")
        if not refs:
            fail(f"tutorial-map.json has empty list for topicId: {tid}")
        for r in refs:
            key = (r.get("pack"), r.get("id"))
            if key not in all_lesson_keys:
                fail(f"tutorial-map.json references missing lesson {key} under {tid}")

    print(
        f"validate_tutorials ok: {len(books)} books, {counted_modules} modules, "
        f"{counted_lessons} lessons, {len(by_topic)} mapped topics"
    )


if __name__ == "__main__":
    main()
