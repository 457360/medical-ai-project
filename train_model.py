"""
پروژه آموزشی هوش مصنوعی پزشکی

هدف این برنامه فقط یادگیری مراحل ساخت یک مدل طبقه‌بندی است:
بارگذاری داده، تقسیم داده به آموزش و آزمون، استانداردسازی ویژگی‌ها،
آموزش مدل و ارزیابی نتیجه.

هشدار: این مدل برای تشخیص پزشکی واقعی نیست و نباید برای تصمیم‌گیری
درباره سلامت هیچ شخصی استفاده شود.
"""

from pathlib import Path

import matplotlib

# در محیط‌هایی که صفحه نمایش ندارند هم نمودار ساخته شود.
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    classification_report,
    confusion_matrix,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


def main() -> None:
    # ۱) بارگذاری داده آماده scikit-learn
    # هر نمونه ۳۰ ویژگی عددی دارد و برچسب آن یکی از دو کلاس زیر است:
    # 0 = malignant (بدخیم)، 1 = benign (خوش‌خیم)
    dataset = load_breast_cancer()
    X = dataset.data
    y = dataset.target
    class_names = [str(name) for name in dataset.target_names]

    print("=== Educational medical-AI project ===")
    print(f"Samples: {X.shape[0]}")
    print(f"Features per sample: {X.shape[1]}")
    print(f"Classes: {class_names}")
    print("This is a learning exercise, not a medical diagnosis tool.\n")

    # ۲) تقسیم داده: ۸۰٪ برای آموزش و ۲۰٪ برای آزمون
    # stratify باعث می‌شود نسبت دو کلاس در هر دو بخش تقریباً حفظ شود.
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y,
    )
    print(f"Training samples: {len(X_train)}")
    print(f"Test samples: {len(X_test)}\n")

    # ۳) ساخت مدل
    # StandardScaler مقیاس ویژگی‌ها را هم‌اندازه می‌کند تا مدل بهتر یاد بگیرد.
    # LogisticRegression یک مدل ساده و مناسب برای شروع طبقه‌بندی است.
    model = Pipeline(
        steps=[
            ("scaler", StandardScaler()),
            ("classifier", LogisticRegression(max_iter=1000)),
        ]
    )

    # ۴) آموزش مدل فقط با داده‌های آموزش
    model.fit(X_train, y_train)

    # ۵) پیش‌بینی روی داده‌های آزمون؛ مدل این داده‌ها را هنگام آموزش ندیده است.
    predictions = model.predict(X_test)

    # ۶) ارزیابی مدل
    accuracy = accuracy_score(y_test, predictions)
    matrix = confusion_matrix(y_test, predictions)

    print(f"Accuracy: {accuracy:.4f} ({accuracy * 100:.2f}%)\n")
    print("Confusion matrix")
    print("Rows = actual class, columns = predicted class")
    print(f"Class order: {class_names}")
    print(matrix)
    print("\nClassification report")
    print(
        classification_report(
            y_test,
            predictions,
            target_names=class_names,
            digits=4,
            zero_division=0,
        )
    )

    # ۷) ذخیره نمودار ماتریس درهم‌ریختگی کنار همین فایل
    output_path = Path(__file__).resolve().parent / "confusion_matrix.png"
    display = ConfusionMatrixDisplay(
        confusion_matrix=matrix,
        display_labels=class_names,
    )
    display.plot(cmap="Blues", colorbar=False)
    plt.title("Confusion Matrix (Educational Model)")
    plt.tight_layout()
    plt.savefig(output_path, dpi=160)
    plt.close()

    print(f"Chart saved to: {output_path}")


if __name__ == "__main__":
    main()
