---
license: cc-by-4.0
language:
- en
- ko
pretty_name: Scorebase LLM Forecasting Benchmark
size_categories:
- 10K<n<100K
task_categories:
- tabular-classification
tags:
- forecasting
- calibration
- llm-evaluation
- sports
- kbo
- k-league
- mlb
- football
configs:
- config_name: default
  data_files:
  - split: train
    path: data/predictions.csv
---

# Scorebase LLM Forecasting Benchmark

Pre-match forecasts from LLMs and a statistical model, each written **before the event started** and scored after it ended.
{{ROWS}} scored forecasts on {{MATCHES}} events from {{MODELS}} model labels, {{FROM}} to {{TO}}.

Leagues include MLB, NPB, **KBO**, NHL, NBA, **KBL**, MLS, **K League 1/2**, the big five European football leagues, UEFA competitions, the World Cup and LoL esports.
Korean leagues are rarely covered by public forecasting datasets; this one has several thousand KBO, KBL and K League forecasts.

- Live page with charts: https://www.scorebase.kr/en/benchmark
- Methodology: https://www.scorebase.kr/en/benchmark/method
- Kaggle: https://www.kaggle.com/datasets/scorebase/scorebase-llm-forecasting-benchmark
- Refreshed weekly from the same source the page uses, so the numbers here and on the page match.

## Models

1X2 (match result) performance. Accuracy differences between models are **not** statistically distinguishable on this sample — do not rank models by hit rate.

{{MODEL_TABLE}}

Labels are kept exactly as recorded. Retired labels keep their full history.

## Columns

| column | type | meaning |
|---|---|---|
| `prediction_id` | int | Unique forecast id |
| `event_id` | int | Event id; several models forecast the same event |
| `league` | str | League code (e.g. `KBO`, `K_LEAGUE_1`, `EPL`) |
| `home_team` / `away_team` | str | English team names |
| `kickoff_utc` | str | Event start, UTC ISO-8601 |
| `predicted_at_utc` | str | When the forecast was written, UTC. Always earlier than `kickoff_utc` |
| `model` | str | Model label (see table above) |
| `market` | str | `1X2` match result, `HANDICAP` spread, `OU` over/under total |
| `pick` | str | `HOME`/`DRAW`/`AWAY`, `HOME`/`AWAY` (handicap), `OVER`/`UNDER` |
| `stated_prob` | float | Confidence the model attached to its pick (0–1) |
| `line` | float | Handicap or total line; empty for `1X2` |
| `correct` | int | 1 if the pick was right, 0 if not |
| `home_score` / `away_score` | int | Final score |
| `outcome_1x2` | str | Actual result: `HOME`, `DRAW` or `AWAY` |
{{MARKET_COLS}}
`aggregates.json` holds the exact aggregates shown on the live page (per-model stats, calibration bins with n and CI) so you can check your recomputation against ours.

## Scoring notes

- **Inclusion.** {{NOTE_INCLUSION}}
- **Exclusion.** {{NOTE_EXCLUSION}}
- **Brier.** {{NOTE_BRIER}}
{{NOTE_MARKET}}- **Caveat.** {{NOTE_CAVEAT}}

## Quick start

```python
from datasets import load_dataset
ds = load_dataset("{{REPO_ID}}", split="train").to_pandas()
x = ds[ds.market == "1X2"]
print(x.groupby("model").correct.mean())
```

## License and citation

CC BY 4.0. Please attribute: *Scorebase LLM Forecasting Benchmark — https://www.scorebase.kr/en/benchmark*

## 한국어 요약

스코어베이스(scorebase.kr)가 경기 시작 전에 기록한 AI 모델들의 승부 예측과 실제 결과를 묶은 데이터입니다.
KBO·KBL·K리그를 포함한 여러 리그의 예측 {{ROWS}}건이며, 모든 예측은 킥오프 전에 작성됐습니다. 매주 자동으로 갱신됩니다.
