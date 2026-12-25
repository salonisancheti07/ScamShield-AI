# Phase 2 Results

## Executed checks

- Dataset preparation script completed with seed `42`.
- Leakage audit script completed.
- Backend test suite: 8 tests passed.

## SMS split

| Partition | Rows |
|---|---:|
| Training | 3588 |
| Validation | 769 |
| Test | 769 |

After normalization, 415 exact duplicate rows and 31 additional near-duplicate rows were removed before splitting. No conflicting-label near-duplicate groups were found. 5,126 rows were retained.

Exact and near-duplicate overlap counts between train, validation, and test partitions were all empty.

## URL split

| Partition | Rows |
|---|---:|
| Training | 175400 |
| Validation | 42668 |
| Test | 36952 |

The current URL split uses a registrable-domain grouping approximation derived from raw URL hostnames. There was no domain overlap or exact URL overlap among partitions.

## PhiUSIIL label mapping

The UCI metadata reports class 1 as legitimate and class 0 as phishing. The preparation script therefore maps:

- `label = 1` to binary `0`
- `label = 0` to binary `1`

This mapping is part of the generated split report and should remain reviewable during later model work.

## Leakage exclusions

The audit identifies excluded PhiUSIIL source columns. The only source column used is `URL`, plus label and derived lexical features. It excludes identifiers and all webpage, HTTP, HTML, JavaScript, redirect, form, and external-reputation features.

## Synthetic dataset status

The template is present, but its authoring requirement is intentionally incomplete until 100 or more India-style examples are written and labelled. The validator currently reports 0 rows and must not be interpreted as a passing synthetic evaluation.

No synthetic message was used for training or threshold selection.
