#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Windows 패키징(PyInstaller)용 진입점.

PyInstaller로 동결(frozen)된 실행파일에서는 함께 번들된 wkhtmltopdf 디렉터리를
PATH 맨 앞에 추가하여, pdfkit이 별도 설치 없이 wkhtmltopdf.exe를 찾도록 한다.
(기존 wikidocs_to_pdf.py는 수정하지 않고 그대로 호출.)
"""
import os
import sys

# Windows CP1252 콘솔에서 한글 argparse 출력 시 UnicodeEncodeError 방지
# frozen exe 환경에서 reconfigure()가 불안정할 수 있어 os.environ으로 선처리
import os
os.environ.setdefault("PYTHONUTF8", "1")
os.environ.setdefault("PYTHONIOENCODING", "utf-8")
try:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def _setup_bundled_wkhtmltopdf() -> None:
    """frozen 실행 시 번들된 wkhtmltopdf/bin 을 PATH 에 추가."""
    if getattr(sys, "frozen", False):
        base = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
        wk_bin = os.path.join(base, "wkhtmltopdf", "bin")
        if os.path.isdir(wk_bin):
            os.environ["PATH"] = wk_bin + os.pathsep + os.environ.get("PATH", "")


_setup_bundled_wkhtmltopdf()

import wikidocs_to_pdf as w  # noqa: E402  (PATH 설정 후 import)


def main() -> None:
    args = w.parse_args()
    w.generate_wikidocs_pdf(
        args.page,
        args.output,
        engine=args.engine,
        delay=args.delay,
        limit=args.limit,
    )


if __name__ == "__main__":
    main()
