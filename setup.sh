#!/usr/bin/env bash
# venv 가상환경 생성 및 패키지 설치 스크립트 (macOS / Linux)
set -e

cd "$(dirname "$0")"

# python 버전 선택: pyenv 등의 python3.12 우선 사용 (Xcode python3.9 회피)
if command -v python3.12 >/dev/null 2>&1; then
  PYTHON=python3.12
elif command -v python3 >/dev/null 2>&1; then
  PYTHON=python3
else
  echo "ERROR: python3 를 찾을 수 없습니다."
  exit 1
fi

echo "==> venv 가상환경 생성 (using $PYTHON)"
$PYTHON -m venv venv

echo "==> 패키지 설치 (requests, beautifulsoup4, pdfkit, weasyprint)"
./venv/bin/pip install --upgrade pip
./venv/bin/pip install -r requirements.txt

echo ""
echo "완료! PDF 엔진 선택:"
echo "  - 기본: pdfkit  (시스템에 wkhtmltopdf 필요: brew install wkhtmltopdf)"
echo "  - 대체: --engine weasyprint  (추가 시스템 설치 불필요)"
echo ""
echo "실행 예: ./run.sh --page 367048 --output wikidocs_extracted.pdf --engine weasyprint"
echo "또는:   source venv/bin/activate && python wikidocs_to_pdf.py ..."
