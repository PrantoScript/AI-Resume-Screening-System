# Viva Guide – how to explain this project

## 30-second summary
"My system reads a PDF resume, cleans the text, converts it to numbers with TF-IDF and predicts the job category with Logistic Regression.
Separately, it uses cosine similarity to measure how close the resume is to a job description, and compares skills using a dictionary
to show matched and missing skills. The accuracy, precision, recall, F1 and confusion matrix on the Performance page are computed on a held-out test set."

## Which file does what (open them in this order)
1. `train_model.py` – the *machine learning* part (load → clean → split → TF-IDF → Logistic Regression → evaluate → save).
2. `utils/preprocess.py` – text cleaning. 3. `utils/pdf_utils.py` – PDF → text.
4. `utils/matcher.py` – cosine similarity + final score. 5. `utils/skills.py` – skill dictionary.
6. `app.py` – the `/analysis` route runs the full pipeline for one upload. 7. `templates/` + `static/` – the interface.

## Likely questions and answers
**Why TF-IDF?** Models need numbers. TF-IDF gives high weight to words that are frequent in a resume but rare across all resumes (e.g. "tensorflow"), and low weight to common words.

**Why Logistic Regression?** Simple, fast, works very well on sparse text features, gives class probabilities, easy to explain (a linear model with softmax for many classes).

**What is supervised learning here?** The Kaggle resumes come with labels (Category). The model learns the mapping text → category.

**What is data leakage and how did you avoid it?** Leakage = test information influencing training. I remove duplicate resumes before the split (the dataset contains many), split first, and fit TF-IDF only on the training set (inside a scikit-learn `Pipeline`).

**Why `stratify`?** So every category has the same proportion in train and test.

**Accuracy vs precision vs recall vs F1?** Accuracy = correct/total. Precision = of predicted X, how many were truly X. Recall = of true X, how many were found. F1 = harmonic mean of both. I show *macro* averages (each category counts equally).

**What is the confusion matrix?** Rows = actual, columns = predicted; the diagonal = correct predictions, off-diagonal = mistakes between two categories.

**Is cosine similarity machine learning?** No training – it is a mathematical measure: cos θ = (A·B)/(|A||B|), between 0 and 1 for TF-IDF vectors. Logistic Regression and cosine similarity do different jobs.

**How is the match percentage calculated?** 40 % cosine similarity + 60 % skill coverage (matched ÷ required skills). The weights are my design choice and are in `config.py`.

**Why is the accuracy so high?** (If it is.) The Kaggle dataset has clearly separated categories with typical keywords, so a linear model does well. Compare `train_accuracy` and test accuracy in `models/metrics.json` to discuss overfitting.

**Limitations?** No OCR, dictionary-based skills, word matching not meaning, only dataset categories. *Future work:* word embeddings / BERT, OCR, a bigger skill list.

**Why no database?** Out of scope for an individual lab project; the app only keeps a tiny JSON counter for the Home statistics.

## Demo script (2 minutes)
1. Show the Model Performance page (metrics + confusion matrix) – explain the numbers.
2. Resume Analysis → upload `sample/sample_resume.pdf` → *Use sample job description* → Analyze.
3. Point out: predicted category + confidence, match score breakdown, matched vs missing skills.
4. Edit the job description (add "Docker, Kubernetes, Terraform") → analyze again → score drops, missing skills increase.
