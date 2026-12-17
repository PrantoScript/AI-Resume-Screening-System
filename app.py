"""Flask web application - connects the web pages with the trained ML model."""
import json
import math
import os

from flask import Flask, flash, redirect, render_template, request, url_for

import config
from train_model import TfidfVectorizer, ResumeModel
from utils.matcher import cosine_match, final_match_score, score_label
from utils.pdf_utils import extract_text_from_pdf
from utils.preprocess import clean_text
from utils.skills import compare_skills

app = Flask(__name__)
app.secret_key = "ml-lab-project"
app.config["MAX_CONTENT_LENGTH"] = config.MAX_UPLOAD_MB * 1024 * 1024


# ------------------------------------------------------------ load model once
def load_model_and_metrics():
    if not (os.path.exists(config.MODEL_PATH) and os.path.exists(config.METRICS_PATH)):
        return None, None

    try:
        with open(config.MODEL_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)

        tfidf = TfidfVectorizer()
        tfidf.vocabulary = set(data["tfidf"]["vocabulary"])
        tfidf.idf = data["tfidf"]["idf"]

        loaded_model = ResumeModel(
            tfidf,
            data["classes"],
            data["log_priors"],
            data["log_likelihoods"]
        )

        with open(config.METRICS_PATH, "r", encoding="utf-8") as f:
            loaded_metrics = json.load(f)

        return loaded_model, loaded_metrics

    except (ValueError, KeyError, OSError, TypeError) as error:
        print("Model loading error:", error)
        return None, None


model, metrics = load_model_and_metrics()


# ------------------------------------------------------------ tiny usage counter
def read_stats():
    try:
        with open(config.STATS_PATH, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, ValueError):
        return {"count": 0, "score_sum": 0.0, "categories": {}}


def update_stats(score, category):
    s = read_stats()
    s["count"] += 1
    s["score_sum"] += score
    s["categories"][category] = s["categories"].get(category, 0) + 1
    with open(config.STATS_PATH, "w", encoding="utf-8") as f:
        json.dump(s, f)


def dashboard_stats():
    s = read_stats()
    top = max(s["categories"], key=s["categories"].get) if s["categories"] else "-"
    avg = round(s["score_sum"] / s["count"], 1) if s["count"] else 0
    return {"count": s["count"], "avg": avg, "top": top}


@app.context_processor
def inject_globals():
    return {"model_ready": model is not None, "metrics": metrics}
# ------------------------------------------------------------ pages
@app.route("/")
def home():
    return render_template("home.html", stats=dashboard_stats(), active="home")


@app.route("/analysis", methods=["GET", "POST"])
def analysis():
    if request.method == "GET":
        return render_template("analysis.html", active="analysis")

    if model is None:
        flash("Model not trained yet. Please wait for training.", "danger")
        return redirect(url_for("analysis"))

    file = request.files.get("resume")
    job_text = request.form.get("job_description", "").strip()

    if not file or not file.filename:
        flash("Please upload a resume PDF.", "danger")
        return redirect(url_for("analysis"))

    if not file.filename.lower().endswith(".pdf"):
        flash("Only PDF files are supported.", "danger")
        return redirect(url_for("analysis"))

    if len(job_text.split()) < 5:
        flash("Please paste a job description.", "danger")
        return redirect(url_for("analysis"))

    try:
        resume_text = extract_text_from_pdf(file.read())
    except Exception:
        flash("Could not read this PDF.", "danger")
        return redirect(url_for("analysis"))

    if len(resume_text.split()) < 20:
        flash("Very little text found. Scanned PDFs are not supported.", "danger")
        return redirect(url_for("analysis"))

    resume_clean = clean_text(resume_text)
    job_clean = clean_text(job_text)

    probs = model.predict_proba([resume_clean])[0]
    classes = model.classes_

    order = sorted(
        range(len(probs)),
        key=lambda i: probs[i],
        reverse=True
    )[:3]

    top3 = [
        {"label": classes[i], "prob": round(float(probs[i]) * 100, 1)}
        for i in order
    ]

    predicted = top3[0]["label"]
    job_category = model.predict([job_clean])[0]

    cos = cosine_match(model.tfidf, resume_clean, job_clean)

    matched, missing, extra, resume_skills, job_skills = compare_skills(
        resume_text, job_text
    )

    score, skill_pct = final_match_score(
        cos, len(matched), len(job_skills)
    )
    label, color = score_label(score)

    update_stats(score, predicted)

    result = {
        "filename": file.filename,
        "score": score,
        "label": label,
        "color": color,
        "cosine": round(cos * 100, 1),
        "skill_pct": skill_pct,
        "predicted": predicted,
        "confidence": top3[0]["prob"],
        "top3": top3,
        "job_category": job_category,
        "category_match": job_category == predicted,
        "matched": matched,
        "missing": missing,
        "extra": extra,
        "resume_skills": resume_skills,
        "job_skills": job_skills,
        "words": len(resume_text.split()),
        "insight": build_insight(
            score, matched, missing, predicted, job_category
        ),
    }

    return render_template(
        "analysis.html",
        result=result,
        job_text=job_text,
        active="analysis"
    )


def build_insight(score, matched, missing, predicted, job_category):
    if not matched and not missing:
        msg = "No dictionary skills were found in the job description, so the score uses text similarity only."
    elif not missing:
        msg = "Your resume covers every skill found in the job description. Excellent match!"
    elif score >= 50:
        msg = f"Your resume is a good match. Consider adding: {', '.join(missing[:4])}."
    else:
        msg = f"Your resume is missing key skills such as {', '.join(missing[:4])}."

    if predicted != job_category:
        msg += f" Note: your resume looks like '{predicted}' but the job looks like '{job_category}'."

    return msg


@app.route("/performance")
def performance():
    return render_template("performance.html", active="performance")


@app.route("/about")
def about():
    return render_template("about.html", active="about")


@app.errorhandler(413)
def too_large(_):
    flash(f"File too large (max {config.MAX_UPLOAD_MB} MB).", "danger")
    return redirect(url_for("analysis"))


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
