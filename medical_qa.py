"""
پرسش‌وپاسخ پزشکی آموزشی

اجرای تعاملی:
    python3 medical_qa.py

پرسیدن یک سؤال:
    python3 medical_qa.py "قلب چه کاری انجام می‌دهد؟"

افزودن سؤال و جواب شخصی:
    python3 medical_qa.py --add

اگر متغیرهای محیطی LLM_API_KEY، LLM_MODEL و LLM_BASE_URL تنظیم شده باشند،
برنامه برای سؤال‌هایی که در پایگاه دانش نیستند از یک API سازگار با OpenAI
مثل Cloudflare Workers AI، Groq یا OpenRouter استفاده می‌کند.
کلید API هرگز داخل کد یا فایل‌های پروژه ذخیره نمی‌شود.

هشدار: این برنامه آموزشی است و جایگزین پزشک یا تشخیص پزشکی نیست.
"""

import argparse
import json
import os
import re
import urllib.request
from pathlib import Path


KNOWLEDGE_FILE = Path(__file__).with_name("knowledge_base.json")
ENV_FILE = Path(__file__).with_name(".env")


def load_env_file():
    """خواندن تنظیمات محلی .env بدون بازنویسی متغیرهای محیطی موجود."""
    if not ENV_FILE.exists():
        return
    for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_env_file()


def normalize(text):
    text = text.lower().replace("ي", "ی").replace("ك", "ک")
    return re.sub(r"[^\w\s]", " ", text)


def load_knowledge():
    if not KNOWLEDGE_FILE.exists():
        return []
    with KNOWLEDGE_FILE.open(encoding="utf-8") as file:
        data = json.load(file)
    return data if isinstance(data, list) else []


def save_knowledge(data):
    with KNOWLEDGE_FILE.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def find_local_answer(question, knowledge):
    normalized_question = normalize(question)
    question_words = set(normalized_question.split())
    best_item = None
    best_score = 0

    for item in knowledge:
        score = 0
        for keyword in item.get("keywords", []):
            normalized_keyword = normalize(str(keyword))
            if normalized_keyword and normalized_keyword in normalized_question:
                score += 3
            score += len(question_words & set(normalized_keyword.split()))

        saved_question_words = set(normalize(item.get("question", "")).split())
        score += len(question_words & saved_question_words)

        if score > best_score:
            best_score = score
            best_item = item

    if best_item and best_score >= 3:
        return best_item["answer"]
    return None


def ask_language_model(question):
    api_key = os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY")
    model = os.getenv("LLM_MODEL") or os.getenv("OPENAI_MODEL")
    base_url = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    if not api_key or not model:
        return None

    payload = json.dumps(
        {
            "model": model,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "تو یک دستیار آموزشی پزشکی هستی. ساده و دقیق به فارسی جواب بده. "
                        "تشخیص قطعی نده و برای علائم نگران‌کننده مراجعه به پزشک را توصیه کن."
                    ),
                },
                {"role": "user", "content": question},
            ],
        }
    ).encode("utf-8")

    request = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            result = json.load(response)
        return result["choices"][0]["message"]["content"].strip()
    except Exception as error:
        return f"اتصال به مدل زبانی انجام نشد: {error}"


def answer_question(question, knowledge):
    local_answer = find_local_answer(question, knowledge)
    if local_answer:
        return local_answer

    model_answer = ask_language_model(question)
    if model_answer:
        return model_answer

    return (
        "برای این سؤال هنوز جوابی در پایگاه دانش نیست. "
        "می‌توانی با دستور --add سؤال و جواب خودت را اضافه کنی، "
        "یا برای پاسخ آزادانه مدل زبانی را با متغیرهای محیطی وصل کنی."
    )


def add_entry(knowledge):
    print("سؤال و جواب شخصی خودت را وارد کن.\n")
    question = input("سؤال: ").strip()
    answer = input("جواب: ").strip()
    keywords_text = input("کلمه‌های کلیدی را با ویرگول جدا کن: ").strip()
    keywords = [word.strip() for word in keywords_text.split(",") if word.strip()]

    if not question or not answer:
        print("سؤال و جواب نباید خالی باشند؛ چیزی ذخیره نشد.")
        return

    knowledge.append(
        {"question": question, "keywords": keywords, "answer": answer}
    )
    save_knowledge(knowledge)
    print("✅ سؤال و جواب تو به knowledge_base.json اضافه شد.")


def main():
    parser = argparse.ArgumentParser(description="پرسش‌وپاسخ پزشکی آموزشی")
    parser.add_argument("question", nargs="*", help="سؤال پزشکی")
    parser.add_argument("--add", action="store_true", help="افزودن سؤال و جواب شخصی")
    args = parser.parse_args()

    knowledge = load_knowledge()

    if args.add:
        add_entry(knowledge)
        return

    if args.question:
        print(answer_question(" ".join(args.question), knowledge))
        return

    print("پرسش‌وپاسخ پزشکی آموزشی")
    print("سؤال را بنویس؛ برای خروج بنویس: خروج\n")
    while True:
        question = input("سؤال تو: ").strip()
        if question in {"خروج", "exit", "quit"}:
            break
        if question:
            print(answer_question(question, knowledge))
            print()


if __name__ == "__main__":
    main()
