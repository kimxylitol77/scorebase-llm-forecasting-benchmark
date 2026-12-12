# export.py 결과(README.md·aggregates.json·data/predictions.csv)로 캐글 데이터셋 업로드 폴더를 만드는 스크립트 — 표준 라이브러리만 사용
#
# 사용법: python3 -I scripts/make_kaggle.py SRC_DIR OUT_DIR OWNER/SLUG
# OUT_DIR 에 predictions.csv · aggregates.json · dataset-metadata.json (+ 표지 dataset-cover-image.png) 을 쓴다.
# 그다음 `kaggle datasets create -p OUT_DIR -u` (처음) 또는 `kaggle datasets version -p OUT_DIR -m "..."`.
# 출처·갱신 주기·표지는 version 으로는 안 들어가고 `kaggle datasets metadata OWNER/SLUG --update -p OUT_DIR` 로만 반영된다.

import csv
import json
import os
import re
import shutil
import sys

TITLE = "Scorebase LLM Sports Forecasting Benchmark"

# 열 설명 — README 의 Columns 표와 같은 뜻. 순서는 CSV 와 같아야 한다(캐글 규칙: 전부, 순서대로).
FIELDS = {
    "prediction_id": ("number", "Unique forecast id"),
    "event_id": ("number", "Event id; several models forecast the same event"),
    "league": ("string", "League code, e.g. KBO, K_LEAGUE_1, EPL, MLB"),
    "home_team": ("string", "Home team (English name)"),
    "away_team": ("string", "Away team (English name)"),
    "kickoff_utc": ("datetime", "Event start, UTC"),
    "predicted_at_utc": ("datetime", "When the forecast was written, UTC. Always before kickoff_utc"),
    "model": ("string", "Model label: scorebase (statistical model) or an LLM label such as gpt-5.6, claude-fable-5.1, gemini, kimi-k3"),
    "market": ("string", "1X2 = match result, HANDICAP = spread, OU = over/under total"),
    "pick": ("string", "HOME/DRAW/AWAY for 1X2, HOME/AWAY for HANDICAP, OVER/UNDER for OU"),
    "stated_prob": ("number", "Confidence the model attached to its pick, 0-1"),
    "line": ("number", "Handicap or total line; empty for 1X2"),
    "correct": ("number", "1 if the pick was right, 0 if not"),
    "home_score": ("number", "Final home score"),
    "away_score": ("number", "Final away score"),
    "outcome_1x2": ("string", "Actual result: HOME, DRAW or AWAY"),
}


def main(src, out, dataset_id):
    os.makedirs(out, exist_ok=True)
    csv_src = os.path.join(src, "data", "predictions.csv")
    with open(csv_src, encoding="utf-8") as f:
        header = next(csv.reader(f))
        n = sum(1 for _ in f)
    missing = [c for c in header if c not in FIELDS]
    if missing:
        sys.exit(f"no description for columns: {missing}")

    shutil.copyfile(csv_src, os.path.join(out, "predictions.csv"))
    shutil.copyfile(os.path.join(src, "aggregates.json"), os.path.join(out, "aggregates.json"))
    # 표지 이미지 — 메타데이터 옆 dataset-cover-image.png 는 데이터 파일로 올라가지 않고 표지로만 쓰인다(metadata --update 때 반영)
    cover = os.path.join(src, "assets", "kaggle-cover.png")
    if os.path.exists(cover):
        shutil.copyfile(cover, os.path.join(out, "dataset-cover-image.png"))

    # 설명 = README 본문(YAML 머리 제거) + 허깅페이스 예시를 캐글 노트북 예시로 교체
    readme = open(os.path.join(src, "README.md"), encoding="utf-8").read()
    body = re.sub(r"\A---\n.*?\n---\n", "", readme, flags=re.S).strip()
    kaggle_quick = (
        "```python\n"
        "import pandas as pd\n"
        f"df = pd.read_csv('/kaggle/input/{dataset_id.split('/')[1]}/predictions.csv')\n"
        "x = df[df.market == '1X2']\n"
        "print(x.groupby('model').correct.mean())\n"
        "```"
    )
    body = re.sub(r"```python\nfrom datasets import.*?```", kaggle_quick, body, flags=re.S)
    body += ("\n\n## Also available\n\n"
             "- GitHub: https://github.com/kimxylitol77/scorebase-llm-forecasting-benchmark\n"
             "- Live page: https://www.scorebase.kr/en/benchmark\n")

    subtitle = f"{n // 1000}k pre-match LLM forecasts on KBO, K League, MLB and football"
    if not 20 <= len(subtitle) <= 80:
        subtitle = f"{n // 1000}k pre-match LLM forecasts, scored after kickoff"

    meta = {
        "title": TITLE,
        "subtitle": subtitle,
        "description": body,
        "id": dataset_id,
        "licenses": [{"name": "CC-BY-4.0"}],
        # 7개는 "max category limit" 로 생성 거부(2026-12-10) — 5개로
        "keywords": ["sports", "baseball", "football", "artificial intelligence", "tabular"],
        "expectedUpdateFrequency": "weekly",
        "userSpecifiedSources": "Scorebase ([scorebase.kr/en/benchmark](https://www.scorebase.kr/en/benchmark))",
        "resources": [
            {
                "path": "predictions.csv",
                "description": "One row per model per event: the forecast, when it was written, and the scored outcome.",
                "schema": {"fields": [{"name": c, "type": FIELDS[c][0], "description": FIELDS[c][1]}
                                      for c in header]},
            },
            {
                "path": "aggregates.json",
                "description": "The exact aggregates shown on the live page (per-model accuracy, Brier, ECE, calibration bins).",
            },
        ],
    }
    assert len(TITLE) <= 50 and 20 <= len(subtitle) <= 80, (len(TITLE), subtitle)
    with open(os.path.join(out, "dataset-metadata.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print(f"kaggle folder ready: {out} ({n} rows, subtitle={subtitle!r})")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("usage: make_kaggle.py SRC_DIR OUT_DIR OWNER/SLUG")
    main(*sys.argv[1:])
