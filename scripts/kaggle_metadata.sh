#!/usr/bin/env bash
# 캐글 데이터셋 메타데이터(출처·갱신 주기·파일/열 설명·표지)를 반영하는 스크립트 — make_kaggle.py 가 만든 폴더를 쓴다
# 사용법: bash scripts/kaggle_metadata.sh KAGGLE_DIR OWNER/SLUG   (KAGGLE_API_TOKEN 필요)
set -euo pipefail
DIR="$1"; KAGGLE_DATASET="$2"
# metadata --update 는 생성 때 받던 "CC-BY-4.0" 을 "invalid license" 로 거부한다(2026-12-12) —
# 서버에 지금 저장된 라이선스 표기를 내려받아 그대로 옮겨 담는다
kaggle datasets metadata "$KAGGLE_DATASET" -p "$DIR-current"
python3 -I - "$DIR" <<'PY'
import json, sys
d = sys.argv[1]
cur = json.load(open(d + "-current/dataset-metadata.json"))
cur = cur.get("info", cur)
lic = cur.get("licenses")
print("license on Kaggle:", json.dumps(lic, ensure_ascii=False))
if lic:
    m = json.load(open(d + "/dataset-metadata.json"))
    m["licenses"] = [{"name": l.get("name")} for l in lic]
    json.dump(m, open(d + "/dataset-metadata.json", "w"), ensure_ascii=False, indent=2)
PY
# CLI 는 서버 오류에도 exit 0 — 성공 문구로 판정
out=$(kaggle datasets metadata "$KAGGLE_DATASET" --update -p "$DIR" 2>&1); echo "$out"
echo "$out" | grep -q "successfully updated" || { echo "::error::Kaggle metadata update failed"; exit 1; }
