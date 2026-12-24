
import csv
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent

INPUT_FILES = [
    ROOT / "gemini_evaluation_20261224_112525.jsonl",
    ROOT / "punjabi_gurmukhi_retest_20261224_114336.jsonl",
    ROOT / "punjabi_extended_evaluation_20261224_115050.jsonl",
]

OUTPUT_JSON = ROOT / "punjabi_validation_correction_report.json"
OUTPUT_CSV = ROOT / "punjabi_validation_correction_report.csv"

# Only exact, reviewed word replacements are allowed.
# These replacements operate on a copy, never on source files.

def u(*points):
    return "".join(chr(point) for point in points)


CORRECTIONS = {
    u(0x0A32, 0x0932, 0x093F, 0x0916, 0x0A47):
        u(0x0A32, 0x0A3F, 0x0A16, 0x0A47),

    u(0x0A20, 0x0A70, 0x0921, 0x0940):
        u(0x0A20, 0x0A70, 0x0A22, 0x0A40),

    u(0x0A35, 0x0A3E, 0x0A2A, 0x09B8):
        u(0x0A35, 0x0A3E, 0x0A2A, 0x0A38),

    u(0x0A38, 0x0A39, 0x0A3E, 0x0A07, 0x0924, 0x093E):
        u(0x0A2E, 0x0A26, 0x0A26),

    u(0x0A28, 0x0A3F, 0x0A38, 0x0A3C, 0x0A1A, 0x093F, 0x0924):
        u(0x0A28, 0x0A3F, 0x0A38, 0x0A3C, 0x0A1A, 0x0A3F, 0x0A24),
}


PUNCTUATION = ".,!?;:()[]{}\"'??"


def is_gurmukhi_letter_or_mark(char):
    category = unicodedata.category(char)
    return (
        category.startswith(("L", "M"))
        and not (0x0A00 <= ord(char) <= 0x0A7F)
    )


def inspect_text(text):
    issues = []

    for match in re.finditer(r"\S+", text):
        token = match.group()
        word = token.strip(PUNCTUATION)

        for index, char in enumerate(token):
            if is_gurmukhi_letter_or_mark(char):
                issues.append({
                    "word": word,
                    "character": char,
                    "unicode": f"U+{ord(char):04X}",
                    "unicode_name": unicodedata.name(char, "UNKNOWN"),
                    "character_position_in_word": index + 1,
                })

    return issues


def correct_copy(text):
    candidate = text
    replacements = []

    # Exact Unicode substring replacement.
    # Avoid regex word boundaries because Gurmukhi combining
    # marks can be treated differently by Unicode regex rules.
    for wrong, right in CORRECTIONS.items():
        count = candidate.count(wrong)

        if count:
            candidate = candidate.replace(wrong, right)
            replacements.append({
                "original_word": wrong,
                "replacement": right,
                "count": count,
            })

    return candidate, replacements


def main():
    records = []

    for source in INPUT_FILES:
        if not source.exists():
            print(f"WARNING: Missing input file: {source.name}")
            continue

        with source.open("r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, 1):
                if not line.strip():
                    continue

                record = json.loads(line)

                language = str(record.get("language", "")).strip().lower()
                if language and language not in ("punjabi", "pa"):
                    continue

                response = record.get("response", "")
                if not isinstance(response, str) or not response.strip():
                    continue

                original_issues = inspect_text(response)
                corrected_copy, replacements = correct_copy(response)
                corrected_issues = inspect_text(corrected_copy)

                if not original_issues:
                    status = "PASS_NO_CORRECTION_NEEDED"
                    accepted_response = response
                elif not corrected_issues:
                    status = "PASS_CORRECTED_COPY"
                    accepted_response = corrected_copy
                else:
                    status = "FAIL_KEEP_ORIGINAL"
                    accepted_response = response

                records.append({
                    "source_file": source.name,
                    "source_line": line_number,
                    "topic": record.get("topic", ""),
                    "original_response": response,
                    "original_issue_count": len(original_issues),
                    "original_issues": original_issues,
                    "corrections_applied": replacements,
                    "corrected_response": corrected_copy,
                    "remaining_issue_count": len(corrected_issues),
                    "remaining_issues": corrected_issues,
                    "status": status,
                    "accepted_response": accepted_response,
                })

    OUTPUT_JSON.write_text(
        json.dumps(records, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    with OUTPUT_CSV.open("w", newline="", encoding="utf-8-sig") as file:
        fields = [
            "source_file",
            "source_line",
            "topic",
            "original_issue_count",
            "original_issues",
            "corrections_applied",
            "remaining_issue_count",
            "remaining_issues",
            "status",
        ]

        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()

        for record in records:
            row = {key: record[key] for key in fields}
            for key in ("original_issues", "corrections_applied", "remaining_issues"):
                row[key] = json.dumps(row[key], ensure_ascii=False)
            writer.writerow(row)

    print("\n--- OFFLINE PUNJABI VALIDATION ---")
    print("Punjabi responses analysed:", len(records))

    for status in (
        "PASS_NO_CORRECTION_NEEDED",
        "PASS_CORRECTED_COPY",
        "FAIL_KEEP_ORIGINAL",
    ):
        count = sum(record["status"] == status for record in records)
        print(f"{status}: {count}")

    print("\n--- CHARACTER-LEVEL ISSUES ---")
    for record in records:
        if record["original_issues"]:
            print(
                f"\n{record['topic']} | "
                f"{record['source_file']} | "
                f"{record['status']}"
            )

            for issue in record["original_issues"]:
                print(
                    f"  Word: {issue['word']} | "
                    f"Character: {issue['character']} | "
                    f"{issue['unicode']} | "
                    f"{issue['unicode_name']}"
                )

            if record["corrections_applied"]:
                print("  Corrections:", record["corrections_applied"])

            if record["remaining_issues"]:
                print("  Remaining issues:", record["remaining_issues"])

    print("\n--- REPORT FILES ---")
    print(OUTPUT_JSON)
    print(OUTPUT_CSV)
    print("\nOriginal evaluation files were not modified.")


if __name__ == "__main__":
    main()
