# 캐글 공개 노트북(benchmark-quickstart.ipynb)을 코드 셀 목록에서 만들어 쓰는 스크립트 — 표준 라이브러리만 사용
import json
import os

CELLS = [
    ("md", "# LLM Forecasting Benchmark: quickstart\n\nEvery row is a forecast written **before kickoff** and scored after the game ended. "
           "This notebook loads the data, compares forecasters on 1X2 (match result), and checks calibration: "
           "when a model says 70%, does it win 70% of the time?\n\n"
           "Live page with charts: https://www.scorebase.kr/en/benchmark"),
    ("code", "import glob\nimport pandas as pd\n\n"
             "# Kaggle mounts datasets under /kaggle/input; search so the path layout does not matter\n"
             "path = glob.glob('/kaggle/input/**/predictions.csv', recursive=True)[0]\n"
             "df = pd.read_csv(path, parse_dates=['kickoff_utc', 'predicted_at_utc'])\n"
             "print(f'{len(df):,} forecasts on {df.event_id.nunique():,} events, {df.model.nunique()} model labels')\n"
             "df.head()"),
    ("md", "## Every forecast was written before kickoff"),
    ("code", "lead = (df.kickoff_utc - df.predicted_at_utc).dt.total_seconds() / 3600\n"
             "print('forecasts written after kickoff:', int((lead <= 0).sum()))\n"
             "lead.describe(percentiles=[.1, .5, .9]).round(1)"),
    ("md", "## 1X2 accuracy and Brier by model\n\n"
           "Brier is scored on the confidence attached to the chosen pick: (1-p)^2 if correct, p^2 if not. "
           "The 95% interval shows why ranking models by hit rate is not meaningful on this sample."),
    ("code", "x = df[df.market == '1X2'].copy()\n"
             "x['brier'] = (x.correct - x.stated_prob) ** 2\n"
             "t = x.groupby('model').agg(n=('correct', 'size'), accuracy=('correct', 'mean'), brier=('brier', 'mean'), mean_conf=('stated_prob', 'mean'))\n"
             "t['ci95'] = 1.96 * (t.accuracy * (1 - t.accuracy) / t.n) ** 0.5\n"
             "t.sort_values('n', ascending=False).round(3)"),
    ("md", "## Calibration: stated confidence vs actual hit rate (LLMs pooled)\n\n"
           "Five-point buckets. A well calibrated forecaster sits on the diagonal (gap = 0)."),
    ("code", "llm = x[x.model != 'scorebase'].copy()\n"
             "llm['bucket'] = (llm.stated_prob * 20).astype(int) / 20\n"
             "c = llm.groupby('bucket').agg(n=('correct', 'size'), stated=('stated_prob', 'mean'), actual=('correct', 'mean'))\n"
             "c = c[c.n >= 100]\n"
             "c['gap_pts'] = (c.stated - c.actual) * 100\n"
             "c.round(3)"),
    ("code", "ax = c.plot(x='stated', y='actual', marker='o', label='LLMs pooled', figsize=(6, 6))\n"
             "ax.plot([0.35, 0.9], [0.35, 0.9], ls='--', color='grey', label='perfectly calibrated')\n"
             "ax.set_xlabel('stated confidence'); ax.set_ylabel('actual hit rate'); ax.legend();"),
    ("md", "## Next steps\n\n"
           "- Split by `league` (KBO, K League and KBL are rare in public forecasting data).\n"
           "- Compare `HANDICAP` and `OU` markets, where `line` gives the spread or total.\n"
           "- `aggregates.json` holds the exact numbers shown on the live page, to check your recomputation.\n\n"
           "Data: CC BY 4.0, Scorebase LLM Forecasting Benchmark — https://www.scorebase.kr/en/benchmark"),
]


def cell(kind, src):
    lines = src.splitlines(keepends=True)
    if kind == "md":
        return {"cell_type": "markdown", "metadata": {}, "source": lines}
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": lines}


nb = {
    "cells": [cell(k, s) for k, s in CELLS],
    "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                 "language_info": {"name": "python"}},
    "nbformat": 4,
    "nbformat_minor": 5,
}
here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, "benchmark-quickstart.ipynb"), "w", encoding="utf-8") as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)
print("notebook written")
