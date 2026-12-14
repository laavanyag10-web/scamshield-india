"""Optional scikit-learn ML classifier loader with graceful fallback when missing."""

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib

from app.config import get_settings

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class MLPrediction:
    """Prediction from the optional TF-IDF + LogisticRegression classifier."""

    available: bool
    scam_probability: float | None = None
    skip_reason: str | None = None


class ScamMLClassifier:
    """Wrapper around a saved scikit-learn pipeline."""

    def __init__(self, model: Any | None = None) -> None:
        self._model = model

    @property
    def is_loaded(self) -> bool:
        return self._model is not None

    @classmethod
    def load_from_path(cls, model_path: str | Path) -> "ScamMLClassifier":
        settings = get_settings()
        if not settings.enable_ml_classifier:
            return cls(model=None)

        path = Path(model_path)
        if not path.is_file():
            logger.info("ML classifier artifact not found; falling back to rule + URL signals.")
            return cls(model=None)

        try:
            model = joblib.load(path)
            return cls(model=model)
        except Exception as exc:
            logger.warning("Failed to load ML classifier (%s); continuing without ML.", type(exc).__name__)
            return cls(model=None)

    def predict(self, text: str) -> MLPrediction:
        """Predict probability that text is a scam (0.0 to 1.0)."""
        if not text.strip():
            return MLPrediction(available=self.is_loaded, scam_probability=0.0 if self.is_loaded else None)

        if self._model is None:
            return MLPrediction(
                available=False,
                scam_probability=None,
                skip_reason="ML text classifier (model unavailable)",
            )

        try:
            probs = self._model.predict_proba([text])
            # Class 1 is scam
            scam_prob = float(probs[0][1])
            scam_prob = max(0.0, min(1.0, scam_prob))
            return MLPrediction(available=True, scam_probability=scam_prob)
        except Exception as exc:
            logger.warning("ML inference failed (%s); continuing without ML.", type(exc).__name__)
            return MLPrediction(
                available=False,
                scam_probability=None,
                skip_reason="ML text classifier (inference error)",
            )
