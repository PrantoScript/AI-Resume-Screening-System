# AI-Powered Resume Screening and Job Matching System
**Machine Learning Lab – Individual Project**

Upload a PDF resume + paste a job description → the app predicts the resume's **job category**
(TF-IDF + Logistic Regression), calculates a **match percentage** (Cosine Similarity) and shows
**matched / missing skills**. A separate page shows the **real test-set metrics** of the model.

**Stack:** Python · Flask · Scikit-learn · Pandas · PyMuPDF · HTML · CSS · Bootstrap · JavaScript (Chart.js)
No database, no login, no paid API. Bootstrap / Chart.js are included offline, so the interface works without internet.

---

## 1. Folder structure
```
resume_matcher/
├── app.py                  # Flask web app (routes + connects the model to the pages)
├── train_model.py          # Trains and evaluates the ML model  (run once)
├── config.py               # File paths and settings
├── requirements.txt
├── utils/
│   ├── pdf_utils.py        # PDF -> text (PyMuPDF)
│   ├── preprocess.py       # Text cleaning (NLP basics)
│   ├── skills.py           # Skill dictionary + matched/missing skills
│   └── matcher.py          # Cosine similarity + final match score
├── data/                   # <-- put the Kaggle CSV here
├── models/                 # created by train_model.py (model + metrics.json)
├── templates/              # HTML pages (Jinja2 + Bootstrap)
├── static/css, static/js   # style.css, main.js, performance.js
├── static/vendor/          # Bootstrap, Bootstrap Icons, Chart.js (offline copies)
└── sample/                 # sample_resume.pdf + sample_job_description.txt for demo
```

## 2. Installation
Python 3.9+ is recommended.
```bash
cd resume_matcher
python -m venv venv
# Windows:        venv\Scripts\activate
# Linux / macOS:  source venv/bin/activate
pip install -r requirements.txt
```

## 3. Dataset setup (Kaggle)
Use the public Kaggle dataset **"Resume Dataset"** (file `UpdatedResumeDataSet.csv`,
about 962 resumes, 25 job categories, columns `Category` and `Resume`).
Search "Resume Dataset" by Gaurav Dutta on kaggle.com (slug: `gauravduttakiit/resume-dataset`).

**Option A – manual (easiest)**
1. Log in to kaggle.com → open the dataset → click **Download**.
2. Unzip it and copy `UpdatedResumeDataSet.csv` into the `data/` folder.

**Option B – Kaggle command line**
```bash
pip install kaggle          # needs your kaggle.json API token (Kaggle > Settings > API)
kaggle datasets download -d gauravduttakiit/resume-dataset -p data --unzip
```
The training script also accepts the other popular Kaggle version
(*Resume Dataset* by snehaanbhawal – columns `Resume_str` and `Category`) – just put its CSV in `data/`.

## 4. Train the model
```bash
python train_model.py
```
This prints the real accuracy / precision / recall / F1 and saves `models/resume_model.joblib` and `models/metrics.json`.

## 5. Run the web app
```bash
python app.py
```
Open **http://127.0.0.1:5000** in your browser.

**Quick demo:** *Resume Analysis* → upload `sample/sample_resume.pdf` → click *Use sample job description* → *Analyze Resume*.

## 6. Pages
| Page | What it shows |
|------|---------------|
| Home | Banner, usage statistics, quick analyze form, how it works, metric summary |
| Resume Analysis | Upload PDF + job description → predicted category, match score, matched/missing skills, insights |
| Model Performance | Accuracy, precision, recall, F1, per-category chart, confusion matrix, dataset split |
| About Project | Objective, ML components explained, stack, limitations, pipeline |

## 7. How the ML part works (short version)
1. **Preprocessing** – lowercase, remove links/emails/numbers/punctuation, remove stop words.
2. **TF-IDF** – turns each resume into a numeric vector (important words get higher weight).
3. **Logistic Regression** – supervised classifier trained on labelled resumes → predicts job category (+ probability).
4. **Train/test split** – 80 % / 20 %, stratified. Duplicate resumes are removed *first*; the TF-IDF vectorizer is fitted on the **training set only** → no data leakage.
5. **Evaluation** – metrics are calculated on the unseen test set and stored in `metrics.json`; the Performance page reads that file (nothing is typed in by hand).
6. **Cosine Similarity** – a separate, non-trained measure: angle between the TF-IDF vectors of the resume and the job description.
7. **Skills** – a predefined dictionary (~150 skills); job skills ∩ resume skills = matched, job skills − resume skills = missing.
8. **Match Score** = 40 % cosine similarity + 60 % skill coverage (weights are in `config.py`).

## 8. Troubleshooting
| Problem | Fix |
|---------|-----|
| "Dataset not found" | Put the CSV inside `data/` (see section 3) |
| "Model not trained yet" banner | Run `python train_model.py`, then restart `python app.py` |
| "Very little text found" | The PDF is a scanned image – only text-based PDFs work (no OCR) |
| `ModuleNotFoundError` | Activate the venv and run `pip install -r requirements.txt` |
| Port already in use | Change `app.run(..., port=5001)` in `app.py` |

## 9. Limitations
Text PDFs only; skills outside the dictionary are ignored; cosine similarity matches words, not meaning;
the model can only predict categories that exist in the Kaggle dataset. Educational project – not for real hiring decisions.
