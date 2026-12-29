"""
آزمون تستی پزشکی

اجرا:
    python3 quiz.py

افزودن سؤال شخصی:
    python3 quiz.py --add

سؤال‌ها در فایل questions.json ذخیره می‌شوند. هر کاربر می‌تواند
با دستور --add سؤال خودش را اضافه کند یا مستقیم فایل JSON را ویرایش کند.
"""

import argparse
import json
import random
from pathlib import Path


QUESTIONS_FILE = Path(__file__).with_name("questions.json")


def load_questions():
    if not QUESTIONS_FILE.exists():
        return []
    with QUESTIONS_FILE.open(encoding="utf-8") as file:
        questions = json.load(file)
    if not isinstance(questions, list):
        raise ValueError("questions.json باید یک فهرست از سؤال‌ها باشد.")
    return questions


def save_questions(questions):
    with QUESTIONS_FILE.open("w", encoding="utf-8") as file:
        json.dump(questions, file, ensure_ascii=False, indent=2)


def validate_question(question):
    options = question.get("options", [])
    answer = question.get("answer")
    return (
        bool(str(question.get("question", "")).strip())
        and isinstance(options, list)
        and len(options) >= 2
        and all(str(option).strip() for option in options)
        and isinstance(answer, int)
        and 0 <= answer < len(options)
    )


def run_quiz(questions):
    valid_questions = [q for q in questions if validate_question(q)]
    if not valid_questions:
        print("هنوز سؤال معتبری وجود ندارد. با دستور --add سؤال اضافه کن.")
        return

    random.shuffle(valid_questions)
    score = 0

    print(f"آزمون پزشکی شروع شد؛ {len(valid_questions)} سؤال داری.\n")
    for number, item in enumerate(valid_questions, start=1):
        print(f"{number}. {item['question']}")
        for index, option in enumerate(item["options"], start=1):
            print(f"   {index}) {option}")

        while True:
            choice = input("شماره پاسخ درست را وارد کن: ").strip()
            if choice.isdigit() and 1 <= int(choice) <= len(item["options"]):
                break
            print("لطفاً فقط شماره یکی از گزینه‌ها را وارد کن.")

        if int(choice) - 1 == item["answer"]:
            score += 1
            print("✅ درست است.")
        else:
            correct = item["options"][item["answer"]]
            print(f"❌ نادرست است. پاسخ درست: {correct}")

        if item.get("explanation"):
            print(f"توضیح: {item['explanation']}")
        print()

    print(f"نتیجه نهایی: {score} از {len(valid_questions)}")


def add_question(questions):
    print("سؤال شخصی خودت را وارد کن.\n")
    question = input("متن سؤال: ").strip()

    options = []
    while len(options) < 2 or input("گزینه دیگری اضافه می‌کنی؟ (بله/خیر): ").strip() == "بله":
        option = input(f"گزینه {len(options) + 1}: ").strip()
        if option:
            options.append(option)

    for index, option in enumerate(options, start=1):
        print(f"{index}) {option}")

    while True:
        answer = input("شماره گزینه درست: ").strip()
        if answer.isdigit() and 1 <= int(answer) <= len(options):
            break
        print("شماره معتبر وارد کن.")

    explanation = input("توضیح پاسخ (اختیاری): ").strip()
    new_question = {
        "question": question,
        "options": options,
        "answer": int(answer) - 1,
        "explanation": explanation,
    }

    if not validate_question(new_question):
        print("سؤال معتبر نبود و ذخیره نشد.")
        return

    questions.append(new_question)
    save_questions(questions)
    print("✅ سؤال تو به questions.json اضافه شد.")


def main():
    parser = argparse.ArgumentParser(description="آزمون تستی پزشکی")
    parser.add_argument("--add", action="store_true", help="افزودن سؤال شخصی")
    parser.add_argument("--list", action="store_true", help="نمایش تعداد سؤال‌ها")
    args = parser.parse_args()

    questions = load_questions()
    if args.add:
        add_question(questions)
    elif args.list:
        print(f"تعداد سؤال‌ها: {len(questions)}")
    else:
        run_quiz(questions)


if __name__ == "__main__":
    main()
