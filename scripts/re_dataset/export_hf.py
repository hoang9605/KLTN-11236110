r"""Xuất bộ RE 8:1:1 (VietMed-RE) thành bản phát hành sạch cho Hugging Face.

    .venv\Scripts\python.exe -X utf8 scripts/re_dataset/export_hf.py --out data/hf_release/vietmed_re_v1

Đầu vào giống hệt train_811_gold.py (train gold, dev từ phiếu chuyên gia, test chuyên gia 100%), cùng bộ lọc:
bỏ cặp có thực thể INVALID và bỏ câu không còn cặp nào. Chỉ giữ văn bản, thực thể, cặp và nhãn; loại mọi
thông tin người duyệt (tên, ghi chú), lập luận và phiếu bầu của LLM, kết quả tra cơ sở tri thức.
Mỗi cặp ghi nguồn nhãn: "expert" (chuyên gia gán hoặc duyệt) hay "llm" (chỉ có nhãn LLM, 103 cặp ở train).
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).parent))

import train_811_gold as t  # noqa: E402

ORIGIN = {"expert_train": "expert", "expert_pilot": "expert", "llm_only": "llm"}


def clean(rec, split):
    invalid = {e["id"] for e in rec["entities"] if e.get("validity") == "INVALID"}
    rels = [r for r in rec["relations"] if r["head"] not in invalid and r["tail"] not in invalid]
    if not rels:
        return None
    return {
        "id": rec["id"],
        "text": rec["text"],
        "source_split": rec.get("source_split"),
        "source_row_index": rec.get("source_row_index"),
        "entities": [{"id": e["id"], "text": e["text"], "label": e["label"], "start": e["start"], "end": e["end"],
                      "valid": e.get("validity") != "INVALID"} for e in rec["entities"]],
        "relations": [{"head": r["head"], "tail": r["tail"], "type": r["allowed_relation"], "label": r["label"],
                       # dev và test: mọi cặp do chuyên gia duyệt; train ghi rõ theo từng cặp
                       "label_origin": ORIGIN.get(r.get("label_origin"), "expert") if split == "train" else "expert"}
                      for r in rels],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "data" / "hf_release" / "vietmed_re_v1"))
    a = ap.parse_args()
    from re_v3.common import read_jsonl
    splits = {"train": read_jsonl(t.TRAIN), "validation": t.dev_records(), "test": read_jsonl(t.TEST)}
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    stats = {}
    for name, recs in splits.items():
        rows = [r for r in (clean(x, name) for x in recs) if r]
        (out / f"{name}.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
                                           encoding="utf-8")
        rels = [p for r in rows for p in r["relations"]]
        stats[name] = {"sentences": len(rows), "pairs": len(rels),
                       "positive": sum(p["label"] != "NO_RELATION" for p in rels),
                       "by_label": dict(Counter(p["label"] for p in rels).most_common()),
                       "by_origin": dict(Counter(p["label_origin"] for p in rels).most_common())}
    (out / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
