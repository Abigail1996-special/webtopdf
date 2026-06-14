#!/usr/bin/env bash
# venv 가상환경 생성 및 패키지 설치 스크립트 (macOS / Linux)
set -e

cd "$(dirname "$0")"

echo "==> venv 가상환경 생성"
python3 -m venv venv

echo "==> 패키지 설치"
./venv/bin/pip install --upgrade pip
./venv/bin/pip install -r requirements.txt

echo ""
echo "완료! PDF 엔진을 선택하세요:"
echo "  1) pdfkit 사용 시 wkhtmltopdf 시스템 설치 필요:"
echo "       brew install wkhtmltopdf        # macOS"
echo "  2) 또는 wkhtmltopdf 없이 weasyprint 사용:"
echo "       ./venv/bin/pip install weasyprint"
echo ""
echo "실행: ./run.sh   또는   source venv/bin/activate && python wikidocs_to_pdf.py"
