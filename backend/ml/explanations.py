import numpy as np


def sms_feature_contributions(pipeline, text: str, top_k: int = 8) -> list:
    classifier = pipeline.named_steps["classifier"]
    if "features" in pipeline.named_steps:
        features = pipeline.named_steps["features"]
        matrix = features.transform([text])
        feature_names = features.get_feature_names_out()
    else:
        vectorizer = pipeline.named_steps["vectorizer"]
        matrix = vectorizer.transform([text])
        feature_names = vectorizer.get_feature_names_out()

    coefficients = classifier.coef_[0]
    row = matrix.toarray()[0]
    contributions = row * coefficients
    indices = np.argsort(np.abs(contributions))[::-1][:top_k]

    return [
        {
            "feature": str(feature_names[index]),
            "tfidf_weight": float(row[index]),
            "coefficient": float(coefficients[index]),
            "contribution": float(contributions[index]),
        }
        for index in indices
        if abs(contributions[index]) > 0
    ]
