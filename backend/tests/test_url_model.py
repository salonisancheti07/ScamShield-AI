import pandas as pd

from backend.ml.url_features import extract_lexical_url_features
from backend.ml.url_model import logistic_pipeline, random_forest_model


def test_url_models_fit():
    rows = pd.DataFrame(
        [
            extract_lexical_url_features("https://bank.example.com/verify"),
            extract_lexical_url_features("https://example.com"),
            extract_lexical_url_features("http://192.168.1.1/login"),
            extract_lexical_url_features("https://news.example.org/article"),
        ]
    )
    labels = [1, 0, 1, 0]
    for model in (logistic_pipeline(), random_forest_model(n_estimators=10, max_depth=5)):
        model.fit(rows, labels)
        assert model.predict_proba(rows).shape == (4, 2)
