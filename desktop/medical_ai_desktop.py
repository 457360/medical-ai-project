"""اپلیکیشن دسکتاپ هوش مصنوعی پزشکی برای ویندوز و لینوکس.

قابلیت‌ها: چت‌بات پزشکی، توکن Cloudflare، سؤال و جواب شخصی،
آزمون پزشکی، سؤال تستی شخصی و آزمایش نمونه‌های مدل طبقه‌بندی.
برنامه آموزشی است و جایگزین پزشک نیست.
"""

import json
import math
import random
import threading
import tkinter as tk
import urllib.error
import urllib.request
from pathlib import Path
from tkinter import messagebox, simpledialog, ttk

APP_DIR = Path.home() / ".medical-ai"
CONFIG_FILE = APP_DIR / "config.json"
DATA_FILE = APP_DIR / "data.json"

DEFAULT_QUESTIONS = [
    {"question": "کدام اندام خون را در بدن پمپاژ می‌کند؟", "options": ["کبد", "قلب", "کلیه", "ریه"], "answer": 1, "explanation": "قلب خون را در رگ‌ها به گردش درمی‌آورد."},
    {"question": "انسولین در کدام اندام ساخته می‌شود؟", "options": ["لوزالمعده", "معده", "طحال", "کیسه صفرا"], "answer": 0, "explanation": "انسولین در لوزالمعده ساخته می‌شود."},
    {"question": "کدام ماده در گلبول قرمز اکسیژن را حمل می‌کند؟", "options": ["پلاسما", "هموگلوبین", "پلاکت", "فیبرین"], "answer": 1, "explanation": "هموگلوبین اکسیژن را حمل می‌کند."},
    {"question": "بزرگ‌ترین اندام بدن انسان کدام است؟", "options": ["کبد", "مغز", "پوست", "قلب"], "answer": 2, "explanation": "پوست بزرگ‌ترین اندام بدن است."},
    {"question": "بیشتر DNA سلول در کدام بخش قرار دارد؟", "options": ["هسته", "ریبوزوم", "غشای سلول", "دستگاه گلژی"], "answer": 0, "explanation": "بیشتر DNA در هسته است."},
    {"question": "دمای طبیعی بدن تقریباً چند درجه است؟", "options": ["۳۵", "۳۷", "۳۹", "۴۱"], "answer": 1, "explanation": "دمای طبیعی نزدیک ۳۷ درجه است."},
    {"question": "کدام ویتامین به جذب کلسیم کمک می‌کند؟", "options": ["A", "B12", "C", "D"], "answer": 3, "explanation": "ویتامین D به جذب کلسیم کمک می‌کند."},
    {"question": "تبادل گاز در ریه بیشتر کجا انجام می‌شود؟", "options": ["نای", "کیسه‌های هوایی", "حنجره", "برونش‌ها"], "answer": 1, "explanation": "تبادل گاز در کیسه‌های هوایی انجام می‌شود."},
    {"question": "وظیفه اصلی نورون چیست؟", "options": ["تولید هورمون", "انتقال پیام عصبی", "تصفیه خون", "ذخیره چربی"], "answer": 1, "explanation": "نورون پیام عصبی منتقل می‌کند."},
    {"question": "کدام سلول در دفاع بدن نقش مهمی دارد؟", "options": ["گلبول قرمز", "پلاکت", "گلبول سفید", "سلول چربی"], "answer": 2, "explanation": "گلبول سفید بخشی از دستگاه ایمنی است."},
]

DEFAULT_KNOWLEDGE = [
    {"question": "قلب چه کاری انجام می‌دهد؟", "keywords": ["قلب", "پمپاژ"], "answer": "قلب خون را در بدن پمپاژ می‌کند تا اکسیژن و مواد غذایی به بافت‌ها برسد."},
    {"question": "انسولین چیست؟", "keywords": ["انسولین", "قند خون"], "answer": "انسولین هورمونی است که در لوزالمعده ساخته می‌شود و قند خون را تنظیم می‌کند."},
    {"question": "گلبول قرمز چه وظیفه‌ای دارد؟", "keywords": ["گلبول قرمز", "هموگلوبین", "اکسیژن"], "answer": "گلبول قرمز با هموگلوبین اکسیژن را به بافت‌ها می‌رساند."},
    {"question": "گلبول سفید چه کاری می‌کند؟", "keywords": ["گلبول سفید", "ایمنی", "میکروب"], "answer": "گلبول سفید بخشی از دستگاه ایمنی و مبارزه با عوامل بیماری‌زاست."},
    {"question": "ریه چگونه تبادل گاز می‌کند؟", "keywords": ["ریه", "کیسه هوایی", "تبادل گاز"], "answer": "در کیسه‌های هوایی اکسیژن وارد خون و دی‌اکسید کربن خارج می‌شود."},
    {"question": "نورون چیست؟", "keywords": ["نورون", "عصب", "پیام عصبی"], "answer": "نورون سلول عصبی و منتقل‌کننده پیام‌های عصبی است."},
    {"question": "ویتامین D چه فایده‌ای دارد؟", "keywords": ["ویتامین d", "ویتامین دی", "کلسیم", "استخوان"], "answer": "ویتامین D به جذب کلسیم و سلامت استخوان کمک می‌کند."},
    {"question": "کلیه چه وظیفه‌ای دارد؟", "keywords": ["کلیه", "تصفیه خون", "ادرار"], "answer": "کلیه خون را تصفیه و مواد زائد را با ادرار دفع می‌کند."},
    {"question": "کبد چه کاری می‌کند؟", "keywords": ["کبد", "صفرا"], "answer": "کبد صفرا می‌سازد، مواد را ذخیره و پردازش می‌کند و بسیاری از مواد زیان‌آور را بی‌اثر می‌کند."},
    {"question": "DNA کجا قرار دارد؟", "keywords": ["dna", "ژن", "هسته"], "answer": "بیشتر DNA سلول در هسته قرار دارد."},
]


def load_json(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def save_json(path, data):
    APP_DIR.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


class MedicalAIApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("هوش مصنوعی پزشکی")
        self.geometry("900x650")
        self.config_data = load_json(CONFIG_FILE, {"account": "", "token": "", "model": "@cf/meta/llama-3.1-8b-instruct"})
        self.data = load_json(DATA_FILE, {"questions": DEFAULT_QUESTIONS, "knowledge": DEFAULT_KNOWLEDGE})
        self.quiz = []
        self.quiz_index = 0
        self.quiz_score = 0

        ttk.Label(self, text="هوش مصنوعی پزشکی", font=("Tahoma", 22, "bold")).pack(pady=8)
        ttk.Label(self, text="آموزشی است و جایگزین پزشک نیست").pack()
        tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True, padx=12, pady=12)
        self.chat_tab = ttk.Frame(tabs)
        self.quiz_tab = ttk.Frame(tabs)
        self.model_tab = ttk.Frame(tabs)
        self.agent_tab = ttk.Frame(tabs)
        self.settings_tab = ttk.Frame(tabs)
        tabs.add(self.chat_tab, text="چت‌بات")
        tabs.add(self.quiz_tab, text="آزمون")
        tabs.add(self.model_tab, text="مدل")
        tabs.add(self.agent_tab, text="ایجنت آموزشی")
        tabs.add(self.settings_tab, text="تنظیم API")
        self.build_chat()
        self.build_quiz()
        self.build_model()
        self.build_agent()
        self.build_settings()

    def build_chat(self):
        ttk.Label(self.chat_tab, text="سؤال پزشکی بپرس", font=("Tahoma", 16, "bold")).pack(pady=10)
        self.question_entry = ttk.Entry(self.chat_tab, font=("Tahoma", 13))
        self.question_entry.pack(fill="x", padx=20, pady=8)
        ttk.Button(self.chat_tab, text="پرسیدن", command=self.ask).pack(pady=6)
        self.answer_text = tk.Text(self.chat_tab, height=16, wrap="word", font=("Tahoma", 13))
        self.answer_text.pack(fill="both", expand=True, padx=20, pady=10)
        ttk.Button(self.chat_tab, text="افزودن سؤال و جواب شخصی", command=self.add_knowledge).pack(pady=8)

    def set_answer(self, text):
        self.answer_text.delete("1.0", "end")
        self.answer_text.insert("1.0", text)

    def ask(self):
        question = self.question_entry.get().strip()
        if not question:
            return
        self.set_answer("در حال بررسی...")
        threading.Thread(target=lambda: self.after(0, self.set_answer, self.answer_question(question)), daemon=True).start()

    def local_answer(self, question):
        q = question.lower().replace("ي", "ی").replace("ك", "ک")
        best, best_score = None, 0
        for item in self.data.get("knowledge", []):
            score = sum(3 for key in item.get("keywords", []) if key.lower() in q)
            score += sum(1 for word in item.get("question", "").split() if len(word) > 2 and word in q)
            if score > best_score:
                best, best_score = item.get("answer"), score
        return best if best_score >= 3 else None

    def answer_question(self, question):
        local = self.local_answer(question)
        if local:
            return local
        account = self.config_data.get("account", "").strip()
        token = self.config_data.get("token", "").strip()
        model = self.config_data.get("model", "@cf/meta/llama-3.1-8b-instruct").strip()
        if not account or not token:
            return "برای این سؤال در پایگاه دانش جوابی نیست. از بخش «تنظیم API» توکن Cloudflare را وارد کن یا سؤال و جواب شخصی اضافه کن."
        payload = json.dumps({
            "model": model,
            "messages": [
                {"role": "system", "content": "تو دستیار آموزشی پزشکی هستی. ساده و دقیق به فارسی جواب بده. تشخیص قطعی نده و برای علائم نگران‌کننده مراجعه به پزشک را توصیه کن."},
                {"role": "user", "content": question},
            ],
        }).encode("utf-8")
        request = urllib.request.Request(
            f"https://api.cloudflare.com/client/v4/accounts/{account}/ai/v1/chat/completions",
            data=payload,
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                result = json.load(response)
            return result["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as error:
            return f"خطای Cloudflare ({error.code}): " + error.read().decode("utf-8", errors="ignore")[:500]
        except Exception as error:
            return f"اتصال انجام نشد: {error}"

    def add_knowledge(self):
        question = simpledialog.askstring("سؤال شخصی", "سؤال را وارد کن:", parent=self)
        if not question:
            return
        answer = simpledialog.askstring("جواب شخصی", "جواب را وارد کن:", parent=self)
        if not answer:
            return
        keywords = simpledialog.askstring("کلمه‌های کلیدی", "کلمه‌های کلیدی را با ویرگول جدا کن:", parent=self) or ""
        self.data.setdefault("knowledge", []).append({
            "question": question,
            "answer": answer,
            "keywords": [key.strip() for key in keywords.split(",") if key.strip()],
        })
        save_json(DATA_FILE, self.data)
        messagebox.showinfo("ذخیره شد", "سؤال و جواب شخصی ذخیره شد.")

    def build_quiz(self):
        self.quiz_label = ttk.Label(self.quiz_tab, text="", wraplength=800, font=("Tahoma", 15, "bold"))
        self.quiz_label.pack(pady=16)
        self.quiz_buttons = []
        for _ in range(4):
            button = ttk.Button(self.quiz_tab, text="")
            button.pack(fill="x", padx=80, pady=5)
            self.quiz_buttons.append(button)
        ttk.Button(self.quiz_tab, text="شروع آزمون", command=self.start_quiz).pack(pady=12)
        ttk.Button(self.quiz_tab, text="افزودن سؤال تستی شخصی", command=self.add_quiz_question).pack(pady=4)
        self.quiz_label.config(text="برای شروع آزمون روی دکمه شروع بزن.")

    def start_quiz(self):
        self.quiz = list(self.data.get("questions", DEFAULT_QUESTIONS))
        random.shuffle(self.quiz)
        self.quiz_index = 0
        self.quiz_score = 0
        self.show_quiz_question()

    def show_quiz_question(self):
        if self.quiz_index >= len(self.quiz):
            self.quiz_label.config(text=f"نتیجه آزمون: {self.quiz_score} از {len(self.quiz)}")
            for button in self.quiz_buttons:
                button.config(text="", command=lambda: None)
            return
        item = self.quiz[self.quiz_index]
        self.quiz_label.config(text=f"سؤال {self.quiz_index + 1} از {len(self.quiz)}\n{item['question']}")
        for i, button in enumerate(self.quiz_buttons):
            button.config(text=item["options"][i], command=lambda choice=i: self.answer_quiz(choice))

    def answer_quiz(self, choice):
        item = self.quiz[self.quiz_index]
        correct = choice == item["answer"]
        if correct:
            self.quiz_score += 1
        messagebox.showinfo(
            "نتیجه",
            ("✅ درست است.\n" if correct else "❌ نادرست است.\n")
            + f"پاسخ درست: {item['options'][item['answer']]}\n{item.get('explanation', '')}",
        )
        self.quiz_index += 1
        self.show_quiz_question()

    def add_quiz_question(self):
        question = simpledialog.askstring("سؤال تستی", "متن سؤال:", parent=self)
        if not question:
            return
        options = []
        for i in range(1, 5):
            option = simpledialog.askstring("گزینه", f"گزینه {i}:", parent=self)
            if not option:
                return
            options.append(option)
        answer = simpledialog.askinteger("پاسخ درست", "شماره گزینه درست (۱ تا ۴):", minvalue=1, maxvalue=4, parent=self)
        if not answer:
            return
        explanation = simpledialog.askstring("توضیح", "توضیح پاسخ:", parent=self) or ""
        self.data.setdefault("questions", []).append({
            "question": question, "options": options, "answer": answer - 1, "explanation": explanation,
        })
        save_json(DATA_FILE, self.data)
        messagebox.showinfo("ذخیره شد", "سؤال تستی ذخیره شد.")

    def build_model(self):
        ttk.Label(self.model_tab, text="مدل طبقه‌بندی سرطان پستان", font=("Tahoma", 17, "bold")).pack(pady=14)
        ttk.Label(
            self.model_tab,
            text="مدل با ۴۵۵ نمونه آموزش دیده و روی ۱۱۴ نمونه آزمایش شده است.\nنتیجه: ۱۱۲ پاسخ درست از ۱۱۴، دقت ۹۸٫۲۵٪.\nاین بخش فقط آموزشی است و تشخیص پزشکی واقعی نیست.",
            justify="center",
        ).pack(pady=10)
        self.model_result = ttk.Label(self.model_tab, text="", font=("Tahoma", 15))
        ttk.Button(self.model_tab, text="آزمایش نمونه بدخیم", command=lambda: self.model_result.config(text=self.predict(True))).pack(pady=8)
        ttk.Button(self.model_tab, text="آزمایش نمونه خوش‌خیم", command=lambda: self.model_result.config(text=self.predict(False))).pack(pady=8)
        self.model_result.pack(pady=16)

    def predict(self, malignant_sample):
        coef = [-0.511479010884971,-0.552697753457526,-0.4762978856101167,-0.5410592418248745,-0.2124792749064497,0.6483415872660604,-0.6021029069732797,-0.7041564891955344,-0.16723272960824537,0.19973173298709188,-1.0829653362483982,0.24882301055625003,-0.5443332277221032,-0.9291040183411327,-0.1602757101854428,0.647226557630868,0.16056252377741287,-0.4437842359980606,0.3604915554196104,0.4378942605795724,-0.9476161496027721,-1.2550880416901287,-0.7632200724438888,-0.947755902762159,-0.7466248092149416,0.05551412476313124,-0.8231506462671385,-0.9536863642145667,-0.9391814052053175,-0.1872507973376586]
        mean = [14.067213186813202,19.247362637362627,91.55740659340661,648.5410989010988,0.0961674285714285,0.10386890109890125,0.08919332241758247,0.048343951648351625,0.18061802197802207,0.06281978021978024,0.39897186813186797,1.2187292307692315,2.8225501098901087,39.243747252747276,0.007083657142857148,0.025537980219780192,0.03255248263736262,0.011672782417582414,0.020778830769230764,0.003797283736263736,16.17722637362637,25.647296703296668,106.62529670329678,869.026593406594,0.13232892307692298,0.2543285714285715,0.27657819120879135,0.1139043318681319,0.2908652747252748,0.08394461538461542]
        scale = [3.4955321235941827,4.400447138909897,24.122678706966134,344.5652953047693,0.013442917175187976,0.05346281483630457,0.08165706364246943,0.038881754843920285,0.02804354432850832,0.007151546790041871,0.26753062209408573,0.5708943896891346,1.971304692835304,41.71727780747192,0.003131906542370206,0.018446428661576798,0.03233466420574473,0.006282802873055058,0.008754250377654137,0.0027770660863816504,4.764774837959009,6.2186249805106355,33.158554533605965,552.3189653547965,0.02252541611974591,0.15970617516649402,0.2156991416236691,0.06671051627934603,0.0645533960996743,0.018387481808819096]
        x = ([19.55,28.77,133.6,1207.0,0.0926,0.2063,0.1784,0.1144,0.1893,0.06232,0.8426,1.199,7.158,106.4,0.006356,0.04765,0.03863,0.01519,0.01936,0.005252,25.05,36.27,178.6,1926.0,0.1281,0.5329,0.4251,0.1941,0.2818,0.1005]
             if malignant_sample else
             [11.13,16.62,70.47,381.1,0.08151,0.03834,0.01369,0.0137,0.1511,0.06148,0.1415,0.9671,0.968,9.704,0.005883,0.006263,0.009398,0.006189,0.02009,0.002377,11.68,20.29,74.35,421.1,0.103,0.06219,0.0458,0.04044,0.2383,0.07083])
        z = 0.30220757353702854 + sum(c * ((value - m) / s) for c, value, m, s in zip(coef, x, mean, scale))
        benign_probability = 1 / (1 + math.exp(-z))
        benign = benign_probability >= 0.5
        confidence = benign_probability if benign else 1 - benign_probability
        return f"پیش‌بینی مدل: {'خوش‌خیم' if benign else 'بدخیم'}\nاطمینان مدل: {confidence * 100:.2f}٪"


    def build_agent(self):
        ttk.Label(self.agent_tab, text="ایجنت آموزشی", font=("Tahoma", 17, "bold")).pack(pady=12)
        ttk.Label(self.agent_tab, text="موضوع را وارد کن؛ ایجنت برنامه مطالعه می‌سازد، توضیح می‌دهد و بعد آزمون می‌گیرد.").pack(pady=6)
        self.agent_topic = ttk.Entry(self.agent_tab, width=60, font=("Tahoma", 13))
        self.agent_topic.pack(pady=10)
        self.agent_plan = tk.Text(self.agent_tab, height=15, wrap="word", font=("Tahoma", 13))
        ttk.Button(self.agent_tab, text="ساخت برنامه مطالعه", command=self.make_agent_plan).pack(pady=6)
        self.agent_plan.pack(fill="both", expand=True, padx=20, pady=10)
        ttk.Button(self.agent_tab, text="شروع آزمون ایجنت", command=self.start_quiz).pack(pady=8)

    def make_agent_plan(self):
        topic = self.agent_topic.get().strip() or "پزشکی"
        explanation = self.local_answer(topic)
        text = f"برنامه مطالعه «{topic}»:\n۱. مفهوم اصلی را یاد بگیر.\n۲. بدون نگاه‌کردن برای خودت توضیح بده.\n۳. آزمون کوتاه بده.\n۴. فقط اشتباه‌ها را دوباره بخوان."
        if explanation:
            text += f"\n\nتوضیح کوتاه:\n{explanation}"
        self.agent_plan.delete("1.0", "end")
        self.agent_plan.insert("1.0", text)

    def build_settings(self):
        ttk.Label(self.settings_tab, text="اتصال Cloudflare Workers AI", font=("Tahoma", 16, "bold")).pack(pady=12)
        ttk.Label(self.settings_tab, text="توکن فقط روی همین رایانه ذخیره می‌شود.").pack(pady=6)
        self.account_entry = ttk.Entry(self.settings_tab, width=70)
        self.token_entry = ttk.Entry(self.settings_tab, width=70, show="*")
        self.model_entry = ttk.Entry(self.settings_tab, width=70)
        for label, entry, key in [
            ("Cloudflare Account ID", self.account_entry, "account"),
            ("Cloudflare API Token", self.token_entry, "token"),
            ("نام مدل", self.model_entry, "model"),
        ]:
            ttk.Label(self.settings_tab, text=label).pack(pady=(12, 3))
            entry.insert(0, self.config_data.get(key, ""))
            entry.pack(padx=30)
        self.settings_status = ttk.Label(self.settings_tab, text="", wraplength=800)
        ttk.Button(self.settings_tab, text="ذخیره و آزمایش اتصال", command=self.save_settings).pack(pady=14)
        ttk.Button(self.settings_tab, text="حذف توکن از رایانه", command=self.delete_token).pack(pady=4)
        self.settings_status.pack(pady=12)

    def save_settings(self):
        self.config_data = {
            "account": self.account_entry.get().strip(),
            "token": self.token_entry.get().strip(),
            "model": self.model_entry.get().strip(),
        }
        save_json(CONFIG_FILE, self.config_data)
        self.settings_status.config(text="در حال آزمایش اتصال...")
        threading.Thread(
            target=lambda: self.after(0, self.settings_status.config, {"text": self.answer_question("فقط بگو اتصال برقرار است")}),
            daemon=True,
        ).start()

    def delete_token(self):
        self.config_data["token"] = ""
        self.token_entry.delete(0, "end")
        save_json(CONFIG_FILE, self.config_data)
        self.settings_status.config(text="توکن حذف شد.")


if __name__ == "__main__":
    MedicalAIApp().mainloop()
