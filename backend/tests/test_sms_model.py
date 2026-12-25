from backend.ml.sms_model import combined_pipeline, naive_bayes_pipeline, word_only_pipeline
from backend.ml.explanations import sms_feature_contributions


def test_sms_pipelines_fit_and_predict():
    text = [
        "Your account is blocked",
        "Can we meet for lunch tomorrow",
        "Claim reward now",
        "The movie starts at 7",
    ]
    labels = [1, 0, 1, 0]
    for factory in (word_only_pipeline, combined_pipeline, naive_bayes_pipeline):
        model = factory()
        model.fit(text, labels)
        probabilities = model.predict_proba(text)
        assert probabilities.shape == (4, 2)


def test_sms_feature_contributions_are_model_driven():
    text = ["Your KYC is suspended, verify now", "We will meet tomorrow"]
    labels = [1, 0]
    model = combined_pipeline(c_value=1.0)
    model.fit(text, labels)

    contributions = sms_feature_contributions(model, text[0])

    assert contributions
    assert all("feature" in item for item in contributions)
    assert all("contribution" in item for item in contributions)
