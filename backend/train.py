import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from features import embed

df = pd.read_csv("results.csv")

# The router needs examples of both success and failure
if df.small_ok.value_counts().reindex([0, 1], fill_value=0).min() < 5:
    raise SystemExit("Need at least 5 right and 5 wrong small-model answers. Add questions.")

X = embed(df.question)
train, test = train_test_split(np.arange(len(df)), test_size=0.3,
                               stratify=df.small_ok, random_state=42)

router = LogisticRegression(class_weight="balanced", max_iter=1000)
router.fit(X[train], df.small_ok.iloc[train])

t = df.iloc[test]
p = router.predict_proba(X[test])[:, 1]          # chance the small model is enough

for level in [0.3, 0.5, 0.7, 0.9]:
    use_small = p >= level
    share = use_small.mean()
    quality = np.where(use_small, t.small_ok, t.big_ok).mean()
    cost = np.where(use_small, t.small_cost, t.big_cost).sum()
    # what random picking would score with the same share of small-model calls
    random_quality = share * t.small_ok.mean() + (1 - share) * t.big_ok.mean()
    print(f"level {level}: quality {quality:.0%} (random {random_quality:.0%}, "
          f"all-big {t.big_ok.mean():.0%}), saved {1 - cost / t.big_cost.sum():.0%}")

joblib.dump(router, "router.joblib")
