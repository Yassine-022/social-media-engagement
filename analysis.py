"""Compare total interactions across four post formats."""
import argparse
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

FORMATS = ("carousel", "image", "text", "video")
COUNTS = ["likes", "comments", "shares"]


def demo():
    """Fictional counts to exercise the workflow without sharing source posts."""
    rng = np.random.default_rng(42)
    frame = pd.DataFrame({"content_type": np.repeat(FORMATS, 40)})
    frame["engagement_rate"] = rng.uniform(0.01, 0.08, len(frame))
    frame.loc[0, "engagement_rate"] = 0.9
    for col, mean in zip(COUNTS, [140, 25, 9]):
        frame[col] = rng.poisson(mean, len(frame))
    return frame


def prepare(raw):
    df = raw.dropna().copy()
    for field in COUNTS + ["engagement_rate"]:
        df[field] = pd.to_numeric(df[field], errors="raise")
        if not np.isfinite(df[field]).all() or (df[field] < 0).any():
            raise ValueError(f"Invalid {field}")
    if not df.content_type.isin(FORMATS).all():
        raise ValueError("Unknown post format")
    q1, q3 = df.engagement_rate.quantile([0.25, 0.75])
    margin = 1.5 * (q3 - q1)
    df = df[df.engagement_rate.between(q1 - margin, q3 + margin)].copy()
    df["total"] = df[COUNTS].sum(axis=1)
    return df


def compare(df):
    samples = [df.loc[df.content_type == k, "total"].to_numpy() for k in FORMATS]
    if min(map(len, samples)) < 2 or all(np.ptp(s) == 0 for s in samples):
        raise ValueError("Need at least two posts per format and within-group variation")
    f, p = stats.f_oneway(*samples)
    effect = (len(samples) - 1) * f / ((len(samples) - 1) * f + len(df) - len(samples))
    test = stats.tukey_hsd(*samples)
    ci = test.confidence_interval(confidence_level=0.95)
    pairs = pd.DataFrame([
        dict(first=FORMATS[i], second=FORMATS[j], difference=test.statistic[i, j],
             low=ci.low[i, j], high=ci.high[i, j], adjusted_p=test.pvalue[i, j])
        for i, j in combinations(range(len(samples)), 2)
    ])
    return dict(n=len(df), F=f, p_value=p, eta_squared=effect), pairs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", type=Path)
    parser.add_argument("--out", type=Path, default=Path("results"))
    args = parser.parse_args()
    raw = pd.read_csv(args.csv) if args.csv else demo()
    clean = prepare(raw)
    summary, pairs = compare(clean)
    summary["rows_read"] = len(raw)
    args.out.mkdir(parents=True, exist_ok=True)
    groups = clean.groupby("content_type").total.agg(["size", "mean", "median", "std"])
    groups.to_csv(args.out / "formats.csv")
    pairs.to_csv(args.out / "tukey.csv", index=False)
    pd.DataFrame([summary]).to_csv(args.out / "anova.csv", index=False)
    print("Local CSV" if args.csv else "Synthetic demo")
    print(groups.round(2))
    print(f"F = {summary['F']:.4f}, p = {summary['p_value']:.4f}")
    print(pairs.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
