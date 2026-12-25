from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB


def word_vectorizer(max_features: int = 30000):
    return TfidfVectorizer(
        lowercase=True,
        strip_accents="unicode",
        analyzer="word",
        ngram_range=(1, 2),
        sublinear_tf=True,
        max_features=max_features,
    )


def char_vectorizer(max_features: int = 30000):
    return TfidfVectorizer(
        lowercase=True,
        strip_accents="unicode",
        analyzer="char",
        ngram_range=(3, 5),
        sublinear_tf=True,
        max_features=max_features,
    )


def word_only_pipeline(c_value: float = 1.0) -> Pipeline:
    return Pipeline(
        [
            ("vectorizer", word_vectorizer()),
            (
                "classifier",
                LogisticRegression(
                    C=c_value,
                    class_weight="balanced",
                    max_iter=2000,
                    solver="liblinear",
                    random_state=42,
                ),
            ),
        ]
    )


def combined_pipeline(c_value: float = 1.0) -> Pipeline:
    features = FeatureUnion(
        [
            ("word", word_vectorizer()),
            ("char", char_vectorizer()),
        ]
    )
    return Pipeline(
        [
            ("features", features),
            (
                "classifier",
                LogisticRegression(
                    C=c_value,
                    class_weight="balanced",
                    max_iter=2000,
                    solver="liblinear",
                    random_state=42,
                ),
            ),
        ]
    )


def naive_bayes_pipeline(alpha: float = 0.5) -> Pipeline:
    return Pipeline(
        [
            ("vectorizer", word_vectorizer()),
            ("classifier", MultinomialNB(alpha=alpha)),
        ]
    )
