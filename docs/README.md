# 위키독스 → PDF 변환기 (실행 가이드)

위키독스 한 권을 단일 PDF로 묶는 자동화 스크립트입니다.
전체 설계는 [`workflow.md`](./workflow.md)를 참고하세요.

## 파일 구성

| 파일 | 설명 |
|------|------|
| `wikidocs_to_pdf.py` | 크롤링 → HTML 병합 → PDF 렌더링 본체 |
| `requirements.txt`   | 파이썬 의존성 목록 |
| `setup.sh`           | `venv` 생성 + 패키지 설치 |
| `run.sh`             | 가상환경으로 스크립트 실행 |

## 1. 설치 (가상환경 + 패키지)

```bash
cd /Users/kevin/Project/webtopdf/fable5
./setup.sh
```

`setup.sh` 가 하는 일:

```bash
python3 -m venv venv
./venv/bin/pip install -r requirements.txt
```

## 2. PDF 엔진 준비 (택 1)

- **pdfkit (기본)** — 시스템에 wkhtmltopdf 필요
  ```bash
  brew install wkhtmltopdf          # macOS
  ```
- **weasyprint (대체)** — 시스템 바이너리 불필요
  ```bash
  ./venv/bin/pip install weasyprint
  ```

## 3. 실행

```bash
# 367048 페이지 전체 → wikidocs_extracted.pdf (pdfkit)
./run.sh

# 옵션 지정 예시
./run.sh --page 367048 --output mybook.pdf --engine weasyprint
./run.sh --limit 10            # 앞쪽 10개 챕터만
./run.sh --delay 2.0           # 페이지 간 2초 지연
```

또는 직접:

```bash
source venv/bin/activate
python wikidocs_to_pdf.py --page 367048 --output wikidocs_extracted.pdf
```

## 4. CLI 옵션

| 옵션 | 기본값 | 설명 |
|------|--------|------|
| `--page`   | `367048` | 시작 페이지 ID |
| `--output` | `wikidocs_extracted.pdf` | 출력 파일명 |
| `--engine` | `pdfkit` | `pdfkit` 또는 `weasyprint` |
| `--delay`  | `1.5` | 페이지 간 대기 시간(초) |
| `--limit`  | (없음) | 앞에서부터 N개 페이지만 처리 |

## 5. 주의

- **샌드박스(이 대화 환경)에서는 `wikidocs.net` 접근이 프록시에 의해 차단**됩니다.
  반드시 **본인 PC에서** 위 명령을 실행하세요.
- 크롤링 시 `--delay` 로 서버에 부하를 주지 않도록 합니다.
- 대상 사이트의 이용약관/저작권을 준수하세요.
