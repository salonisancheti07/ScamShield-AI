# Phase 7 Adversarial and Synthetic Evaluation Results

## Executed clean versus adversarial SMS test

All values use the frozen SMS validation-selected threshold `0.5576525077959392`.

| Test | Recall | FPR | PR-AUC |
|---|---:|---:|---:|
| Clean held-out | 91.4894% | 0.1481% | 97.1109% |
| Unicode look-alikes | 43.6170% | 0.0000% | 94.0291% |
| Unusual spacing | 90.4255% | 0.1481% | 97.1305% |
| Zero width | 91.4894% | 0.2963% | 97.2179% |
| Changed capitalization | 91.4894% | 0.1481% | 97.1109% |
| Misspelling | 91.4894% | 0.1481% | 97.1879% |
| Hinglish substitutions | 88.2979% | 0.1481% | 97.1433% |

Unicode look-alikes caused the largest observed recall loss: 47.872 percentage points.

### Unicode normalization and character n-gram comparison

On Unicode look-alike transformed SMS test messages:

- Word-only model on raw transformed text: 35.1064% recall.
- Word-only model after the app's NFKC/zero-width normalization: 35.1064% recall.
- Combined word+character model after normalization: 43.6170% recall.

NFKC normalization does not map Cyrillic homoglyphs back to Latin characters. Character n-grams improved the measured recall in this test, but robustness remains inadequate.

## Legitimate keyword examples

Three held-out legitimate messages containing bank, OTP, refund or KYC-related keywords were checked. They produced zero false positives.

This is only a standard-dataset keyword check, not a substitute for the manually authored India-style bank and OTP dataset.

## URL clean versus obfuscated Unicode

Both results use the frozen URL validation-selected threshold `0.8586401130420312`.

| Test | Recall | FPR | PR-AUC |
|---|---:|---:|---:|
| Clean held-out | 93.4071% | 0.02146% | 99.7486% |
| Unicode-look-alike host | 93.1946% | 0.02146% | 99.7467% |

## India-style synthetic dataset

The dataset remains pending. The template has 0 rows, so the validator fails the required 100-row minimum and `standard_vs_india_comparison` is not executed.

The synthetic script does not generate any messages. It can evaluate a valid user-authored dataset later without re-fitting models or changing thresholds.
