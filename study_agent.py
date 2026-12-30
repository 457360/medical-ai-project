"""ایجنت آموزشی پروژه هوش مصنوعی پزشکی.

ایجنت در چند قدم کار می‌کند:
۱. موضوع را می‌گیرد و برنامه مطالعه می‌سازد.
۲. از پایگاه دانش توضیح کوتاه می‌دهد.
۳. آزمون می‌گیرد.
۴. اشتباه‌ها را پیدا می‌کند.
۵. بر اساس نتیجه، قدم بعدی مطالعه را پیشنهاد می‌دهد.

اجرا:
    python3 study_agent.py
    python3 study_agent.py --topic قلب
"""

import argparse
import json
import random
from pathlib import Path

BASE = Path(__file__).parent
QUESTIONS_FILE = BASE / "questions.json"
KNOWLEDGE_FILE = BASE / "knowledge_base.json"
PROGRESS_FILE = BASE / "study_progress.json"


def load_json(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def related_items(topic, items):
    topic = topic.strip().lower()
    if not topic:
        return items
    related = []
    for item in items:
        text = json.dumps(item, ensure_ascii=False).lower()
        if topic in text:
            related.append(item)
    return related or items


def make_plan(topic, knowledge):
    explanations = related_items(topic, knowledge)[:3]
    steps = [
        f"۱. مفهوم اصلی «{topic}» را با یک توضیح ساده یاد بگیر.",
        "۲. از خودت یک سؤال بپرس و بدون نگاه‌کردن جواب بده.",
        "۳. آزمون کوتاه را انجام بده.",
        "۴. فقط بخش‌هایی را دوباره بخوان که در آزمون اشتباه زدی.",
    ]
    return steps, explanations


def run_quiz(questions, answers=None):
    score = 0
    mistakes = []
    for index, item in enumerate(questions, 1):
        print(f"\nسؤال {index}: {item['question']}")
        for number, option in enumerate(item["options"], 1):
            print(f"{number}. {option}")
        if answers is None:
            raw = input("شماره گزینه: ").strip()
            try:
                choice = int(raw) - 1
            except ValueError:
                choice = -1
        else:
            choice = answers[index - 1] if index - 1 < len(answers) else -1

        if choice == item["answer"]:
            score += 1
            print("✅ درست است.")
        else:
            print(f"❌ نادرست است. پاسخ درست: {item['options'][item['answer']]}")
            print(item.get("explanation", ""))
            mistakes.append(item)
    return score, mistakes


def next_step(topic, score, total, mistakes):
    if total == 0:
        return "اول چند سؤال به آزمون اضافه کن."
    ratio = score / total
    if ratio == 1:
        return f"آفرین؛ «{topic}» را خوب یاد گرفتی. حالا یک موضوع سخت‌تر انتخاب کن."
    if ratio >= 0.7:
        topics = "، ".join(item["question"] for item in mistakes[:2])
        return f"نزدیک شدی. فقط این بخش‌ها را دوباره بخوان: {topics}"
    return f"اشکالی ندارد. اول توضیح‌های «{topic}» را دوباره بخوان و بعد آزمون کوتاه‌تری بده."


def save_progress(topic, score, total, mistakes):
    progress = load_json(PROGRESS_FILE, [])
    progress.append({
        "topic": topic,
        "score": score,
        "total": total,
        "mistakes": [item["question"] for item in mistakes],
    })
    PROGRESS_FILE.write_text(
        json.dumps(progress, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def main():
    parser = argparse.ArgumentParser(description="ایجنت آموزشی پزشکی")
    parser.add_argument("--topic", help="موضوع مطالعه")
    parser.add_argument("--count", type=int, default=5, help="تعداد سؤال آزمون")
    args = parser.parse_args()

    topic = args.topic or input("چه موضوعی می‌خواهی یاد بگیری؟ ").strip() or "پزشکی"
    questions = load_json(QUESTIONS_FILE, [])
    knowledge = load_json(KNOWLEDGE_FILE, [])

    print(f"\n🤖 ایجنت آموزشی برای موضوع «{topic}»\n")
    steps, explanations = make_plan(topic, knowledge)
    print("برنامه مطالعه:")
    print("\n".join(steps))

    if explanations:
        print("\nتوضیح کوتاه:")
        for item in explanations:
            print(f"- {item['question']} {item['answer']}")

    selected = related_items(topic, questions)
    random.shuffle(selected)
    selected = selected[: max(1, min(args.count, len(selected)))]

    print("\nحالا آزمون کوتاه شروع می‌شود.")
    score, mistakes = run_quiz(selected)
    print(f"\nنتیجه: {score} از {len(selected)}")
    print("قدم بعدی:", next_step(topic, score, len(selected), mistakes))
    save_progress(topic, score, len(selected), mistakes)
    print("پیشرفتت در study_progress.json ذخیره شد.")


if __name__ == "__main__":
    main()
