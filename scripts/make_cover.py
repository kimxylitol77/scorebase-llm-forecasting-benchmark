# aggregates.json 의 보정 구간으로 캐글 표지 이미지(1600x800, 2:1)를 그리는 스크립트 — matplotlib 필요
#
# 사용법: python3 scripts/make_cover.py aggregates.json assets/kaggle-cover.png
import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

BG, FG, DIM, ACCENT = "#0f1115", "#f4f4f5", "#8b8f98", "#f43f5e"


def main(src, out):
    agg = json.load(open(src, encoding="utf-8"))["aggregates"]
    bins = [b for b in agg["calibration"] if b["n"] >= 100]
    xs = [b["claimed"] * 100 for b in bins]
    ys = [b["actual"] * 100 for b in bins]
    es = [b["ci"] * 100 for b in bins]

    fig = plt.figure(figsize=(16, 8), dpi=100, facecolor=BG)
    # 캐글 썸네일 = 가운데 정사각형(x 400~1200px) 자르기 — 차트를 그 안에, 글은 좌우 바깥에 둔다
    fig.text(0.035, 0.84, "Do LLMs\nknow how\nsure they\nare?", color=FG, fontsize=34, fontweight="bold", va="top", linespacing=1.15)
    fig.text(0.035, 0.08, f"{agg['from']} to {agg['to']}", color=DIM, fontsize=12)
    fig.text(0.78, 0.84, f"{agg['scored']:,}\npre-match\nforecasts", color=FG, fontsize=26, fontweight="bold", va="top", linespacing=1.2)
    fig.text(0.78, 0.50, f"{agg['matches']:,} games\n{agg['models']} forecasters", color=FG, fontsize=18, va="top", linespacing=1.4)
    fig.text(0.78, 0.30, "KBO · K League\nMLB · NBA · NHL\nfootball", color=DIM, fontsize=15, va="top", linespacing=1.4)
    fig.text(0.78, 0.08, "Scorebase · CC BY 4.0", color=DIM, fontsize=12)

    ax = fig.add_axes([0.305, 0.14, 0.42, 0.76], facecolor=BG)
    ax.plot([30, 90], [30, 90], ls="--", lw=2, color=DIM, label="perfectly calibrated")
    ax.fill_between(xs, ys, xs, color=ACCENT, alpha=0.15, lw=0)
    ax.errorbar(xs, ys, yerr=es, fmt="o-", color=ACCENT, lw=3, ms=9, capsize=4, label="LLM hit rate")
    ax.set_xlim(35, 90)
    ax.set_ylim(35, 90)
    ax.set_xlabel("stated confidence (%)", color=DIM, fontsize=15)
    ax.set_ylabel("actual hit rate (%)", color=DIM, fontsize=15)
    ax.tick_params(colors=DIM, labelsize=13)
    for s in ax.spines.values():
        s.set_color("#2a2d35")
    ax.grid(color="#1f2229", lw=1)
    leg = ax.legend(loc="upper left", frameon=False, fontsize=14)
    for t in leg.get_texts():
        t.set_color(FG)
    fig.savefig(out, facecolor=BG)
    print(f"cover written: {out} ({len(bins)} bins)")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: make_cover.py AGGREGATES_JSON OUT_PNG")
    main(*sys.argv[1:])
