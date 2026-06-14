#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
위키독스(wikidocs.net) 순차 크롤링 및 PDF 생성 스크립트
---------------------------------------------------------
시작 페이지의 좌측 목차(TOC)를 파싱하여 각 페이지를 순차적으로 크롤링하고,
본문 HTML을 하나로 병합한 뒤 단일 PDF 파일로 렌더링합니다.

PDF 엔진:
  - pdfkit  : 시스템에 wkhtmltopdf 설치 필요 (기본값)
  - weasyprint : 순수 파이썬 기반, 시스템 바이너리 불필요 (--engine weasyprint)

사용 예:
  python wikidocs_to_pdf.py --page 367048 --output wikidocs_book.pdf
  python wikidocs_to_pdf.py --page 367048 --engine weasyprint --limit 10
"""

import argparse
import re
import sys
import time

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://wikidocs.net"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

HTML_HEAD = """<html>
<head>
    <meta charset="utf-8">
    <style>
        body { font-family: 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif;
               line-height: 1.6; padding: 20px; }
        img { max-width: 100%; height: auto; }
        pre { background-color: #f4f4f4; padding: 15px; border-radius: 5px;
              white-space: pre-wrap; word-wrap: break-word; }
        code { background-color: #f4f4f4; padding: 2px 4px; border-radius: 3px; }
        h1 { color: #2c3e50; border-bottom: 2px solid #eee;
             padding-bottom: 10px; margin-top: 40px; }
        h2, h3 { color: #34495e; margin-top: 25px; }
        table { border-collapse: collapse; width: 100%; }
        th, td { border: 1px solid #ddd; padding: 8px; }
        .page-break { page-break-before: always; }
    </style>
</head>
<body>
"""


def make_session():
    """재시도 정책이 적용된 requests 세션을 생성한다."""
    session = requests.Session()
    session.headers.update(HEADERS)
    try:
        from requests.adapters import HTTPAdapter
        from urllib3.util.retry import Retry

        retry = Retry(
            total=3, backoff_factor=1.0,
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=("GET",),
        )
        adapter = HTTPAdapter(max_retries=retry)
        session.mount("https://", adapter)
        session.mount("http://", adapter)
    except Exception:
        pass
    return session


def extract_toc(soup):
    """좌측 네비게이션(목차)에서 페이지 ID 리스트를 추출한다.

    wikidocs.net 현재 구조:
      - <a class="list-group-item toc-item" data-id="367049" href="javascript:page(367049)">
      - data-id 속성 또는 javascript:page(ID) 형태가 주로 사용됨
    기존 /숫자 href 방식도 하위호환으로 지원.
    """
    page_ids = []

    # 1) 우선: data-id 속성 (현재 wikidocs TOC 구조)
    data_id_selectors = [
        ".list-group-toc a[data-id]",
        ".list-group a[data-id]",
        "a.toc-item[data-id]",
        "a.list-group-item[data-id]",
        "[data-id].toc-item",
        "[data-id].list-group-item",
    ]
    for sel in data_id_selectors:
        for el in soup.select(sel):
            did = el.get("data-id")
            if did and did.isdigit():
                page_ids.append(did)
        if page_ids:
            break

    # 2) Fallback: href 또는 javascript:page(ID)
    if not page_ids:
        selectors = [
            ".list-group a.list-group-item",
            "a.list-group-item",
            "#toc a",
            ".nav a",
            "a[href]",
        ]
        for selector in selectors:
            for link in soup.select(selector):
                href = link.get("href") or ""
                # javascript:page(12345) 형태
                m = re.search(r"page\((\d+)\)", href)
                if m:
                    page_ids.append(m.group(1))
                    continue
                clean_id = href.strip("/").split("/")[0].split("#")[0]
                if clean_id.isdigit():
                    page_ids.append(clean_id)
            if page_ids:
                break

    # 중복 제거 (순서 유지)
    return list(dict.fromkeys(page_ids))


def fetch_page_html(session, pid):
    """페이지 한 개의 제목+본문 HTML 조각을 반환한다."""
    res = session.get(f"{BASE_URL}/{pid}", timeout=30)
    res.raise_for_status()
    soup = BeautifulSoup(res.text, "html.parser")

    title = soup.select_one(".page-header h1") or soup.select_one("h1")
    content = (
        soup.select_one(".page-content")
        or soup.select_one("#load_content")
        or soup.select_one("article")
    )

    chunk = ""
    if title:
        chunk += f"<h1>{title.get_text(strip=True)}</h1>\n"
    chunk += str(content) if content else "<p>본문 텍스트를 찾을 수 없습니다.</p>"
    chunk += "<div class='page-break'></div>\n"
    return chunk


def render_pdf(html, output, engine):
    """HTML 문자열을 PDF로 렌더링한다."""
    if engine == "weasyprint":
        from weasyprint import HTML
        HTML(string=html).write_pdf(output)
        return

    import pdfkit
    options = {
        "page-size": "A4",
        "margin-top": "1in", "margin-right": "0.75in",
        "margin-bottom": "1in", "margin-left": "0.75in",
        "encoding": "UTF-8",
        "custom-header": [("Accept-Encoding", "gzip")],
        "no-outline": None,
        "enable-local-file-access": None,
    }
    pdfkit.from_string(html, output, options=options)


def generate_wikidocs_pdf(start_page_id, output_pdf, engine="pdfkit",
                          delay=1.5, limit=None):
    session = make_session()

    print(f"[{start_page_id}] 페이지에서 목차(TOC) 정보를 가져옵니다...")
    res = session.get(f"{BASE_URL}/{start_page_id}", timeout=30)
    res.raise_for_status()
    soup = BeautifulSoup(res.text, "html.parser")

    page_ids = extract_toc(soup)
    if not page_ids:
        print("목차를 찾지 못했습니다. 단일 페이지로 진행합니다.")
        page_ids = [str(start_page_id)]
    else:
        print(f"총 {len(page_ids)}개의 페이지 링크를 확인했습니다.")

    if limit:
        page_ids = page_ids[:limit]
        print(f"--limit 적용: 앞쪽 {len(page_ids)}개 페이지만 처리합니다.")

    html = HTML_HEAD
    for idx, pid in enumerate(page_ids, 1):
        print(f"[{idx}/{len(page_ids)}] 페이지 {pid} 내용 수집 중...")
        try:
            html += fetch_page_html(session, pid)
        except Exception as exc:
            print(f"  페이지 {pid} 수집 중 에러 발생: {exc}")
            continue
        time.sleep(delay)  # 서버 부하 방지

    html += "</body></html>"

    print("\n수집 완료! PDF 렌더링을 시작합니다...")
    try:
        render_pdf(html, output_pdf, engine)
        print(f"✅ 성공적으로 PDF가 생성되었습니다: {output_pdf}")
    except Exception as exc:
        print(f"❌ PDF 변환 실패: {exc}")
        if engine == "pdfkit":
            print("OS에 wkhtmltopdf가 설치/PATH 등록되어 있는지 확인하세요.")
            print("또는 --engine weasyprint 옵션으로 재시도해 보세요.")
        sys.exit(1)


def parse_args():
    parser = argparse.ArgumentParser(description="위키독스 크롤링 → PDF 생성")
    parser.add_argument("--page", default="367048", help="시작 페이지 ID")
    parser.add_argument("--output", default="wikidocs_extracted.pdf",
                        help="출력 PDF 파일명")
    parser.add_argument("--engine", default="pdfkit",
                        choices=["pdfkit", "weasyprint"], help="PDF 렌더링 엔진")
    parser.add_argument("--delay", type=float, default=1.5,
                        help="페이지 간 대기 시간(초)")
    parser.add_argument("--limit", type=int, default=None,
                        help="처리할 페이지 수 제한(앞에서부터)")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    generate_wikidocs_pdf(
        args.page, args.output,
        engine=args.engine, delay=args.delay, limit=args.limit,
    )
