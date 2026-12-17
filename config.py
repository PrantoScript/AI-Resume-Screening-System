"""Central place for file paths and settings (easy to explain in viva)."""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATASET_PATH = os.path.join(BASE_DIR, "data", "UpdatedResumeDataSet.csv")
MODEL_PATH = os.path.join(BASE_DIR, "models", "resume_model.json")
METRICS_PATH = os.path.join(BASE_DIR, "models", "metrics.json")
STATS_PATH = os.path.join(BASE_DIR, "models", "usage_stats.json")  # tiny JSON counter, NOT a database

TEST_SIZE = 0.20        # 80% train / 20% test
RANDOM_STATE = 42       # makes results reproducible
MAX_UPLOAD_MB = 5

# Weights used for the final "Match Score" shown on the dashboard
WEIGHT_TEXT_SIMILARITY = 0.40   # cosine similarity (TF-IDF)
WEIGHT_SKILL_MATCH = 0.60       # matched skills / required skills
