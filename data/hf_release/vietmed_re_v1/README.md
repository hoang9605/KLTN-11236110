---
license: cc-by-nc-4.0
language:
- vi
task_categories:
- text-classification
tags:
- medical
- clinical
- relation-extraction
- vietnamese
pretty_name: VietMed-RE
size_categories:
- 1K<n<10K
configs:
- config_name: default
  data_files:
  - split: train
    path: train.jsonl
  - split: validation
    path: validation.jsonl
  - split: test
    path: test.jsonl
---

# VietMed-RE: Vietnamese medical relation extraction

VietMed-RE adds **relation labels** to sentences of [VietMed-NER](https://huggingface.co/datasets/leduckhai/VietMed-NER), a Vietnamese medical spoken-language NER corpus. For every candidate pair of entities whose types allow a relation, the dataset says whether the sentence actually expresses that relation. It was built for a bachelor thesis on extracting entities, relations and standard codes (ICD-10, RxNorm) from Vietnamese clinical text.

*Bộ dữ liệu trích xuất quan hệ y tế tiếng Việt, gán nhãn trên câu của VietMed-NER bằng mô hình ngôn ngữ lớn rồi được chuyên gia y khoa duyệt.*

## Schema

Six entity types and five directed relations:

| Relation | Head → Tail |
|---|---|
| `located_at` | CONDITION → BODY_PART |
| `treated_by` | CONDITION → DRUG |
| `treated_by_procedure` | CONDITION → PROCEDURE |
| `diagnosed_by` | CONDITION → TEST |
| `has_dosage` | DRUG → DOSAGE |

Each pair is labelled with its relation type or `NO_RELATION`. Entity types are mapped from VietMed-NER tags: CONDITION ← DISEASESYMTOM, DRUG ← DRUGCHEMICAL/PREVENTIVEMED, BODY_PART ← ORGAN, TEST ← DIAGNOSTICS, PROCEDURE ← SURGERY/MEDDEVICETECHNIQUE/TREATMENT, DOSAGE ← UNITCALIBRATOR.

## Data fields

One JSON object per sentence:

```json
{"id": "VMR-TE-00001",
 "text": "vì về cận lâm sàng thì ngoài cái công thức máu để biết được mức độ mất máu của",
 "source_split": "test", "source_row_index": 69,
 "entities": [{"id": "E2", "text": "máu", "label": "BODY_PART", "start": 43, "end": 46, "valid": true},
              {"id": "E3", "text": "mất máu", "label": "CONDITION", "start": 67, "end": 74, "valid": true}],
 "relations": [{"head": "E3", "tail": "E2", "type": "located_at", "label": "NO_RELATION", "label_origin": "expert"}]}
```

- `start`, `end`: character offsets in `text`.
- `source_split`, `source_row_index`: where the sentence comes from in VietMed-NER.
- `valid`: whether the entity was judged a correct mention of its type during labelling. Pairs that involve an invalid entity are not included.
- `type`: the relation the entity types allow. `label`: that relation, or `NO_RELATION`.
- `label_origin`: `expert` when a medical expert labelled or reviewed the pair, `llm` when only the LLM label is available (103 training pairs).

## Statistics

| Split | Sentences | Pairs | Positive | located_at | treated_by_procedure | treated_by | diagnosed_by | has_dosage | NO_RELATION |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| train | 717 | 1,632 | 866 | 714 | 69 | 44 | 26 | 13 | 766 |
| validation | 76 | 143 | 96 | 83 | 11 | 2 | 0 | 0 | 47 |
| test | 95 | 212 | 136 | 115 | 9 | 6 | 3 | 3 | 76 |

The relation distribution is imbalanced: `located_at` dominates, while `diagnosed_by` and `has_dosage` are rare.

## How it was built

1. **Split.** All VietMed-NER sentences were pooled and re-split 8:1:1 (seed 20261124), stratified by the rarest relation type among a sentence's candidate pairs.
2. **Candidate pairs.** Every pair of gold entities whose types match one of the five relations becomes a candidate.
3. **LLM labelling.** Pairs were labelled with written guidelines by `gpt-5.4-mini` (rule-based prompt v4, three samples with self-consistency), then checked by a separate `gpt-5.4` critic.
4. **Expert review.** People with medical training reviewed the labels: 1,529 of 1,632 training pairs, every validation pair and every test pair. The remaining 103 training pairs keep the LLM label and are marked `label_origin: "llm"`.

## Baselines

Positive-class micro F1 on the test split (95% bootstrap confidence interval):

| Method | Test F1 |
|---|---|
| ViHealthBERT with entity markers (mean of 3 seeds) | 0.867 [0.805–0.918] |
| TF-IDF + linear SVM | 0.847 [0.781–0.898] |
| TF-IDF + logistic regression | 0.834 [0.768–0.888] |
| Co-occurrence (always positive) | 0.782 [0.709–0.847] |
| Hand-written rules | 0.370 [0.288–0.457] |

## Limitations

- The source sentences are transcripts of spoken medical conversations, not written clinical notes, so they are informal and sometimes ungrammatical.
- Relations are only annotated within a sentence and only between gold NER entities.
- The test split is small (212 pairs), so the confidence intervals are wide and the rare relations have only a few examples.

## Source and citation

The sentences and entity annotations come from VietMed-NER. Please cite it when you use this dataset:

```bibtex
@article{le2024medical,
  title={Medical Spoken Named Entity Recognition},
  author={Le-Duc, Khai and Thulke, David and Tran, Hung-Phong and Vo-Dang, Long and Nguyen, Khai-Nguyen and Hy, Truong-Son and Schl{\"u}ter, Ralf},
  journal={arXiv preprint arXiv:2406.13337},
  year={2024}
}
```

## License

The relation labels are released under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/): free for non-commercial use with attribution. The sentences and entity annotations remain subject to the terms of VietMed-NER.
