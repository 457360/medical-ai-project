package com.rad.medicalai;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.os.Bundle;
import android.text.InputType;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

public class MainActivity extends Activity {
    private LinearLayout content;
    private SharedPreferences prefs;
    private int quizIndex = 0;
    private int quizScore = 0;
    private List<JSONObject> quizQuestions = new ArrayList<>();

    private static final String DEFAULT_QUESTIONS = "[{\"question\":\"کدام اندام خون را در بدن پمپاژ می‌کند؟\",\"options\":[\"کبد\",\"قلب\",\"کلیه\",\"ریه\"],\"answer\":1,\"explanation\":\"قلب خون را در رگ‌ها به گردش درمی‌آورد.\"},{\"question\":\"انسولین در کدام اندام ساخته می‌شود؟\",\"options\":[\"لوزالمعده\",\"معده\",\"طحال\",\"کیسه صفرا\"],\"answer\":0,\"explanation\":\"انسولین در لوزالمعده ساخته می‌شود.\"},{\"question\":\"کدام ماده در گلبول قرمز اکسیژن را حمل می‌کند؟\",\"options\":[\"پلاسما\",\"هموگلوبین\",\"پلاکت\",\"فیبرین\"],\"answer\":1,\"explanation\":\"هموگلوبین اکسیژن را حمل می‌کند.\"},{\"question\":\"بزرگ‌ترین اندام بدن انسان کدام است؟\",\"options\":[\"کبد\",\"مغز\",\"پوست\",\"قلب\"],\"answer\":2,\"explanation\":\"پوست بزرگ‌ترین اندام بدن است.\"},{\"question\":\"بیشتر DNA سلول در کدام بخش قرار دارد؟\",\"options\":[\"هسته\",\"ریبوزوم\",\"غشای سلول\",\"دستگاه گلژی\"],\"answer\":0,\"explanation\":\"بیشتر DNA در هسته است.\"},{\"question\":\"دمای طبیعی بدن تقریباً چند درجه است؟\",\"options\":[\"۳۵\",\"۳۷\",\"۳۹\",\"۴۱\"],\"answer\":1,\"explanation\":\"دمای طبیعی نزدیک ۳۷ درجه است.\"},{\"question\":\"کدام ویتامین به جذب کلسیم کمک می‌کند؟\",\"options\":[\"A\",\"B12\",\"C\",\"D\"],\"answer\":3,\"explanation\":\"ویتامین D به جذب کلسیم کمک می‌کند.\"},{\"question\":\"تبادل گاز در ریه بیشتر کجا انجام می‌شود؟\",\"options\":[\"نای\",\"کیسه‌های هوایی\",\"حنجره\",\"برونش‌ها\"],\"answer\":1,\"explanation\":\"تبادل گاز در کیسه‌های هوایی انجام می‌شود.\"},{\"question\":\"وظیفه اصلی نورون چیست؟\",\"options\":[\"تولید هورمون\",\"انتقال پیام عصبی\",\"تصفیه خون\",\"ذخیره چربی\"],\"answer\":1,\"explanation\":\"نورون پیام عصبی منتقل می‌کند.\"},{\"question\":\"کدام سلول در دفاع بدن نقش مهمی دارد؟\",\"options\":[\"گلبول قرمز\",\"پلاکت\",\"گلبول سفید\",\"سلول چربی\"],\"answer\":2,\"explanation\":\"گلبول سفید بخشی از دستگاه ایمنی است.\"}]";

    private static final String DEFAULT_KNOWLEDGE = "[{\"question\":\"قلب چه کاری انجام می‌دهد؟\",\"keywords\":[\"قلب\",\"پمپاژ\"],\"answer\":\"قلب خون را در بدن پمپاژ می‌کند تا اکسیژن و مواد غذایی به بافت‌ها برسد.\"},{\"question\":\"انسولین چیست؟\",\"keywords\":[\"انسولین\",\"قند خون\"],\"answer\":\"انسولین هورمونی است که در لوزالمعده ساخته می‌شود و قند خون را تنظیم می‌کند.\"},{\"question\":\"گلبول قرمز چه وظیفه‌ای دارد؟\",\"keywords\":[\"گلبول قرمز\",\"هموگلوبین\",\"اکسیژن\"],\"answer\":\"گلبول قرمز با هموگلوبین اکسیژن را به بافت‌ها می‌رساند.\"},{\"question\":\"گلبول سفید چه کاری می‌کند؟\",\"keywords\":[\"گلبول سفید\",\"ایمنی\",\"میکروب\"],\"answer\":\"گلبول سفید بخشی از دستگاه ایمنی و مبارزه با عوامل بیماری‌زاست.\"},{\"question\":\"ریه چگونه تبادل گاز می‌کند؟\",\"keywords\":[\"ریه\",\"کیسه هوایی\",\"تبادل گاز\"],\"answer\":\"در کیسه‌های هوایی اکسیژن وارد خون و دی‌اکسید کربن خارج می‌شود.\"},{\"question\":\"نورون چیست؟\",\"keywords\":[\"نورون\",\"عصب\",\"پیام عصبی\"],\"answer\":\"نورون سلول عصبی و منتقل‌کننده پیام‌های عصبی است.\"},{\"question\":\"ویتامین D چه فایده‌ای دارد؟\",\"keywords\":[\"ویتامین d\",\"ویتامین دی\",\"کلسیم\",\"استخوان\"],\"answer\":\"ویتامین D به جذب کلسیم و سلامت استخوان کمک می‌کند.\"},{\"question\":\"کلیه چه وظیفه‌ای دارد؟\",\"keywords\":[\"کلیه\",\"تصفیه خون\",\"ادرار\"],\"answer\":\"کلیه خون را تصفیه و مواد زائد را با ادرار دفع می‌کند.\"},{\"question\":\"کبد چه کاری می‌کند؟\",\"keywords\":[\"کبد\",\"صفرا\"],\"answer\":\"کبد صفرا می‌سازد، مواد را ذخیره و پردازش می‌کند و بسیاری از مواد زیان‌آور را بی‌اثر می‌کند.\"},{\"question\":\"DNA کجا قرار دارد؟\",\"keywords\":[\"dna\",\"ژن\",\"هسته\"],\"answer\":\"بیشتر DNA سلول در هسته قرار دارد.\"}]";

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        prefs = getSharedPreferences("medical_ai", MODE_PRIVATE);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(28, 28, 28, 28);
        root.setBackgroundColor(Color.rgb(245, 248, 252));

        TextView title = text("هوش مصنوعی پزشکی", 28, true);
        title.setGravity(Gravity.CENTER);
        root.addView(title);
        TextView sub = text("آموزشی است و جایگزین پزشک نیست", 15, false);
        sub.setGravity(Gravity.CENTER);
        root.addView(sub);

        LinearLayout tabs = new LinearLayout(this);
        tabs.setOrientation(LinearLayout.HORIZONTAL);
        tabs.addView(tabButton("چت‌بات", v -> showChat()), weight());
        tabs.addView(tabButton("آزمون", v -> startQuiz()), weight());
        tabs.addView(tabButton("مدل", v -> showModel()), weight());
        tabs.addView(tabButton("ایجنت", v -> showAgent()), weight());
        tabs.addView(tabButton("تنظیم API", v -> showSettings()), weight());
        root.addView(tabs);

        ScrollView scroll = new ScrollView(this);
        content = new LinearLayout(this);
        content.setOrientation(LinearLayout.VERTICAL);
        content.setPadding(8, 24, 8, 24);
        scroll.addView(content);
        root.addView(scroll, new LinearLayout.LayoutParams(-1, 0, 1));
        setContentView(root);
        showChat();
    }

    private LinearLayout.LayoutParams weight() {
        return new LinearLayout.LayoutParams(0, -2, 1);
    }

    private Button tabButton(String label, View.OnClickListener listener) {
        Button b = new Button(this);
        b.setText(label);
        b.setOnClickListener(listener);
        return b;
    }

    private TextView text(String value, int size, boolean bold) {
        TextView t = new TextView(this);
        t.setText(value);
        t.setTextSize(size);
        t.setTextColor(Color.rgb(25, 35, 50));
        t.setPadding(8, 12, 8, 12);
        if (bold) t.setTypeface(t.getTypeface(), android.graphics.Typeface.BOLD);
        return t;
    }

    private EditText input(String hint, boolean password) {
        EditText e = new EditText(this);
        e.setHint(hint);
        e.setTextSize(17);
        e.setPadding(18, 18, 18, 18);
        if (password) e.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_PASSWORD);
        return e;
    }

    private Button action(String label, View.OnClickListener listener) {
        Button b = new Button(this);
        b.setText(label);
        b.setTextSize(17);
        b.setOnClickListener(listener);
        return b;
    }

    private void clear() { content.removeAllViews(); }

    private void showChat() {
        clear();
        content.addView(text("سؤال پزشکی بپرس", 22, true));
        EditText q = input("مثلاً: قلب چه کاری انجام می‌دهد؟", false);
        content.addView(q);
        TextView answer = text("", 18, false);
        content.addView(action("پرسیدن", v -> {
            String question = q.getText().toString().trim();
            if (question.isEmpty()) return;
            answer.setText("در حال بررسی...");
            new Thread(() -> {
                String result = answerQuestion(question);
                runOnUiThread(() -> answer.setText(result));
            }).start();
        }));
        content.addView(answer);
        content.addView(action("افزودن سؤال و جواب شخصی", v -> addKnowledgeDialog()));
    }

    private String answerQuestion(String question) {
        String local = localAnswer(question);
        if (local != null) return local;
        String token = prefs.getString("token", "");
        String account = prefs.getString("account", "");
        String model = prefs.getString("model", "@cf/meta/llama-3.1-8b-instruct");
        if (token.isEmpty() || account.isEmpty()) {
            return "برای این سؤال در پایگاه دانش جوابی نیست. از بخش «تنظیم API» توکن Cloudflare را وارد کن یا سؤال و جواب شخصی اضافه کن.";
        }
        try {
            URL url = new URL("https://api.cloudflare.com/client/v4/accounts/" + account + "/ai/v1/chat/completions");
            HttpURLConnection c = (HttpURLConnection) url.openConnection();
            c.setRequestMethod("POST");
            c.setConnectTimeout(30000);
            c.setReadTimeout(60000);
            c.setDoOutput(true);
            c.setRequestProperty("Authorization", "Bearer " + token);
            c.setRequestProperty("Content-Type", "application/json");
            JSONObject body = new JSONObject();
            body.put("model", model);
            JSONArray messages = new JSONArray();
            messages.put(new JSONObject().put("role", "system").put("content", "تو دستیار آموزشی پزشکی هستی. ساده و دقیق به فارسی جواب بده. تشخیص قطعی نده و برای علائم نگران‌کننده مراجعه به پزشک را توصیه کن."));
            messages.put(new JSONObject().put("role", "user").put("content", question));
            body.put("messages", messages);
            try (OutputStream out = c.getOutputStream()) {
                out.write(body.toString().getBytes(StandardCharsets.UTF_8));
            }
            int code = c.getResponseCode();
            BufferedReader reader = new BufferedReader(new InputStreamReader(
                    code >= 200 && code < 300 ? c.getInputStream() : c.getErrorStream(), StandardCharsets.UTF_8));
            StringBuilder sb = new StringBuilder();
            String line;
            while ((line = reader.readLine()) != null) sb.append(line);
            if (code < 200 || code >= 300) return "خطای Cloudflare (" + code + "): " + sb;
            JSONObject result = new JSONObject(sb.toString());
            return result.getJSONArray("choices").getJSONObject(0).getJSONObject("message").getString("content");
        } catch (Exception e) {
            return "اتصال انجام نشد: " + e.getMessage();
        }
    }

    private JSONArray knowledge() {
        try { return new JSONArray(prefs.getString("knowledge", DEFAULT_KNOWLEDGE)); }
        catch (Exception e) { return new JSONArray(); }
    }

    private String localAnswer(String question) {
        String q = question.toLowerCase().replace('ي', 'ی').replace('ك', 'ک');
        JSONArray data = knowledge();
        String best = null;
        int bestScore = 0;
        for (int i = 0; i < data.length(); i++) {
            try {
                JSONObject item = data.getJSONObject(i);
                int score = 0;
                JSONArray keys = item.optJSONArray("keywords");
                if (keys != null) {
                    for (int j = 0; j < keys.length(); j++) {
                        if (q.contains(keys.getString(j).toLowerCase())) score += 3;
                    }
                }
                for (String word : item.optString("question").split("\\s+")) {
                    if (word.length() > 2 && q.contains(word)) score++;
                }
                if (score > bestScore) { bestScore = score; best = item.optString("answer"); }
            } catch (Exception ignored) {}
        }
        return bestScore >= 3 ? best : null;
    }

    private void addKnowledgeDialog() {
        LinearLayout form = new LinearLayout(this);
        form.setOrientation(LinearLayout.VERTICAL);
        EditText q = input("سؤال", false);
        EditText a = input("جواب", false);
        EditText k = input("کلمه‌های کلیدی با ویرگول", false);
        form.addView(q); form.addView(a); form.addView(k);
        new AlertDialog.Builder(this).setTitle("سؤال و جواب شخصی").setView(form)
                .setPositiveButton("ذخیره", (d, w) -> {
                    try {
                        JSONArray data = knowledge();
                        JSONArray keys = new JSONArray();
                        for (String key : k.getText().toString().split(",")) if (!key.trim().isEmpty()) keys.put(key.trim());
                        data.put(new JSONObject().put("question", q.getText().toString().trim())
                                .put("answer", a.getText().toString().trim()).put("keywords", keys));
                        prefs.edit().putString("knowledge", data.toString()).apply();
                        Toast.makeText(this, "ذخیره شد", Toast.LENGTH_SHORT).show();
                    } catch (Exception e) { Toast.makeText(this, "ذخیره نشد", Toast.LENGTH_SHORT).show(); }
                }).setNegativeButton("لغو", null).show();
    }

    private void startQuiz() {
        quizQuestions.clear();
        try {
            JSONArray data = new JSONArray(prefs.getString("questions", DEFAULT_QUESTIONS));
            for (int i = 0; i < data.length(); i++) quizQuestions.add(data.getJSONObject(i));
        } catch (Exception ignored) {}
        Collections.shuffle(quizQuestions);
        quizIndex = 0;
        quizScore = 0;
        showQuizQuestion();
    }

    private void showQuizQuestion() {
        clear();
        if (quizIndex >= quizQuestions.size()) {
            content.addView(text("نتیجه آزمون", 24, true));
            content.addView(text("نمره تو: " + quizScore + " از " + quizQuestions.size(), 22, false));
            content.addView(action("دوباره آزمون بده", v -> startQuiz()));
            content.addView(action("افزودن سؤال تستی شخصی", v -> addQuizDialog()));
            return;
        }
        try {
            JSONObject item = quizQuestions.get(quizIndex);
            content.addView(text("سؤال " + (quizIndex + 1) + " از " + quizQuestions.size(), 17, false));
            content.addView(text(item.getString("question"), 22, true));
            JSONArray options = item.getJSONArray("options");
            for (int i = 0; i < options.length(); i++) {
                final int choice = i;
                content.addView(action(options.getString(i), v -> {
                    boolean correct = choice == item.optInt("answer", -1);
                    if (correct) quizScore++;
                    String msg = correct ? "✅ درست است.\n" : "❌ نادرست است.\n";
                    try { msg += "پاسخ درست: " + options.getString(item.optInt("answer")) + "\n"; } catch (Exception ignored) {}
                    msg += item.optString("explanation");
                    new AlertDialog.Builder(this).setMessage(msg).setPositiveButton("سؤال بعدی", (d, w) -> {
                        quizIndex++;
                        showQuizQuestion();
                    }).show();
                }));
            }
            content.addView(action("افزودن سؤال تستی شخصی", v -> addQuizDialog()));
        } catch (Exception e) {
            content.addView(text("خطا در نمایش سؤال", 18, false));
        }
    }

    private void addQuizDialog() {
        LinearLayout form = new LinearLayout(this);
        form.setOrientation(LinearLayout.VERTICAL);
        EditText q = input("متن سؤال", false);
        EditText o1 = input("گزینه ۱", false);
        EditText o2 = input("گزینه ۲", false);
        EditText o3 = input("گزینه ۳", false);
        EditText o4 = input("گزینه ۴", false);
        EditText ans = input("شماره گزینه درست (۱ تا ۴)", false);
        ans.setInputType(InputType.TYPE_CLASS_NUMBER);
        EditText exp = input("توضیح پاسخ", false);
        form.addView(q); form.addView(o1); form.addView(o2); form.addView(o3); form.addView(o4); form.addView(ans); form.addView(exp);
        ScrollView scroll = new ScrollView(this); scroll.addView(form);
        new AlertDialog.Builder(this).setTitle("سؤال تستی شخصی").setView(scroll)
                .setPositiveButton("ذخیره", (d, w) -> {
                    try {
                        JSONArray data = new JSONArray(prefs.getString("questions", DEFAULT_QUESTIONS));
                        JSONArray options = new JSONArray().put(o1.getText().toString()).put(o2.getText().toString())
                                .put(o3.getText().toString()).put(o4.getText().toString());
                        int answer = Integer.parseInt(ans.getText().toString()) - 1;
                        if (answer < 0 || answer > 3) throw new Exception();
                        data.put(new JSONObject().put("question", q.getText().toString()).put("options", options)
                                .put("answer", answer).put("explanation", exp.getText().toString()));
                        prefs.edit().putString("questions", data.toString()).apply();
                        Toast.makeText(this, "سؤال ذخیره شد", Toast.LENGTH_SHORT).show();
                        startQuiz();
                    } catch (Exception e) { Toast.makeText(this, "اطلاعات کامل نیست", Toast.LENGTH_SHORT).show(); }
                }).setNegativeButton("لغو", null).show();
    }

    private void showModel() {
        clear();
        content.addView(text("مدل طبقه‌بندی سرطان پستان", 23, true));
        content.addView(text("مدل رگرسیون لجستیک با ۴۵۵ نمونه آموزش دیده و روی ۱۱۴ نمونه آزمایش شده است.\nنتیجه آزمون: ۱۱۲ پاسخ درست از ۱۱۴، دقت ۹۸٫۲۵٪.\n\nاین بخش فقط آموزشی است و تشخیص پزشکی واقعی نیست.", 18, false));
        TextView result = text("", 19, false);
        content.addView(action("آزمایش نمونه بدخیم", v -> result.setText(predict(true))));
        content.addView(action("آزمایش نمونه خوش‌خیم", v -> result.setText(predict(false))));
        content.addView(result);
    }

    private String predict(boolean malignantSample) {
        double[] coef = {-0.511479010884971,-0.552697753457526,-0.4762978856101167,-0.5410592418248745,-0.2124792749064497,0.6483415872660604,-0.6021029069732797,-0.7041564891955344,-0.16723272960824537,0.19973173298709188,-1.0829653362483982,0.24882301055625003,-0.5443332277221032,-0.9291040183411327,-0.1602757101854428,0.647226557630868,0.16056252377741287,-0.4437842359980606,0.3604915554196104,0.4378942605795724,-0.9476161496027721,-1.2550880416901287,-0.7632200724438888,-0.947755902762159,-0.7466248092149416,0.05551412476313124,-0.8231506462671385,-0.9536863642145667,-0.9391814052053175,-0.1872507973376586};
        double[] mean = {14.067213186813202,19.247362637362627,91.55740659340661,648.5410989010988,0.0961674285714285,0.10386890109890125,0.08919332241758247,0.048343951648351625,0.18061802197802207,0.06281978021978024,0.39897186813186797,1.2187292307692315,2.8225501098901087,39.243747252747276,0.007083657142857148,0.025537980219780192,0.03255248263736262,0.011672782417582414,0.020778830769230764,0.003797283736263736,16.17722637362637,25.647296703296668,106.62529670329678,869.026593406594,0.13232892307692298,0.2543285714285715,0.27657819120879135,0.1139043318681319,0.2908652747252748,0.08394461538461542};
        double[] scale = {3.4955321235941827,4.400447138909897,24.122678706966134,344.5652953047693,0.013442917175187976,0.05346281483630457,0.08165706364246943,0.038881754843920285,0.02804354432850832,0.007151546790041871,0.26753062209408573,0.5708943896891346,1.971304692835304,41.71727780747192,0.003131906542370206,0.018446428661576798,0.03233466420574473,0.006282802873055058,0.008754250377654137,0.0027770660863816504,4.764774837959009,6.2186249805106355,33.158554533605965,552.3189653547965,0.02252541611974591,0.15970617516649402,0.2156991416236691,0.06671051627934603,0.0645533960996743,0.018387481808819096};
        double[] x = malignantSample
                ? new double[]{19.55,28.77,133.6,1207.0,0.0926,0.2063,0.1784,0.1144,0.1893,0.06232,0.8426,1.199,7.158,106.4,0.006356,0.04765,0.03863,0.01519,0.01936,0.005252,25.05,36.27,178.6,1926.0,0.1281,0.5329,0.4251,0.1941,0.2818,0.1005}
                : new double[]{11.13,16.62,70.47,381.1,0.08151,0.03834,0.01369,0.0137,0.1511,0.06148,0.1415,0.9671,0.968,9.704,0.005883,0.006263,0.009398,0.006189,0.02009,0.002377,11.68,20.29,74.35,421.1,0.103,0.06219,0.0458,0.04044,0.2383,0.07083};
        double z = 0.30220757353702854;
        for (int i = 0; i < x.length; i++) z += coef[i] * ((x[i] - mean[i]) / scale[i]);
        double benignProbability = 1.0 / (1.0 + Math.exp(-z));
        boolean benign = benignProbability >= 0.5;
        double confidence = benign ? benignProbability : 1 - benignProbability;
        return "پیش‌بینی مدل: " + (benign ? "خوش‌خیم" : "بدخیم") +
                "\nاطمینان مدل: " + String.format("%.2f", confidence * 100) + "٪";
    }


    private void showAgent() {
        clear();
        content.addView(text("ایجنت آموزشی", 23, true));
        content.addView(text("موضوع را وارد کن؛ ایجنت برنامه مطالعه می‌سازد، توضیح می‌دهد و بعد آزمون می‌گیرد.", 17, false));
        EditText topic = input("مثلاً: قلب", false);
        content.addView(topic);
        TextView plan = text("", 18, false);
        content.addView(action("ساخت برنامه مطالعه", v -> {
            String name = topic.getText().toString().trim();
            if (name.isEmpty()) name = "پزشکی";
            String explanation = localAnswer(name);
            plan.setText("برنامه مطالعه «" + name + "»:\n۱. مفهوم اصلی را یاد بگیر.\n۲. بدون نگاه‌کردن برای خودت توضیح بده.\n۳. آزمون کوتاه بده.\n۴. فقط اشتباه‌ها را دوباره بخوان." +
                    (explanation == null ? "" : "\n\nتوضیح کوتاه:\n" + explanation));
        }));
        content.addView(plan);
        content.addView(action("شروع آزمون ایجنت", v -> startQuiz()));
    }

    private void showSettings() {
        clear();
        content.addView(text("اتصال Cloudflare Workers AI", 23, true));
        content.addView(text("از Cloudflare توکن Workers AI بگیر و اینجا وارد کن. توکن فقط روی همین گوشی ذخیره می‌شود.", 17, false));
        EditText account = input("Cloudflare Account ID", false);
        account.setText(prefs.getString("account", ""));
        EditText token = input("Cloudflare API Token", true);
        token.setText(prefs.getString("token", ""));
        EditText model = input("نام مدل", false);
        model.setText(prefs.getString("model", "@cf/meta/llama-3.1-8b-instruct"));
        content.addView(account); content.addView(token); content.addView(model);
        TextView status = text("", 17, false);
        content.addView(action("ذخیره و آزمایش اتصال", v -> {
            prefs.edit().putString("account", account.getText().toString().trim())
                    .putString("token", token.getText().toString().trim())
                    .putString("model", model.getText().toString().trim()).apply();
            status.setText("در حال آزمایش...");
            new Thread(() -> {
                String result = answerQuestion("فقط بگو اتصال برقرار است");
                runOnUiThread(() -> status.setText(result));
            }).start();
        }));
        content.addView(status);
        content.addView(action("حذف توکن از گوشی", v -> {
            prefs.edit().remove("token").apply();
            token.setText("");
            status.setText("توکن حذف شد.");
        }));
    }
}
