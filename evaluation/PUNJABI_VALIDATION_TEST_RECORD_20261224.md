# Punjabi Gurmukhi Validation and Correction Test

**Date:** 24 December 2026
**Project:** AI Smart Class
**Test type:** Offline validation; no Gemini API requests

## Objective

Detect non-Gurmukhi letters and marks in Punjabi responses, identify
the affected words and Unicode characters, test corrections on a
separate copy, and retain the original response if correction fails.

## Results

- Punjabi responses analysed: 9
- Passed without correction: 5
- Passed after copy correction: 4
- Failed; original retained: 0
- Original foreign-script character occurrences: 10
- Remaining foreign-script character occurrences: 0

## Correction examples

- Mixed-script `ਲलिखੇ` corrected to `ਲਿਖੇ`.
- Mixed-script `ਠੰडी` corrected to `ਠੰਢੀ`.
- Mixed-script `ਵਾਪস` corrected to `ਵਾਪਸ`.
- Mixed-script `ਸਹਾਇता` replaced with `ਮਦਦ`.
- Mixed-script `ਨਿਸ਼ਚित` corrected to `ਨਿਸ਼ਚਿਤ`.

## Source evaluation files

- `gemini_evaluation_20261224_112525.jsonl`
- `punjabi_extended_evaluation_20261224_115050.jsonl`
- `punjabi_gurmukhi_retest_20261224_114336.jsonl`

## Safety and preservation

- Corrections were tested on separate response copies.
- Original response text was retained in the correction report.
- Accepted responses use the corrected copy only when revalidation passes.
- Original JSONL evaluation files were not modified.
- No FastAPI backend source or SQLite database was modified.
- No additional Gemini API requests were made for this offline test.

## Limitations

Passing this validator confirms that the checked response contains no
detected letters or combining marks outside the Gurmukhi Unicode block.
It does not independently establish Punjabi grammar, spelling quality,
scientific accuracy, factual correctness, or teaching quality.
Human review and broader testing are still required before production use.

## Outcome

**PASS:** All 9 responses have an accepted Gurmukhi-valid version.
Five passed unchanged and four passed after separate-copy correction.
