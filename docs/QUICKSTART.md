# 실행 빠른 시작 (Quick Start)

다음에 바로 실행할 수 있도록 정리한 명령 모음입니다.
(전체 설계는 [`workflow.md`](./workflow.md), 옵션 설명은 [`README.md`](./README.md) 참고)

## 한 번에 실행

```bash
cd /Users/kevin/Project/webtopdf/fable5
./setup.sh                                        # venv 생성 + 패키지 설치 (최초 1회)
brew install wkhtmltopdf                          # PDF 엔진 (또는 아래 weasyprint)
./run.sh --page 367048 --output wikidocs_extracted.pdf
```

## 단계별 설명

### 1. 프로젝트 폴더로 이동
```bash
cd /Users/kevin/Project/webtopdf/fable5
```

### 2. 가상환경 생성 + 패키지 설치 (최초 1회만)
```bash
./setup.sh
```
- `venv/` 가상환경을 만들고 `requests`, `beautifulsoup4`, `pdfkit` 를 설치합니다.
- 이미 `venv/` 가 있으면 다시 실행할 필요 없습니다.

### 3. PDF 엔진 준비 (택 1, 최초 1회만)
```bash
brew install wkhtmltopdf            # 방법 A: pdfkit 기본 엔진 (권장)
# 또는
./venv/bin/pip install weasyprint   # 방법 B: 시스템 설치 없이 순수 파이썬
```

### 4. 크롤링 → PDF 생성
```bash
./run.sh --page 367048 --output wikidocs_extracted.pdf
```
weasyprint 를 쓰는 경우:
```bash
./run.sh --page 367048 --output wikidocs_extracted.pdf --engine weasyprint
```

## 자주 쓰는 변형

```bash
./run.sh                                   # 기본값(367048 전체 → wikidocs_extracted.pdf)
./run.sh --limit 10                        # 앞쪽 10개 챕터만
./run.sh --page 12345 --output book.pdf    # 다른 책(페이지 ID) 변환
./run.sh --delay 2.0                       # 페이지 간 2초 지연(서버 부하 완화)
./run.sh --engine weasyprint               # wkhtmltopdf 없이 변환
```

## 두 번째 이후 실행 (요약)

`setup.sh` 와 엔진 설치는 최초 1회면 충분합니다. 이후에는:
```bash
cd /Users/kevin/Project/webtopdf/fable5
./run.sh --page 367048 --output wikidocs_extracted.pdf
```

## 문제 해결

| 증상 | 조치 |
|------|------|
| `venv가 없습니다` | `./setup.sh` 먼저 실행 |
| `wkhtmltopdf ... not found` | `brew install wkhtmltopdf` 또는 `--engine weasyprint` |
| 403 / 접근 차단 | 본인 Mac에서 실행 중인지 확인(샌드박스는 wikidocs 차단) |
| 목차가 안 잡힘 | 단일 페이지로 진행됨 → `--page` ID 확인 |
