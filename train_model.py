"""Pure Python TF-IDF + Multinomial Naive Bayes resume classifier."""
import glob
import json
import math
import os
import random
import sys
import time
from collections import Counter, defaultdict

import pandas as pd

import config
from utils.preprocess import clean_text


def tokenize(text):
    words = text.split()
    return words + [words[i] + " " + words[i + 1] for i in range(len(words) - 1)]


class TfidfVectorizer:
    def __init__(self, max_features=5000, min_df=2):
        self.max_features = max_features
        self.min_df = min_df
        self.vocabulary = set()
        self.idf = {}

    def fit(self, texts):
        document_frequency = Counter()
        for text in texts:
            document_frequency.update(set(tokenize(text)))

        selected = [
            word for word, count in document_frequency.items()
            if count >= self.min_df
        ]
        selected.sort(key=lambda w: (-document_frequency[w], w))
        selected = selected[:self.max_features]

        self.vocabulary = set(selected)
        total_docs = len(texts)
        self.idf = {
            word: math.log((1 + total_docs) / (1 + document_frequency[word])) + 1
            for word in selected
        }
        return self

    def transform(self, text):
        counts = Counter(tokenize(text))
        vector = {
            word: (1 + math.log(count)) * self.idf[word]
            for word, count in counts.items()
            if word in self.vocabulary and count > 0
        }
        norm = math.sqrt(sum(value * value for value in vector.values()))
        if norm:
            vector = {word: value / norm for word, value in vector.items()}
        return vector

    def to_dict(self):
        return {
            "vocabulary": sorted(self.vocabulary),
            "idf": self.idf
        }


class ResumeModel:
    def __init__(self, tfidf, classes, log_priors, log_likelihoods):
        self.tfidf = tfidf
        self.classes_ = classes
        self.log_priors = log_priors
        self.log_likelihoods = log_likelihoods

    def predict_proba(self, texts):
        results = []
        for text in texts:
            counts = Counter(tokenize(text))
            scores = []
            for label in self.classes_:
                score = self.log_priors[label]
                likelihood = self.log_likelihoods[label]
                score += sum(
                    count * likelihood.get(word, 0)
                    for word, count in counts.items()
                )
                scores.append(score)

            maximum = max(scores)
            probabilities = [math.exp(s - maximum) for s in scores]
            total = sum(probabilities)
            results.append([p / total for p in probabilities])
        return results

    def predict(self, texts):
        predictions = []
        for probabilities in self.predict_proba(texts):
            best = max(range(len(probabilities)), key=lambda i: probabilities[i])
            predictions.append(self.classes_[best])
        return predictions

    def save(self, path):
        data = {
            "classes": self.classes_,
            "log_priors": self.log_priors,
            "log_likelihoods": self.log_likelihoods,
            "tfidf": self.tfidf.to_dict()
        }
        with open(path, "w", encoding="utf-8") as file:
            json.dump(data, file)


def find_dataset_file():
    if os.path.exists(config.DATASET_PATH):
        return config.DATASET_PATH
    csvs = glob.glob(os.path.join(config.BASE_DIR, "data", "*.csv"))
    if csvs:
        return csvs[0]
    sys.exit("[ERROR] Dataset CSV not found inside data folder.")


def load_dataset():
    path = find_dataset_file()
    print("[1/7] Loading dataset:", path)
    try:
        df = pd.read_csv(path, encoding="utf-8")
    except UnicodeDecodeError:
        df = pd.read_csv(path, encoding="latin-1")

    if "Resume_str" in df.columns:
        df = df.rename(columns={"Resume_str": "Resume"})

    if not {"Category", "Resume"}.issubset(df.columns):
        sys.exit("[ERROR] CSV needs Category and Resume columns.")

    return df[["Category", "Resume"]].dropna()


def split_data(df):
    randomizer = random.Random(config.RANDOM_STATE)
    train_indices, test_indices = [], []

    for _, group in df.groupby("Category"):
        indices = list(group.index)
        randomizer.shuffle(indices)
        test_count = max(1, round(len(indices) * config.TEST_SIZE))
        test_indices.extend(indices[:test_count])
        train_indices.extend(indices[test_count:])

    return df.loc[train_indices].copy(), df.loc[test_indices].copy()


def calculate_metrics(actual, predicted, labels):
    matrix = [[0 for _ in labels] for _ in labels]
    label_index = {label: i for i, label in enumerate(labels)}

    for truth, guess in zip(actual, predicted):
        matrix[label_index[truth]][label_index[guess]] += 1

    per_class = {}
    total = len(actual)
    macro_p = macro_r = macro_f = 0
    weighted_p = weighted_r = weighted_f = 0

    for i, label in enumerate(labels):
        tp = matrix[i][i]
        fp = sum(matrix[row][i] for row in range(len(labels))) - tp
        fn = sum(matrix[i]) - tp
        support = sum(matrix[i])

        precision = tp / (tp + fp) if tp + fp else 0
        recall = tp / (tp + fn) if tp + fn else 0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0

        per_class[label] = {
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4),
            "support": support
        }

        macro_p += precision
        macro_r += recall
        macro_f += f1
        weighted_p += precision * support
        weighted_r += recall * support
        weighted_f += f1 * support

    n = max(1, len(labels))
    accuracy = sum(matrix[i][i] for i in range(n)) / max(1, total)

    return {
        "accuracy": round(accuracy, 4),
        "precision_macro": round(macro_p / n, 4),
        "recall_macro": round(macro_r / n, 4),
        "f1_macro": round(macro_f / n, 4),
        "precision_weighted": round(weighted_p / max(1, total), 4),
        "recall_weighted": round(weighted_r / max(1, total), 4),
        "f1_weighted": round(weighted_f / max(1, total), 4),
        "confusion_matrix": matrix,
        "per_class": per_class
    }


def main():
    df = load_dataset()
    print("[2/7] Cleaning text and removing duplicates...")

    df["Category"] = df["Category"].astype(str).str.strip()
    df["clean"] = df["Resume"].apply(clean_text)

    before = len(df)
    df = df[df["clean"].str.len() > 20]
    df = df.drop_duplicates(subset="clean")
    removed = before - len(df)

    counts = df["Category"].value_counts()
    df = df[df["Category"].isin(counts[counts >= 5].index)]

    print(f"      Removed {removed}; remaining {len(df)}")

    print("[3/7] Splitting dataset...")
    train_df, test_df = split_data(df)
    X_train = train_df["clean"].tolist()
    X_test = test_df["clean"].tolist()
    y_train = train_df["Category"].tolist()
    y_test = test_df["Category"].tolist()
    labels = sorted(df["Category"].unique())

    print(f"      Train: {len(X_train)} | Test: {len(X_test)}")

    print("[4/7] Building TF-IDF vocabulary...")
    tfidf = TfidfVectorizer()
    tfidf.fit(X_train)

    print("[5/7] Training Multinomial Naive Bayes...")
    start = time.time()

    class_counts = Counter(y_train)
    total_train = len(y_train)
    vocabulary = tfidf.vocabulary
    alpha = 1.0

    word_counts = defaultdict(Counter)
    word_totals = Counter()

    for text, label in zip(X_train, y_train):
        for word, count in Counter(tokenize(text)).items():
            if word in vocabulary:
                word_counts[label][word] += count
                word_totals[label] += count

    log_priors = {}
    log_likelihoods = {}

    for label in labels:
        log_priors[label] = math.log(class_counts[label] / total_train)
        denominator = word_totals[label] + alpha * max(1, len(vocabulary))
        log_likelihoods[label] = {
            word: math.log((word_counts[label][word] + alpha) / denominator)
            for word in vocabulary
        }

    model = ResumeModel(tfidf, labels, log_priors, log_likelihoods)
    print(f"      Training completed in {time.time() - start:.1f}s")

    print("[6/7] Evaluating model...")
    test_predictions = model.predict(X_test)
    train_predictions = model.predict(X_train)
    metrics = calculate_metrics(y_test, test_predictions, labels)

    metrics["train_accuracy"] = round(
        sum(a == b for a, b in zip(y_train, train_predictions)) / max(1, len(y_train)), 4
    )
    metrics.update({
        "n_train": len(X_train),
        "n_test": len(X_test),
        "n_total_after_cleaning": len(df),
        "duplicates_removed": removed,
        "n_classes": len(labels),
        "labels": labels,
        "class_distribution": {
            str(k): int(v) for k, v in df["Category"].value_counts().items()
        }
    })

    print("      Accuracy:", metrics["accuracy"])
    print("      Macro F1:", metrics["f1_macro"])

    print("[7/7] Saving model and metrics...")
    os.makedirs(os.path.dirname(config.MODEL_PATH), exist_ok=True)
    model.save(config.MODEL_PATH)

    with open(config.METRICS_PATH, "w", encoding="utf-8") as file:
        json.dump(metrics, file, indent=2)

    print("\nTraining complete! Model saved:", config.MODEL_PATH)
    print("Next step: update app.py to load the JSON model.")


if __name__ == "__main__":
    main()
