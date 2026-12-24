import json
import csv
import re
import unicodedata
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent

EVALUATIONS = [
    {
        "name": "Original 10-question evaluation",
        "source": ROOT / "gemini_evaluation_20261224_112525.jsonl",
        "csv": ROOT / "multilingual_quality_report.csv",
        "json": ROOT / "multilingual_quality_report.json",
    },
    {
        "name": "Punjabi Gurmukhi retest",
        "source": ROOT / "punjabi_gurmukhi_retest_20261224_114336.jsonl",
        "csv": ROOT / "punjabi_retest_quality_report.csv",
        "json": ROOT / "punjabi_retest_quality_report.json",
    },
    {
        "name": "Extended Punjabi evaluation",
        "source": ROOT / "punjabi_extended_evaluation_20261224_115050.jsonl",
        "csv": ROOT / "punjabi_extended_quality_report.csv",
        "json": ROOT / "punjabi_extended_quality_report.json",
    },
]


def script_counts(text):
    counts = Counter()

    for char in text:
        cp = ord(char)
        category = unicodedata.category(char)

        # Count letters and combining marks, excluding punctuation.
        if category[0] not in ("L", "M"):
            continue

        if 0x0A00 <= cp <= 0x0A7F:
            counts["Gurmukhi"] += 1
        elif 0x0900 <= cp <= 0x097F:
            counts["Devanagari"] += 1
        elif 0x0980 <= cp <= 0x09FF:
            counts["Bengali"] += 1
        elif char.isalpha() and cp < 128:
            counts["Latin"] += 1

    return counts


def sentence_count(text):
    cleaned = re.sub(r"\*\*|__|`", "", text).strip()

    lines = [
        line.strip()
        for line in cleaned.splitlines()
        if line.strip()
    ]

    numbered_lines = []

    for line in lines:
        match = re.match(r"^\s*(\d+)[.)]\s+(.+)$", line)

        if match:
            numbered_lines.append(
                (int(match.group(1)), match.group(2).strip())
            )

    if len(numbered_lines) >= 2:
        numbers = [number for number, _ in numbered_lines]

        if numbers == list(range(1, len(numbers) + 1)):
            return len(numbered_lines)

    parts = re.split(r"[.!?।॥]+", cleaned)
    return sum(bool(part.strip()) for part in parts)


def evaluate(record):
    language = record["language"]
    response = record.get("response", "")
    issues = []

    counts = script_counts(response)
    sentences = sentence_count(response)

    # Strict Punjabi check: every letter/mark must be Gurmukhi.
    non_gurmukhi = [
        char for char in response
        if unicodedata.category(char)[0] in ("L", "M")
        and not 0x0A00 <= ord(char) <= 0x0A7F
    ]

    foreign_examples = list(dict.fromkeys(non_gurmukhi))
    foreign_description = ", ".join(
        f"{char!r} (U+{ord(char):04X})"
        for char in foreign_examples[:10]
    )

    if not response.strip():
        issues.append("Empty response")

    if sentences != 4:
        issues.append(
            f"Expected 4 sentences; detected {sentences}"
        )

    if language == "Punjabi":
        if counts["Gurmukhi"] == 0:
            issues.append("No Gurmukhi characters detected")

        if non_gurmukhi:
            issues.append(
                f"Non-Gurmukhi letters/marks: {len(non_gurmukhi)} "
                f"characters; examples: {foreign_description}"
            )

    elif language == "Hindi":
        if counts["Devanagari"] == 0:
            issues.append("No Devanagari characters detected")

        if counts["Gurmukhi"]:
            issues.append(
                f"Gurmukhi contamination: "
                f"{counts['Gurmukhi']} characters"
            )

    elif language == "English":
        if counts["Latin"] == 0:
            issues.append("No Latin English text detected")

    script_issues = any(
        "contamination" in issue.lower()
        or "non-gurmukhi" in issue.lower()
        or "no " in issue.lower()
        for issue in issues
    )

    return {
        "language": language,
        "question_id": record.get("question_id", ""),
        "topic": record.get("topic", ""),
        "sentence_count": sentences,
        "gurmukhi_chars": counts["Gurmukhi"],
        "devanagari_chars": counts["Devanagari"],
        "bengali_chars": counts["Bengali"],
        "latin_chars": counts["Latin"],
        "non_gurmukhi_chars": len(non_gurmukhi),
        "non_gurmukhi_examples": foreign_description,
        "script_check": "REVIEW" if script_issues else "PASS",
        "sentence_check": "PASS" if sentences == 4 else "REVIEW",
        "overall_check": "REVIEW" if issues else "PASS",
        "issues": "; ".join(issues) if issues
                  else "No automatic issues detected",
    }


def load_records(source):
    if not source.exists():
        raise FileNotFoundError(
            f"Results file not found: {source}"
        )

    records = []

    with source.open("r", encoding="utf-8-sig") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))

    if not records:
        raise ValueError(f"No records found in {source}")

    return records


def save_report(results, output_csv, output_json):
    fields = list(results[0].keys())

    with output_csv.open(
        "w", newline="", encoding="utf-8-sig"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(results)

    with output_json.open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(results, file, ensure_ascii=False, indent=2)


def print_report(name, results, output_csv, output_json):
    print(f"\n--- {name.upper()} ---")
    print(f"Responses analysed: {len(results)}")

    for language in ["English", "Hindi", "Punjabi"]:
        subset = [
            result for result in results
            if result["language"] == language
        ]

        if not subset:
            continue

        passed = sum(
            result["overall_check"] == "PASS"
            for result in subset
        )

        print(
            f"{language}: {passed}/{len(subset)} "
            "passed automatic checks"
        )

    print("\n--- ISSUES FOUND ---")

    found_issues = False

    for result in results:
        if result["overall_check"] != "PASS":
            found_issues = True
            print(
                f"{result['language']} | {result['topic']} | "
                f"{result['issues']}"
            )

    if not found_issues:
        print("No automatic issues found.")

    print("\n--- REPORT FILES ---")
    print(output_csv)
    print(output_json)


def main():
    for evaluation in EVALUATIONS:
        records = load_records(evaluation["source"])
        results = [evaluate(record) for record in records]

        save_report(
            results,
            evaluation["csv"],
            evaluation["json"],
        )

        print_report(
            evaluation["name"],
            results,
            evaluation["csv"],
            evaluation["json"],
        )

    print(
        "\nNote: Automatic checks do not establish "
        "scientific accuracy, grammar, or teaching quality."
    )


if __name__ == "__main__":
    main()
