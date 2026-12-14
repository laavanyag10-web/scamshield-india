"""Train the TF-IDF (word + char_wb n-grams) + Logistic Regression scam classifier."""

from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, Pipeline

ML_DIR = Path(__file__).resolve().parent
TRAIN_CSV = ML_DIR / "data" / "synthetic_train.csv"
ARTIFACT_PATH = ML_DIR / "artifacts" / "scam_classifier.joblib"


def build_pipeline() -> Pipeline:
    """Create TF-IDF (word + character n-grams) + Logistic Regression pipeline."""
    features = FeatureUnion(
        [
            (
                "word_tfidf",
                TfidfVectorizer(
                    ngram_range=(1, 2),
                    min_df=2,
                    max_features=12_000,
                    sublinear_tf=True,
                ),
            ),
            (
                "char_tfidf",
                TfidfVectorizer(
                    analyzer="char_wb",
                    ngram_range=(3, 5),
                    min_df=3,
                    max_features=20_000,
                    sublinear_tf=True,
                ),
            ),
        ]
    )
    return Pipeline(
        [
            ("features", features),
            (
                "clf",
                LogisticRegression(
                    C=2.0,
                    max_iter=1000,
                    class_weight="balanced",
                    random_state=42,
                ),
            ),
        ]
    )


def train_and_save(train_path: Path = TRAIN_CSV, output_path: Path = ARTIFACT_PATH) -> Path:
    """Train classifier strictly on training data and save artifact."""
    df = pd.read_csv(train_path)
    texts = df["text"].astype(str).tolist()
    labels = df["label"].astype(int).tolist()

    pipeline = build_pipeline()
    pipeline.fit(texts, labels)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, output_path)
    print(f"Saved trained classifier ({len(texts)} training samples) to {output_path}")
    return output_path


if __name__ == "__main__":
    train_and_save()
