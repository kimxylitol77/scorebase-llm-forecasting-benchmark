# export.py 가 만든 폴더를 허깅페이스 데이터셋 저장소에 한 커밋으로 올리는 스크립트
#
# 사용법: HF_TOKEN=... python3 scripts/hf-benchmark/upload_hf.py OUT_DIR OWNER/NAME
# 저장소가 없으면 공개 데이터셋으로 만든다. 토큰은 환경 변수 HF_TOKEN 에서 읽는다.

import datetime
import sys

from huggingface_hub import HfApi


def main(out_dir, repo_id):
    api = HfApi()
    api.create_repo(repo_id, repo_type="dataset", exist_ok=True)
    today = datetime.date.today().isoformat()
    info = api.upload_folder(
        repo_id=repo_id,
        repo_type="dataset",
        folder_path=out_dir,
        commit_message=f"Weekly refresh {today}",
    )
    print(f"uploaded -> https://huggingface.co/datasets/{repo_id} ({info})")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: upload_hf.py OUT_DIR OWNER/NAME")
    main(sys.argv[1], sys.argv[2])
