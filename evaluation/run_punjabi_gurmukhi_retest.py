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

ਸਿਰਫ਼ ਮੰਗਿਆ ਗਿਆ ਜਵਾਬ ਦਿਓ।
"""

QUESTIONS = [
    (
        "Q01",
        "Photosynthesis",
        "ਕਲਾਸ 6 ਦੇ ਵਿਦਿਆਰਥੀ ਨੂੰ ਪ੍ਰਕਾਸ਼ ਸੰਸ਼ਲੇਸ਼ਣ ਬਾਰੇ ਸਮਝਾਓ। "
        "ਸੂਰਜ ਦੀ ਰੌਸ਼ਨੀ, ਪਾਣੀ, ਕਾਰਬਨ ਡਾਈਆਕਸਾਈਡ, ਕਲੋਰੋਫਿਲ, "
        "ਗਲੂਕੋਜ਼ ਅਤੇ ਆਕਸੀਜਨ ਦਾ ਜ਼ਿਕਰ ਕਰੋ।"
    ),
    (
        "Q02",
        "Water cycle",
        "ਕਲਾਸ 6 ਦੇ ਵਿਦਿਆਰਥੀ ਨੂੰ ਜਲ ਚੱਕਰ ਬਾਰੇ ਸਮਝਾਓ। "
        "ਵਾਸ਼ਪੀਕਰਨ, ਸੰਘਣਨ, ਬੱਦਲ ਅਤੇ ਮੀਂਹ ਦਾ ਜ਼ਿਕਰ ਕਰੋ।"
    ),
    (
        "Q03",
        "States of matter",
        "ਕਲਾਸ 6 ਦੇ ਵਿਦਿਆਰਥੀ ਨੂੰ ਪਦਾਰਥ ਦੀਆਂ ਤਿੰਨ ਅਵਸਥਾਵਾਂ ਬਾਰੇ "
        "ਸਮਝਾਓ। ਠੋਸ, ਤਰਲ, ਗੈਸ ਅਤੇ ਹਰ ਇੱਕ ਦੀ ਇੱਕ ਉਦਾਹਰਨ ਦਿਓ।"
    )
]


def load_api_key():
    if not ENV_FILE.exists():
        raise RuntimeError("backend/.env was not found.")

    for line in ENV_FILE.read_text(
        encoding="utf-8-sig"
    ).splitlines():
        if line.startswith("GEMINI_API_KEY="):
            key = line.split("=", 1)[1].strip().strip('"').strip("'")
            if key:
                return key

    raise RuntimeError("GEMINI_API_KEY was not found in backend/.env.")


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("\n--- PUNJABI GURMUKHI RETEST ---")
    print(f"Model: {MODEL}")
    print(f"Questions: {len(QUESTIONS)}")
    print(f"Delay between requests: {DELAY_SECONDS} seconds")
    print("A separate set of result files will be created.")
    print("This sends requests to the Gemini API.")
    print("It does not verify billing status or guarantee free usage.")

    confirmation = input("\nType RUN to start: ").strip()

    if confirmation != "RUN":
        print("Retest cancelled. No requests were sent.")
        return

    client = genai.Client(api_key=load_api_key())

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    jsonl_path = OUTPUT_DIR / f"punjabi_gurmukhi_retest_{timestamp}.jsonl"
    csv_path = OUTPUT_DIR / f"punjabi_gurmukhi_retest_{timestamp}.csv"

    records = []

    with jsonl_path.open("w", encoding="utf-8") as jsonl:
        for index, (question_id, topic, question) in enumerate(QUESTIONS):
            prompt = PUNJABI_RULES + "\n\n" + question

            print(f"\n[{index + 1}/{len(QUESTIONS)}] {topic}")

            record = {
                "language": "Punjabi",
                "question_id": question_id,
                "topic": topic,
                "model": MODEL,
                "prompt": prompt,
                "response": "",
                "status": "failed",
                "error": ""
            }

            try:
                response = client.models.generate_content(
                    model=MODEL,
                    contents=prompt
                )

                record["response"] = response.text or ""
                record["status"] = (
                    "success" if record["response"]
                    else "empty_response"
                )

                print("  Response received.")

            except Exception as exc:
                record["error"] = f"{type(exc).__name__}: {exc}"
                print(f"  Request failed: {type(exc).__name__}")

            records.append(record)

            jsonl.write(json.dumps(record, ensure_ascii=False) + "\n")
            jsonl.flush()

            if index < len(QUESTIONS) - 1:
                time.sleep(DELAY_SECONDS)

    fields = [
        "language", "question_id", "topic", "model",
        "prompt", "response", "status", "error"
    ]

    with csv_path.open(
        "w", newline="", encoding="utf-8-sig"
    ) as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)

    successful = sum(
        record["status"] == "success"
        for record in records
    )

    print("\n--- RETEST FINISHED ---")
    print(f"Successful responses: {successful}/{len(QUESTIONS)}")
    print(f"JSONL results: {jsonl_path}")
    print(f"CSV results: {csv_path}")


if __name__ == "__main__":
    main()
