# Punjabi Validation V2 - Verification Record

Date: 24 December 2026
Project: AI Smart Class
Status: VERIFIED

## 1. Purpose

Document the offline verification of the Punjabi Gurmukhi
script validator V2.

The validator detects letters and combining marks outside
the Gurmukhi Unicode block and applies only explicitly
reviewed word replacements.

## 2. Existing Evaluation Results

Three existing Gemini evaluation datasets were analysed.

- Total Punjabi responses: 9
- Passed without correction: 5
- Passed after correction: 4
- Failed corrections: 0
- Non-Punjabi records skipped: 7
- Missing language records: 0
- Malformed JSON lines: 0
- Missing input files: 0

## 3. Correction Verification

Four corrected copies passed the second character scan.

Reviewed corrections:

- Mixed-script photosynthesis word corrected.
- Mixed-script water-cycle words corrected.
- Mixed-script force and motion word replaced.
- Mixed-script solar-system word corrected.

All accepted corrected responses were different from
their originals and had zero remaining foreign-script
letters or marks.

## 4. Synthetic Safety Tests

Five additional tests were executed.

1. Missing language field rejected: PASS.
2. Hindi and English records rejected: PASS.
3. Unknown foreign character retains original response: PASS.
4. Known mixed-script word corrected and revalidated: PASS.
5. Clean Punjabi response remains unchanged: PASS.

Final synthetic test result: 5 passed, 0 failed.

## 5. Preservation and Integrity

- V1 source validator preserved.
- V1 backup created and verified.
- V1 source and backup SHA256 hashes matched.
- V1 and V2 analysed the same nine records.
- Original evaluation JSONL files were not modified.
- Original V1 reports were not modified.
- V2 generated separate JSON and CSV reports.
- Backend source files were not modified.
- SQLite database was not modified.
- No Gemini API requests were made during offline validation.

## 6. Verification Files

- validate_punjabi_responses.py
- validate_punjabi_responses_v1_backup.py
- validate_punjabi_responses_v2.py
- punjabi_validation_correction_report_v2.json
- punjabi_validation_correction_report_v2.csv

## 7. Limitations

This validator checks Unicode script consistency.
It does not independently establish Punjabi grammar,
naturalness, fluency, scientific accuracy, age appropriateness,
or correctness of every Punjabi vocabulary choice.

Human language and subject-matter review remains necessary.

## 8. Final Conclusion

Punjabi Validation V2 passed its syntax check,
nine-response offline evaluation, correction verification,
and five synthetic safety tests.

V1 and its backup remain preserved.

Status: VERIFIED FOR FURTHER CONTROLLED TESTING.
