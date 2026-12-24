from collections import Counter

SUPPORTED_LANGUAGES = {
    "punjabi": {
        "name": "Punjabi",
        "script": "Gurmukhi"
    },
    "hindi": {
        "name": "Hindi",
        "script": "Devanagari"
    },
    "english": {
        "name": "English",
        "script": "Latin"
    }
}


def detect_language(text: str) -> dict:
    counts = Counter()

    for char in text:
        code = ord(char)

        if 0x0A00 <= code <= 0x0A7F:
            counts["punjabi"] += 1

        elif 0x0900 <= code <= 0x097F:
            counts["hindi"] += 1

        elif char.isascii() and char.isalpha():
            counts["english"] += 1

    if not counts:
        return {
            "language": "unknown",
            "confidence": 0.0,
            "message": "Unable to identify the language."
        }

    detected, count = counts.most_common(1)[0]
    total = sum(counts.values())

    confidence = round(count / total, 2)

    if len(counts) > 1:
        return {
            "language": detected,
            "confidence": confidence,
            "message": "Mixed-language text detected.",
            "character_counts": dict(counts)
        }

    return {
        "language": detected,
        "confidence": confidence,
        "message": "Language detected successfully.",
        "character_counts": dict(counts)
    }


def analyze_text(text: str, target_language: str) -> dict:
    target = target_language.strip().lower()

    if target not in SUPPORTED_LANGUAGES:
        raise ValueError(
            "Unsupported language. Choose Punjabi, Hindi or English."
        )

    detected = detect_language(text)

    return {
        "input_text": text,
        "detected_language": detected["language"],
        "detection_confidence": detected["confidence"],
        "target_language": target,
        "translation_required": (
            detected["language"] != target
            and detected["language"] != "unknown"
        ),
        "detection_message": detected["message"],
        "translation_status": "not_enabled_yet"
    }
