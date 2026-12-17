"""Pure Python cosine similarity and final match scoring."""
import math
from collections import Counter
import config


def cosine_match(tfidf_vectorizer, resume_clean: str, job_clean: str) -> float:
    """Calculate cosine similarity using the saved TF-IDF vocabulary."""
    resume_vector = tfidf_vectorizer.transform(resume_clean)
    job_vector = tfidf_vectorizer.transform(job_clean)

    dot_product = sum(
        resume_vector.get(word, 0) * job_vector.get(word, 0)
        for word in resume_vector
    )

    resume_norm = math.sqrt(sum(v * v for v in resume_vector.values()))
    job_norm = math.sqrt(sum(v * v for v in job_vector.values()))

    if resume_norm == 0 or job_norm == 0:
        return 0.0

    return max(0.0, min(1.0, dot_product / (resume_norm * job_norm)))


def final_match_score(cosine_value: float, matched_count: int, required_count: int):
    text_pct = cosine_value * 100

    if required_count == 0:
        return round(text_pct, 1), None

    skill_pct = matched_count / required_count * 100
    score = (
        config.WEIGHT_TEXT_SIMILARITY * text_pct
        + config.WEIGHT_SKILL_MATCH * skill_pct
    )
    return round(score, 1), round(skill_pct, 1)


def score_label(score: float):
    if score >= 70:
        return "Excellent Match", "success"
    if score >= 50:
        return "Good Match", "primary"
    if score >= 30:
        return "Fair Match", "warning"
    return "Low Match", "danger"
