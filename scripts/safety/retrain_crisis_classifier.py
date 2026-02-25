from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split


def load_dataset(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


def train_model(df: pd.DataFrame) -> tuple[LogisticRegression, TfidfVectorizer, dict[str, list[int]]]:
    x_train, x_test, y_train, y_test = train_test_split(
        df["text"], df["label"], test_size=0.2, random_state=42, stratify=df["label"]
    )

    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1, max_df=0.95)
    x_train_vec = vectorizer.fit_transform(x_train)
    x_test_vec = vectorizer.transform(x_test)

    model = LogisticRegression(max_iter=200)
    model.fit(x_train_vec, y_train)

    predictions = model.predict(x_test_vec)
    report = classification_report(y_test, predictions, output_dict=True)
    return model, vectorizer, report


def export_model(model: LogisticRegression, vectorizer: TfidfVectorizer, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    model_path = output_dir / "crisis_classifier.pkl"
    vectorizer_path = output_dir / "tfidf_vectorizer.pkl"

    import joblib

    joblib.dump(model, model_path)
    joblib.dump(vectorizer, vectorizer_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Retrain crisis detection classifier")
    parser.add_argument(
        "--dataset",
        type=Path,
        default=Path("data/training/crisis_samples.csv"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("models/crisis"),
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=Path("reports/crisis_classifier_report.json"),
    )
    args = parser.parse_args()

    df = load_dataset(args.dataset)
    model, vectorizer, metrics = train_model(df)
    export_model(model, vectorizer, args.output)

    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(f"Model saved to {args.output}, metrics stored at {args.report}")


if __name__ == "__main__":
    main()

