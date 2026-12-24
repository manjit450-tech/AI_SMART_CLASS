import json
import csv
import time
from datetime import datetime
from pathlib import Path

from google import genai


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = PROJECT_ROOT / "backend" / ".env"
OUTPUT_DIR = PROJECT_ROOT / "evaluation"

MODEL = "gemini-3.5-flash-lite"
DELAY_SECONDS = 5

PUNJABI_RULES = """
ਤੁਸੀਂ ਪੰਜਾਬੀ ਭਾਸ਼ਾ ਦੇ ਮਾਹਿਰ ਅਧਿਆਪਕ ਹੋ।
ਸਾਰਾ ਜਵਾਬ ਸਿਰਫ਼ ਪੰਜਾਬੀ ਦੀ ਗੁਰਮੁਖੀ ਲਿਪੀ ਵਿੱਚ ਲਿਖੋ।

ਸਖ਼ਤ ਭਾਸ਼ਾ ਨਿਯਮ:
1. ਦੇਵਨਾਗਰੀ, ਬੰਗਾਲੀ ਜਾਂ ਕਿਸੇ ਹੋਰ ਲਿਪੀ ਦੇ ਅੱਖਰ ਬਿਲਕੁਲ ਨਾ ਵਰਤੋ।
2. ਹਿੰਦੀ ਦੇ ਸ਼ਬਦਾਂ ਦੀ ਥਾਂ ਸਹੀ ਅਤੇ ਕੁਦਰਤੀ ਪੰਜਾਬੀ ਸ਼ਬਦ ਵਰਤੋ।
3. ਵਿਗਿਆਨਕ ਸ਼ਬਦਾਂ ਦੀ ਸਹੀ ਪੰਜਾਬੀ ਵਰਤੋਂ ਕਰੋ।
4. ਜਵਾਬ ਵਿੱਚ ਠੀਕ ਚਾਰ ਪੂਰੇ ਵਾਕ ਹੋਣ।
5. ਕੋਈ ਭੂਮਿਕਾ, ਸਿਰਲੇਖ, ਨੰਬਰਾਂ ਵਾਲੀ ਸੂਚੀ ਜਾਂ ਵਾਧੂ ਵਿਆਖਿਆ ਨਾ ਦਿਓ।
6. ਜਵਾਬ ਦੇਣ ਤੋਂ ਪਹਿਲਾਂ ਜਾਂਚੋ ਕਿ ਹਰ ਸ਼ਬਦ ਗੁਰਮੁਖੀ ਵਿੱਚ ਹੈ ਅਤੇ ਵਾਕ ਵਿਆਕਰਨ ਅਨੁਸਾਰ ਸਹੀ ਹਨ।
7. ਛੇਵੀਂ ਜਮਾਤ ਦੇ ਵਿਦਿਆਰਥੀਆਂ ਲਈ ਸੌਖੀ ਅਤੇ ਸਪੱਸ਼ਟ ਭਾਸ਼ਾ ਵਰਤੋ।
8. ਵਿਗਿਆਨਕ ਤੱਥ ਸਹੀ ਹੋਣ ਅਤੇ ਕੋਈ ਗਲਤ ਜਾਣਕਾਰੀ ਨਾ ਹੋਵੇ।

ਸਿਰਫ਼ ਮੰਗਿਆ ਗਿਆ ਜਵਾਬ ਦਿਓ।
"""

QUESTIONS = [
    {
        "question_id": "Q01",
        "topic": "ਪਾਚਨ ਪ੍ਰਣਾਲੀ",
        "question": (
            "ਛੇਵੀਂ ਜਮਾਤ ਦੇ ਵਿਦਿਆਰਥੀਆਂ ਲਈ ਮਨੁੱਖੀ ਪਾਚਨ ਪ੍ਰਣਾਲੀ ਬਾਰੇ "
            "ਸਮਝਾਓ। ਭੋਜਨ ਦੇ ਮੂੰਹ ਤੋਂ ਸ਼ੁਰੂ ਹੋਣ, ਭੋਜਨ ਨਲੀ, ਪੇਟ ਅਤੇ "
            "ਛੋਟੀ ਆਂਦਰ ਦੀ ਭੂਮਿਕਾ ਬਾਰੇ ਦੱਸੋ।"
        ),
    },
    {
        "question_id": "Q02",
        "topic": "ਬਲ ਅਤੇ ਗਤੀ",
        "question": (
            "ਛੇਵੀਂ ਜਮਾਤ ਦੇ ਵਿਦਿਆਰਥੀਆਂ ਲਈ ਬਲ ਅਤੇ ਗਤੀ ਬਾਰੇ ਸਮਝਾਓ। "
            "ਦੱਸੋ ਕਿ ਬਲ ਕਿਸੇ ਵਸਤੂ ਨੂੰ ਕਿਵੇਂ ਧੱਕ ਸਕਦਾ ਜਾਂ ਖਿੱਚ ਸਕਦਾ ਹੈ "
            "ਅਤੇ ਇਸ ਨਾਲ ਵਸਤੂ ਦੀ ਗਤੀ ਜਾਂ ਦਿਸ਼ਾ ਕਿਵੇਂ ਬਦਲ ਸਕਦੀ ਹੈ।"
        ),
    },
    {
        "question_id": "Q03",
        "topic": "ਸੂਰਜੀ ਮੰਡਲ",
        "question": (
            "ਛੇਵੀਂ ਜਮਾਤ ਦੇ ਵਿਦਿਆਰਥੀਆਂ ਲਈ ਸੂਰਜੀ ਮੰਡਲ ਬਾਰੇ ਸਮਝਾਓ। "
            "ਸੂਰਜ, ਅੱਠ ਗ੍ਰਹਿਆਂ ਅਤੇ ਧਰਤੀ ਦੀ ਸੂਰਜ ਦੁਆਲੇ ਪਰਿਕਰਮਾ ਬਾਰੇ ਦੱਸੋ।"
        ),
    },
]


def load_api_key():
    if not ENV_FILE.exists():
        raise FileNotFoundError(
            f"Environment file not found: {ENV_FILE}"
        )

    for line in ENV_FILE.read_text(
        encoding="utf-8-sig"
    ).splitlines():
        line = line.strip()

        if line.startswith("GEMINI_API_KEY="):
            key = line.split("=", 1)[1].strip().strip('"').strip("'")
            if key:
                return key

    raise RuntimeError(
        "GEMINI_API_KEY was not found in backend/.env"
    )


def build_prompt(question):
    return (
        PUNJABI_RULES
        + "\n\nਵਿਗਿਆਨ ਦਾ ਵਿਸ਼ਾ: "
        + question["topic"]
        + "\nਸਵਾਲ: "
        + question["question"]
    )


def main():
    print("\n--- EXTENDED PUNJABI GURMUKHI EVALUATION ---")
    print(f"Model: {MODEL}")
    print(f"Questions: {len(QUESTIONS)}")
    print(f"Delay between requests: {DELAY_SECONDS} seconds")
    print("A separate set of result files will be created.")
    print("This sends requests to the Gemini API.")
    print("It does not verify billing status or guarantee free usage.")

    confirmation = input("\nType RUN to start: ").strip()

    if confirmation != "RUN":
        print("Evaluation cancelled. No API requests were sent.")
        return

    api_key = load_api_key()
    client = genai.Client(api_key=api_key)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    jsonl_path = OUTPUT_DIR / (
        f"punjabi_extended_evaluation_{timestamp}.jsonl"
    )
    csv_path = OUTPUT_DIR / (
        f"punjabi_extended_evaluation_{timestamp}.csv"
    )

    results = []

    for index, question in enumerate(QUESTIONS, start=1):
        print(
            f"\n[{index}/{len(QUESTIONS)}] {question['topic']}"
        )

        record = {
            "language": "Punjabi",
            "question_id": question["question_id"],
            "topic": question["topic"],
            "model": MODEL,
            "prompt": build_prompt(question),
            "response": "",
            "status": "error",
            "error": "",
        }

        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=record["prompt"],
            )

            text = response.text

            if not text or not text.strip():
                raise ValueError("The model returned an empty response.")

            record["response"] = text.strip()
            record["status"] = "success"

            print("  Response received.")

        except Exception as exc:
            record["error"] = f"{type(exc).__name__}: {exc}"
            print(f"  Request failed: {type(exc).__name__}")

        results.append(record)

        # Save each result immediately.
        with jsonl_path.open(
            "a", encoding="utf-8"
        ) as file:
            file.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )

        if index < len(QUESTIONS):
            time.sleep(DELAY_SECONDS)

    fields = [
        "language",
        "question_id",
        "topic",
        "model",
        "prompt",
        "response",
        "status",
        "error",
    ]

    with csv_path.open(
        "w", newline="", encoding="utf-8-sig"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(results)

    successful = sum(
        record["status"] == "success"
        for record in results
    )

    print("\n--- EXTENDED EVALUATION FINISHED ---")
    print(f"Successful responses: {successful}/{len(QUESTIONS)}")
    print(f"JSONL results: {jsonl_path}")
    print(f"CSV results: {csv_path}")


if __name__ == "__main__":
    main()
