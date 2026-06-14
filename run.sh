#!/usr/bin/env bash
# 크롤링 → PDF 생성 실행 스크립트
set -e
cd "$(dirname "$0")"

if [ ! -d "venv" ]; then
  echo "venv가 없습니다. 먼저 ./setup.sh 를 실행하세요."
  exit 1
fi

# venv 내부 python 선택 (python3.12 우선, 없으면 python)
# (setup.sh 에서 python3.12 로 venv를 만들었을 때 정확한 site-packages 사용 보장)
if [ -x "venv/bin/python3.12" ]; then
  VENV_PY="venv/bin/python3.12"
elif [ -x "venv/bin/python" ]; then
  VENV_PY="venv/bin/python"
else
  echo "venv python 실행파일을 찾을 수 없습니다. ./setup.sh 를 다시 실행하세요."
  exit 1
fi

# 기본값: 367048 페이지 전체 → wikidocs_extracted.pdf (pdfkit 엔진)
# 인자를 그대로 wikidocs_to_pdf.py 로 전달합니다.
# 예: ./run.sh --engine weasyprint --limit 10
exec "$VENV_PY" wikidocs_to_pdf.py "$@"
