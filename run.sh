#!/usr/bin/env bash
# 크롤링 → PDF 생성 실행 스크립트
set -e
cd "$(dirname "$0")"

if [ ! -d "venv" ]; then
  echo "venv가 없습니다. 먼저 ./setup.sh 를 실행하세요."
  exit 1
fi

# 기본값: 367048 페이지 전체 → wikidocs_extracted.pdf (pdfkit 엔진)
# 인자를 그대로 wikidocs_to_pdf.py 로 전달합니다.
# 예: ./run.sh --engine weasyprint --limit 10
./venv/bin/python wikidocs_to_pdf.py "$@"
