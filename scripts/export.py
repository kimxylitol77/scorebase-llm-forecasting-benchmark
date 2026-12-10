# 공개 벤치마크(/en/benchmark/data.json)를 허깅페이스 데이터셋 폴더로 바꾸는 스크립트 — 표준 라이브러리만 사용
#
# 사용법:
#   python3 -I scripts/hf-benchmark/export.py OUT_DIR [--drop-market] [--source URL_OR_FILE] [--repo-id OWNER/NAME]
# OUT_DIR 에 README.md · data/predictions.csv · aggregates.json 을 쓴다.
# --drop-market 은 시장 확률 3열(market_prob_*)과 시장 집계를 뺀다.

import csv
import json
import os
import sys
import urllib.request

SOURCE = "https://www.scorebase.kr/en/benchmark/data.json"
HERE = os.path.dirname(os.path.abspath(__file__))
MARKET_COLS = ("market_prob_home", "market_prob_draw", "market_prob_away")

# 원천 라벨 → 사람이 읽는 이름. src/lib/sp/models.ts · gpt-scorecard-model.ts 와 같은 뜻.
MODEL_LABELS = {
    "scorebase": ("Scorebase Model", "Elo + Dixon-Coles + market blend", "active"),
    "gpt-5.6": ("GPT-5.6 Sol", "OpenAI", "active (replaced gpt-5.5 in the same seat)"),
    "gpt-5.5": ("GPT-5.5", "OpenAI", "retired"),
    "claude-fable-5.1": ("Claude Fable 5.1", "Anthropic", "active since 2026-10-12"),
    "claude": ("Claude Haiku 4.5", "Anthropic", "retired 2026-10-12"),
    "grok-4.7": ("Grok 4.7", "xAI", "active since 2026-10-12"),
    "grok": ("Grok 4.1 Fast", "xAI", "retired 2026-10-12"),
    "gemini": ("Gemini 2.5 Flash", "Google", "active"),
    "kimi-k3": ("Kimi K3", "Moonshot AI", "active"),
    "qwen2.5-32b": ("Qwen 2.5 32B", "Alibaba (run locally)", "retired"),
}


def load(source):
    if source.startswith("http"):
        req = urllib.request.Request(source, headers={"User-Agent": "scorebase-hf-export"})
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)
    with open(source, encoding="utf-8") as f:
        return json.load(f)


def pct(x):
    return f"{x * 100:.1f}%"


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    if not args:
        sys.exit("usage: export.py OUT_DIR [--drop-market] [--source URL_OR_FILE]")
    out = args[0]
    drop_market = "--drop-market" in argv
    source = argv[argv.index("--source") + 1] if "--source" in argv else SOURCE
    repo_id = argv[argv.index("--repo-id") + 1] if "--repo-id" in argv else "scorebase/llm-forecasting-benchmark"
    args = [a for a in args if a not in (source, repo_id)]

    d = load(source)
    cols = d["predictions"]["columns"]
    rows = d["predictions"]["rows"]
    agg = d["aggregates"]
    if not rows or len(rows) != agg["scored"]:
        sys.exit(f"row count {len(rows)} != aggregates.scored {agg['scored']}")

    keep = [i for i, c in enumerate(cols) if not (drop_market and c in MARKET_COLS)]
    os.makedirs(os.path.join(out, "data"), exist_ok=True)
    with open(os.path.join(out, "data", "predictions.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([cols[i] for i in keep])
        for r in rows:
            w.writerow(["" if r[i] is None else r[i] for i in keep])

    agg_out = dict(agg)
    if drop_market:
        for k in ("market", "marketCalibration", "paired"):  # paired = 시장 대비 맞대결 검정
            agg_out.pop(k, None)
    meta = {k: d[k] for k in ("name", "url", "license", "attribution", "notes")}
    if drop_market:
        meta["notes"] = {k: v for k, v in meta["notes"].items() if k != "market"}
    with open(os.path.join(out, "aggregates.json"), "w", encoding="utf-8") as f:
        json.dump({**meta, "aggregates": agg_out}, f, ensure_ascii=False, indent=2)

    # 모델 표 — 1X2 성적(perModel) + 원천에 있는 모든 라벨
    present = sorted({r[cols.index("model")] for r in rows})
    per = {m["model"]: m for m in agg["perModel"]}
    lines = ["| label in data | model | provider | status | 1X2 n | 1X2 accuracy (95% CI) | Brier | ECE |",
             "|---|---|---|---|---|---|---|---|"]
    order = list(MODEL_LABELS) + [m for m in present if m not in MODEL_LABELS]
    for m in order:
        if m not in present:
            continue
        name, vendor, status = MODEL_LABELS.get(m, (m, "", ""))
        s = per.get(m)
        stat = (f"{s['n']} | {pct(s['accuracy'])} ± {pct(s['ci'])} | {s['brier']:.3f} | {s['ece']:.3f}"
                if s else "– | – | – | –")
        lines.append(f"| `{m}` | {name} | {vendor} | {status} | {stat} |")
    if not drop_market and agg.get("market"):
        s = agg["market"]
        lines.append(f"| (baseline) | Market-implied favourite | – | – | {s['n']} | "
                     f"{pct(s['accuracy'])} ± {pct(s['ci'])} | {s['brier']:.3f} | {s['ece']:.3f} |")

    notes = meta["notes"]
    market_col_doc = "" if drop_market else (
        "| `market_prob_home` / `_draw` / `_away` | float | Bookmaker-implied market probability "
        "(margin removed) at prediction time. `0` draw for sports without draws. |\n")
    tpl = open(os.path.join(HERE, "README.template.md"), encoding="utf-8").read()
    readme = (tpl
              .replace("{{ROWS}}", f"{agg['scored']:,}")
              .replace("{{MATCHES}}", f"{agg['matches']:,}")
              .replace("{{MODELS}}", str(len(present)))
              .replace("{{FROM}}", agg["from"])
              .replace("{{TO}}", agg["to"])
              .replace("{{REPO_ID}}", repo_id)
              .replace("{{MODEL_TABLE}}", "\n".join(lines))
              .replace("{{MARKET_COLS}}", market_col_doc)
              .replace("{{NOTE_INCLUSION}}", notes["inclusion"])
              .replace("{{NOTE_EXCLUSION}}", notes["exclusion"])
              .replace("{{NOTE_BRIER}}", notes["brier"])
              .replace("{{NOTE_CAVEAT}}", notes["caveat"])
              .replace("{{NOTE_MARKET}}", "" if drop_market else f"- **Market baseline.** {notes['market']}\n"))
    with open(os.path.join(out, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme)
    print(f"wrote {len(rows)} rows, {len(keep)} columns, models={len(present)}, drop_market={drop_market} -> {out}")


if __name__ == "__main__":
    main(sys.argv[1:])
