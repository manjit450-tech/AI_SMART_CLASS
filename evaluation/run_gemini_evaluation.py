import os
import csv
import json
import time
from pathlib import Path
from datetime import datetime
from google import genai

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = PROJECT_ROOT / "backend" / ".env"
OUTPUT_DIR = PROJECT_ROOT / "evaluation"

MODEL = "gemini-3.5-flash-lite"
DELAY_SECONDS = 5

QUESTIONS = {
    "English": [
        ("Q01", "Photosynthesis", "Explain photosynthesis to a class 6 student in exactly four simple sentences. Include sunlight, water, carbon dioxide, chlorophyll, glucose and oxygen."),
        ("Q02", "Water cycle", "Explain the water cycle to a class 6 student in exactly four simple sentences. Include evaporation, condensation, clouds and precipitation."),
        ("Q03", "States of matter", "Explain the three states of matter to a class 6 student in exactly four simple sentences. Include solids, liquids, gases and one example of each."),
        ("Q04", "Gravity", "Explain gravity to a class 6 student in exactly four simple sentences. Include why objects fall towards Earth and one everyday example."),
        ("Q05", "Plant roots", "Explain the functions of plant roots to a class 6 student in exactly four simple sentences. Include water absorption, minerals and anchoring."),
        ("Q06", "Human breathing", "Explain human breathing to a class 6 student in exactly four simple sentences. Include lungs, oxygen, carbon dioxide and the role of breathing."),
        ("Q07", "Food chain", "Explain a food chain to a class 6 student in exactly four simple sentences. Include producers, consumers and a correct example."),
        ("Q08", "Magnets", "Explain magnets to a class 6 student in exactly four simple sentences. Include poles, attraction, repulsion and one example."),
        ("Q09", "Day and night", "Explain why day and night occur to a class 6 student in exactly four simple sentences. Include Earth's rotation and sunlight."),
        ("Q10", "Electricity safety", "Give a class 6 student exactly four simple sentences about electrical safety. Include wet hands, sockets, damaged wires and adult help.")
    ],
    "Hindi": [
        ("Q01", "प्रकाश संश्लेषण", "कक्षा 6 के विद्यार्थी को प्रकाश संश्लेषण सरल और शुद्ध हिंदी में ठीक चार वाक्यों में समझाइए। सूर्य का प्रकाश, पानी, कार्बन डाइऑक्साइड, क्लोरोफिल, ग्लूकोज़ और ऑक्सीजन का उल्लेख करें।"),
        ("Q02", "जल चक्र", "कक्षा 6 के विद्यार्थी को जल चक्र सरल हिंदी में ठीक चार वाक्यों में समझाइए। वाष्पीकरण, संघनन, बादल और वर्षा का उल्लेख करें।"),
        ("Q03", "पदार्थ की अवस्थाएँ", "कक्षा 6 के विद्यार्थी को पदार्थ की तीन अवस्थाएँ ठीक चार सरल हिंदी वाक्यों में समझाइए। ठोस, द्रव, गैस और प्रत्येक का एक उदाहरण दें।"),
        ("Q04", "गुरुत्वाकर्षण", "कक्षा 6 के विद्यार्थी को गुरुत्वाकर्षण ठीक चार सरल हिंदी वाक्यों में समझाइए। वस्तुएँ पृथ्वी की ओर क्यों गिरती हैं और इसका एक उदाहरण दें।"),
        ("Q05", "पौधों की जड़ें", "कक्षा 6 के विद्यार्थी को पौधों की जड़ों के कार्य ठीक चार सरल हिंदी वाक्यों में समझाइए। पानी का अवशोषण, खनिज और पौधे को सहारा देने का उल्लेख करें।"),
        ("Q06", "मानव श्वसन", "कक्षा 6 के विद्यार्थी को मानव श्वसन ठीक चार सरल हिंदी वाक्यों में समझाइए। फेफड़े, ऑक्सीजन, कार्बन डाइऑक्साइड और साँस लेने की भूमिका बताइए।"),
        ("Q07", "खाद्य श्रृंखला", "कक्षा 6 के विद्यार्थी को खाद्य श्रृंखला ठीक चार सरल हिंदी वाक्यों में समझाइए। उत्पादक, उपभोक्ता और एक सही उदाहरण शामिल करें।"),
        ("Q08", "चुंबक", "कक्षा 6 के विद्यार्थी को चुंबक ठीक चार सरल हिंदी वाक्यों में समझाइए। ध्रुव, आकर्षण, प्रतिकर्षण और एक उदाहरण शामिल करें।"),
        ("Q09", "दिन और रात", "कक्षा 6 के विद्यार्थी को दिन और रात होने का कारण ठीक चार सरल हिंदी वाक्यों में समझाइए। पृथ्वी के घूर्णन और सूर्य के प्रकाश का उल्लेख करें।"),
        ("Q10", "बिजली की सुरक्षा", "कक्षा 6 के विद्यार्थी के लिए बिजली की सुरक्षा पर ठीक चार सरल हिंदी वाक्य लिखिए। गीले हाथ, बिजली के सॉकेट, खराब तार और बड़ों की मदद का उल्लेख करें।")
    ],
    "Punjabi": [
        ("Q01", "ਪ੍ਰਕਾਸ਼ ਸੰਸ਼ਲੇਸ਼ਣ", "ਕਲਾਸ 6 ਦੇ ਵਿਦਿਆਰਥੀ ਨੂੰ ਪ੍ਰਕਾਸ਼ ਸੰਸ਼ਲੇਸ਼ਣ ਬਾਰੇ ਸੌਖੀ ਅਤੇ ਸ਼ੁੱਧ ਪੰਜਾਬੀ (ਗੁਰਮੁਖੀ) ਵਿੱਚ ਠੀਕ ਚਾਰ ਵਾਕਾਂ ਵਿੱਚ ਸਮਝਾਓ। ਸੂਰਜ ਦੀ ਰੌਸ਼ਨੀ, ਪਾਣੀ, ਕਾਰਬਨ ਡਾਈਆਕਸਾਈਡ, ਕਲੋਰੋਫਿਲ, ਗਲੂਕੋਜ਼ ਅਤੇ ਆਕਸੀਜਨ ਦਾ ਜ਼ਿਕਰ ਕਰੋ।"),
        ("Q02", "ਜਲ ਚੱਕਰ", "ਕਲਾਸ 6 ਦੇ ਵਿਦਿਆਰਥੀ ਨੂੰ ਜਲ ਚੱਕਰ ਬਾਰੇ ਸੌਖੀ ਪੰਜਾਬੀ ਵਿੱਚ ਠੀਕ ਚਾਰ ਵਾਕਾਂ ਵਿੱਚ ਸਮਝਾਓ। ਵਾਸ਼ਪੀਕਰਨ, ਸੰਘਣਨ, ਬੱਦਲ ਅਤੇ ਮੀਂਹ ਦਾ ਜ਼ਿਕਰ ਕਰੋ।"),
        ("Q03", "ਪਦਾਰਥ ਦੀਆਂ ਅਵਸਥਾਵਾਂ", "ਕਲਾਸ 6 ਦੇ ਵਿਦਿਆਰਥੀ ਨੂੰ ਪਦਾਰਥ ਦੀਆਂ ਤਿੰਨ ਅਵਸਥਾਵਾਂ ਬਾਰੇ ਸੌਖੀ ਪੰਜਾਬੀ ਵਿੱਚ ਠੀਕ ਚਾਰ ਵਾਕਾਂ ਵਿੱਚ ਸਮਝਾਓ। ਠੋਸ, ਤਰਲ, ਗੈਸ ਅਤੇ ਹਰ ਇੱਕ ਦੀ ਇੱਕ ਉਦਾਹਰਨ ਦਿਓ।"),
        ("Q04", "ਗੁਰੂਤਾਕਰਸ਼ਣ", "ਕਲਾਸ 6 ਦੇ ਵਿਦਿਆਰਥੀ ਨੂੰ ਗੁਰੂਤਾਕਰਸ਼ਣ ਬਾਰੇ ਸੌਖੀ ਪੰਜਾਬੀ ਵਿੱਚ ਠੀਕ ਚਾਰ ਵਾਕਾਂ ਵਿੱਚ ਸਮਝਾਓ। ਵਸਤੂਆਂ ਧਰਤੀ ਵੱਲ ਕਿਉਂ ਡਿੱਗਦੀਆਂ ਹਨ ਅਤੇ ਇੱਕ ਰੋਜ਼ਾਨਾ ਉਦਾਹਰਨ ਦਿਓ।"),
        ("Q05", "ਪੌਦਿਆਂ ਦੀਆਂ ਜੜ੍ਹਾਂ", "ਕਲਾਸ 6 ਦੇ ਵਿਦਿਆਰਥੀ ਨੂੰ ਪੌਦਿਆਂ ਦੀਆਂ ਜੜ੍ਹਾਂ ਦੇ ਕੰਮ ਸੌਖੀ ਪੰਜਾਬੀ ਵਿੱਚ ਠੀਕ ਚਾਰ ਵਾਕਾਂ ਵਿੱਚ ਸਮਝਾਓ। ਪਾਣੀ ਸੋਖਣ, ਖਣਿਜ ਪਦਾਰਥਾਂ ਅਤੇ ਪੌਦੇ ਨੂੰ ਮਿੱਟੀ ਵਿੱਚ ਮਜ਼ਬੂਤੀ ਨਾਲ ਫੜਨ ਦਾ ਜ਼ਿਕਰ ਕਰੋ।"),
        ("Q06", "ਮਨੁੱਖੀ ਸਾਹ ਪ੍ਰਣਾਲੀ", "ਕਲਾਸ 6 ਦੇ ਵਿਦਿਆਰਥੀ ਨੂੰ ਮਨੁੱਖੀ ਸਾਹ ਲੈਣ ਦੀ ਪ੍ਰਕਿਰਿਆ ਸੌਖੀ ਪੰਜਾਬੀ ਵਿੱਚ ਠੀਕ ਚਾਰ ਵਾਕਾਂ ਵਿੱਚ ਸਮਝਾਓ। ਫੇਫੜਿਆਂ, ਆਕਸੀਜਨ, ਕਾਰਬਨ ਡਾਈਆਕਸਾਈਡ ਅਤੇ ਸਾਹ ਲੈਣ ਦੀ ਭੂਮਿਕਾ ਦੱਸੋ।"),
        ("Q07", "ਭੋਜਨ ਲੜੀ", "ਕਲਾਸ 6 ਦੇ ਵਿਦਿਆਰਥੀ ਨੂੰ ਭੋਜਨ ਲੜੀ ਬਾਰੇ ਸੌਖੀ ਪੰਜਾਬੀ ਵਿੱਚ ਠੀਕ ਚਾਰ ਵਾਕਾਂ ਵਿੱਚ ਸਮਝਾਓ। ਉਤਪਾਦਕਾਂ, ਖਪਤਕਾਰਾਂ ਅਤੇ ਇੱਕ ਸਹੀ ਉਦਾਹਰਨ ਦਾ ਜ਼ਿਕਰ ਕਰੋ।"),
        ("Q08", "ਚੁੰਬਕ", "ਕਲਾਸ 6 ਦੇ ਵਿਦਿਆਰਥੀ ਨੂੰ ਚੁੰਬਕ ਬਾਰੇ ਸੌਖੀ ਪੰਜਾਬੀ ਵਿੱਚ ਠੀਕ ਚਾਰ ਵਾਕਾਂ ਵਿੱਚ ਸਮਝਾਓ। ਧਰੁਵਾਂ, ਖਿੱਚ, ਧੱਕਾ ਅਤੇ ਇੱਕ ਉਦਾਹਰਨ ਦਾ ਜ਼ਿਕਰ ਕਰੋ।"),
        ("Q09", "ਦਿਨ ਅਤੇ ਰਾਤ", "ਕਲਾਸ 6 ਦੇ ਵਿਦਿਆਰਥੀ ਨੂੰ ਦਿਨ ਅਤੇ ਰਾਤ ਕਿਉਂ ਹੁੰਦੇ ਹਨ, ਇਹ ਗੱਲ ਸੌਖੀ ਪੰਜਾਬੀ ਵਿੱਚ ਠੀਕ ਚਾਰ ਵਾਕਾਂ ਵਿੱਚ ਸਮਝਾਓ। ਧਰਤੀ ਦੇ ਘੁੰਮਣ ਅਤੇ ਸੂਰਜ ਦੀ ਰੌਸ਼ਨੀ ਦਾ ਜ਼ਿਕਰ ਕਰੋ।"),
        ("Q10", "ਬਿਜਲੀ ਦੀ ਸੁਰੱਖਿਆ", "ਕਲਾਸ 6 ਦੇ ਵਿਦਿਆਰਥੀ ਲਈ ਬਿਜਲੀ ਦੀ ਸੁਰੱਖਿਆ ਬਾਰੇ ਸੌਖੀ ਪੰਜਾਬੀ ਵਿੱਚ ਠੀਕ ਚਾਰ ਵਾਕ ਲਿਖੋ। ਗਿੱਲੇ ਹੱਥਾਂ, ਬਿਜਲੀ ਦੇ ਸਾਕਟਾਂ, ਖਰਾਬ ਤਾਰਾਂ ਅਤੇ ਵੱਡਿਆਂ ਦੀ ਮਦਦ ਲੈਣ ਦਾ ਜ਼ਿਕਰ ਕਰੋ।")
    ]
}

# Reduced evaluation: exactly 10 questions
QUESTIONS = {
    "English": QUESTIONS["English"][:4],
    "Hindi": QUESTIONS["Hindi"][:3],
    "Punjabi": QUESTIONS["Punjabi"][:3],
}

def load_api_key():
    if not ENV_FILE.exists():
        raise RuntimeError("backend/.env was not found.")

    for line in ENV_FILE.read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("GEMINI_API_KEY="):
            key = line.split("=", 1)[1].strip().strip('"').strip("'")
            if key:
                return key

    raise RuntimeError("GEMINI_API_KEY was not found in backend/.env.")

def main():
    total = sum(len(items) for items in QUESTIONS.values())

    print(f"Model: {MODEL}")
    print(f"Planned requests: {total}")
    print(f"Delay between requests: {DELAY_SECONDS} seconds")
    print("This sends prompts to the Gemini API.")
    print("It does not verify billing status or guarantee free usage.")
    confirmation = input("Type RUN to start the evaluation: ").strip()

    if confirmation != "RUN":
        print("Evaluation cancelled. No requests were sent.")
        return

    client = genai.Client(api_key=load_api_key())
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    jsonl_path = OUTPUT_DIR / f"gemini_evaluation_{timestamp}.jsonl"
    csv_path = OUTPUT_DIR / f"gemini_evaluation_{timestamp}.csv"

    records = []
    completed = 0

    with jsonl_path.open("w", encoding="utf-8") as jsonl:
        for language, questions in QUESTIONS.items():
            for question_id, topic, prompt in questions:
                completed += 1
                print(f"[{completed}/{total}] {language} - {topic}")

                record = {
                    "language": language,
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
                    record["status"] = "success" if record["response"] else "empty_response"
                except Exception as exc:
                    record["error"] = f"{type(exc).__name__}: {exc}"
                    print("  Request failed. Error recorded; continuing.")

                records.append(record)
                jsonl.write(json.dumps(record, ensure_ascii=False) + "\n")
                jsonl.flush()

                if completed < total:
                    time.sleep(DELAY_SECONDS)

    fields = [
        "language", "question_id", "topic", "model",
        "prompt", "response", "status", "error"
    ]

    with csv_path.open("w", newline="", encoding="utf-8-sig") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)

    successful = sum(1 for r in records if r["status"] == "success")
    print("\n--- EVALUATION FINISHED ---")
    print(f"Successful responses: {successful}/{total}")
    print(f"JSONL results: {jsonl_path}")
    print(f"CSV results:   {csv_path}")
    print("Review the responses before approving any model for classroom use.")

if __name__ == "__main__":
    main()
