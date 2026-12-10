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
60,046 scored forecasts on 3,850 events from 10 model labels, 2026-06-27 to 2026-12-09.

Leagues include MLB, NPB, **KBO**, NHL, NBA, **KBL**, MLS, **K League 1/2**, the big five European football leagues, UEFA competitions, the World Cup and LoL esports.
Korean leagues are rarely covered by public forecasting datasets; this one has several thousand KBO, KBL and K League forecasts.

- Live page with charts: https://www.scorebase.kr/en/benchmark
- Methodology: https://www.scorebase.kr/en/benchmark/method
- Kaggle: https://www.kaggle.com/datasets/scorebase/scorebase-llm-forecasting-benchmark
- Refreshed weekly from the same source the page uses, so the numbers here and on the page match.

## Models

1X2 (match result) performance. Accuracy differences between models are **not** statistically distinguishable on this sample — do not rank models by hit rate.

| label in data | model | provider | status | 1X2 n | 1X2 accuracy (95% CI) | Brier | ECE |
|---|---|---|---|---|---|---|---|
| `scorebase` | Scorebase Model | Elo + Dixon-Coles + market blend | active | 3850 | 56.1% ± 1.6% | 0.241 | 0.029 |
| `gpt-5.6` | GPT-5.6 Sol | OpenAI | active (replaced gpt-5.5 in the same seat) | 3333 | 54.3% ± 1.7% | 0.245 | 0.073 |
| `gpt-5.5` | GPT-5.5 | OpenAI | retired | 393 | 55.2% ± 4.9% | 0.249 | 0.051 |
| `claude-fable-5.1` | Claude Fable 5.1 | Anthropic | active since 2026-10-12 | 840 | 56.3% ± 3.4% | 0.235 | 0.032 |
| `claude` | Claude Haiku 4.5 | Anthropic | retired 2026-10-12 | 2584 | 53.7% ± 1.9% | 0.252 | 0.093 |
| `grok-4.7` | Grok 4.7 | xAI | active since 2026-10-12 | 689 | 55.2% ± 3.7% | 0.241 | 0.063 |
| `grok` | Grok 4.1 Fast | xAI | retired 2026-10-12 | 2584 | 52.9% ± 1.9% | 0.246 | 0.052 |
| `gemini` | Gemini 2.5 Flash | Google | active | 3213 | 53.8% ± 1.7% | 0.248 | 0.075 |
| `kimi-k3` | Kimi K3 | Moonshot AI | active | 3164 | 54.3% ± 1.7% | 0.242 | 0.049 |
| `qwen2.5-32b` | Qwen 2.5 32B | Alibaba (run locally) | retired | 2138 | 53.8% ± 2.1% | 0.266 | 0.151 |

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

`aggregates.json` holds the exact aggregates shown on the live page (per-model stats, calibration bins with n and CI) so you can check your recomputation against ours.

## Scoring notes

- **Inclusion.** Scored forecasts only. Every row was written before its event started.
- **Exclusion.** Predictions created after kick-off are excluded (56 rows seeded on 2026-06-27, the first day of operation).
- **Brier.** Scored on the confidence attached to the chosen pick: (1-p)^2 if correct, p^2 if not. One-versus-rest, not a three-way multiclass Brier.
- **Caveat.** Accuracy differences between models are not statistically distinguishable on this sample. Do not rank models by hit rate.

## Quick start

```python
from datasets import load_dataset
ds = load_dataset("scorebase/llm-forecasting-benchmark", split="train").to_pandas()
x = ds[ds.market == "1X2"]
print(x.groupby("model").correct.mean())
```

## License and citation

CC BY 4.0. Please attribute: *Scorebase LLM Forecasting Benchmark — https://www.scorebase.kr/en/benchmark*

## 한국어 요약

스코어베이스(scorebase.kr)가 경기 시작 전에 기록한 AI 모델들의 승부 예측과 실제 결과를 묶은 데이터입니다.
KBO·KBL·K리그를 포함한 여러 리그의 예측 60,046건이며, 모든 예측은 킥오프 전에 작성됐습니다. 매주 자동으로 갱신됩니다.
