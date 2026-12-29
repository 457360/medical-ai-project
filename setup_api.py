"""
راه‌اندازی آسان API رایگان Cloudflare Workers AI

اجرا:
    python3 setup_api.py

برنامه از کاربر Account ID و توکن Cloudflare را می‌گیرد، آن‌ها را فقط
در فایل محلی .env ذخیره می‌کند و اتصال را آزمایش می‌کند.
توکن نباید در گیت‌هاب منتشر شود؛ فایل .env در .gitignore قرار دارد.
"""

import getpass
import json
import os
import stat
import urllib.error
import urllib.request
from pathlib import Path


ENV_FILE = Path(__file__).with_name(".env")
DEFAULT_MODEL = "@cf/meta/llama-3.1-8b-instruct"


def save_env(account_id, token, model):
    base_url = (
        "https://api.cloudflare.com/client/v4/accounts/"
        f"{account_id}/ai/v1"
    )
    content = (
        f"LLM_API_KEY={token}\n"
        f"LLM_MODEL={model}\n"
        f"LLM_BASE_URL={base_url}\n"
    )
    ENV_FILE.write_text(content, encoding="utf-8")
    try:
        os.chmod(ENV_FILE, stat.S_IRUSR | stat.S_IWUSR)
    except OSError:
        pass
    return base_url


def test_connection(base_url, token, model):
    payload = json.dumps(
        {
            "model": model,
            "messages": [
                {"role": "user", "content": "فقط بگو: اتصال برقرار است"}
            ],
        }
    ).encode("utf-8")

    request = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            result = json.load(response)
        return result["choices"][0]["message"]["content"].strip()
    except urllib.error.HTTPError as error:
        details = error.read().decode("utf-8", errors="ignore")[:500]
        raise RuntimeError(f"خطای HTTP {error.code}: {details}") from error
    except Exception as error:
        raise RuntimeError(str(error)) from error


def main():
    print("راه‌اندازی Cloudflare Workers AI\n")
    print("۱. وارد حساب Cloudflare شو.")
    print("۲. از بخش API Tokens یک توکن با دسترسی Workers AI بساز.")
    print("۳. Account ID و توکن را اینجا وارد کن.\n")
    print("توکن هنگام تایپ دیده نمی‌شود و فقط در فایل محلی .env ذخیره می‌شود.\n")

    account_id = input("Cloudflare Account ID: ").strip()
    token = getpass.getpass("Cloudflare API Token: ").strip()
    model = input(f"نام مدل [{DEFAULT_MODEL}]: ").strip() or DEFAULT_MODEL

    if not account_id or not token:
        print("Account ID و توکن نباید خالی باشند؛ چیزی ذخیره نشد.")
        return

    base_url = save_env(account_id, token, model)
    print("\nتنظیمات در .env ذخیره شد. در حال آزمایش اتصال...")

    try:
        answer = test_connection(base_url, token, model)
    except RuntimeError as error:
        print(f"❌ اتصال آزمایش نشد: {error}")
        print("Account ID، توکن و دسترسی Workers AI را بررسی کن و دوباره اجرا کن.")
        return

    print(f"✅ پاسخ مدل: {answer}")
    print("\nحالا چت‌بات پزشکی را اجرا کن:")
    print("python3 medical_qa.py")


if __name__ == "__main__":
    main()
