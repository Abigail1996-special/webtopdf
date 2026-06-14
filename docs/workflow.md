# 위키독스 순차 크롤링 → 단일 PDF 변환 워크플로우

## 1. 목적

위키독스(`wikidocs.net`)의 한 책(book)을 구성하는 여러 페이지를 자동으로 순회·수집하여
하나의 PDF 문서로 묶는다. 대화창 환경에서는 외부 네트워크에 연속 접근하여
파일을 다운로드/렌더링하는 데 제한이 있으므로, 동일한 작업을 **로컬 환경에서
즉시 마무리**할 수 있도록 Python 자동화 스크립트로 구현한다.

- 시작 페이지: `367048` (예시)
- 출력: `wikidocs_extracted.pdf` (단일 PDF)

## 2. 처리 흐름

```
시작 페이지(367048)
   │  HTML 요청 (User-Agent 위장)
   ▼
좌측 목차(TOC) 파싱  ──►  '/숫자' 형태의 페이지 ID 리스트 추출 (중복 제거, 순서 유지)
   │
   ▼
각 페이지 순차 크롤링 (time.sleep 지연으로 서버 부하 방지)
   │   - 제목  : .page-header h1
   │   - 본문  : .page-content
   ▼
HTML 병합  ──►  챕터마다 page-break-before 삽입
   │
   ▼
PDF 렌더링 (pdfkit + wkhtmltopdf  또는  weasyprint)
   │
   ▼
wikidocs_extracted.pdf
```

## 3. 단계별 상세

1. **목차 추출** — 시작 페이지의 HTML을 분석해 좌측 메뉴(`.list-group a.list-group-item`)에
   매핑된 전체 목차의 페이지 ID를 리스트로 추출한다. 목차를 찾지 못하면 시작
   페이지 한 개만 처리한다.
2. **순차 수집** — 루프를 돌면서 `--delay`(기본 1.5초) 간격으로 각 페이지 본문
   (`.page-content`)과 제목을 HTML 문자열로 결합한다. 네트워크 오류가 나는
   페이지는 건너뛰고 계속 진행한다(`try/except`).
3. **페이지 분할** — CSS `page-break-before: always;` 를 주입하여 챕터별로 PDF
   페이지가 깔끔하게 나뉘도록 한다.
4. **PDF 컴파일** — 병합된 HTML을 PDF 엔진이 한 권의 문서로 렌더링한다.

## 4. 설계상의 보완점 (원본 대비)

- **재시도 정책**: `requests.Session` + `urllib3 Retry` 로 일시적 5xx/429 자동 재시도.
- **다중 셀렉터 폴백**: 목차/본문 셀렉터가 바뀌어도 대체 셀렉터로 추출 시도.
- **PDF 엔진 선택**: `wkhtmltopdf` 가 없을 때 순수 파이썬 `weasyprint` 로 대체 가능.
- **CLI 인자화**: `--page`, `--output`, `--engine`, `--delay`, `--limit` 지원.
  특정 주요 챕터만 원하면 `--limit 10` 처럼 앞쪽 N개만 처리할 수 있다.

## 5. 실행 환경 제약 (중요)

- 이 작업이 수행된 **샌드박스에서는 보안 프록시가 `wikidocs.net` 접근을 차단(HTTP 403)**
  하므로 실제 크롤링은 **사용자 PC(예: macOS)에서 직접 실행**해야 한다.
- `pdfkit` 는 시스템에 `wkhtmltopdf` 바이너리가 설치되어 있어야 한다.
  macOS: `brew install wkhtmltopdf`. 설치가 어려우면 `--engine weasyprint` 사용.

자세한 설치/실행 방법은 [`README.md`](./README.md) 참고.
