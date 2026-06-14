# Windows 실행파일(.exe) 빌드 — GitHub Actions

위키독스 크롤러(`wikidocs_to_pdf.py`)를 **Windows 단일 실행파일**로 패키징하는 방법.
GitHub에 올리면 Actions가 자동으로 `WebToPDF-cli.exe` 를 빌드합니다.

> 참고: `webtopdf/`(macOS SwiftUI 앱)는 애플 전용 프레임워크라 Windows로 빌드할 수 없습니다.
> Windows `.exe`로 만들 수 있는 것은 **크로스플랫폼인 이 Python 크롤러**입니다.

## 구성 파일

| 파일 | 역할 |
|------|------|
| `winbuild/entry.py` | PyInstaller 진입점. 동결 시 번들된 wkhtmltopdf를 PATH에 추가 후 기존 CLI 호출 |
| `.github/workflows/build-windows.yml` | windows-latest에서 PyInstaller로 `.exe` 빌드 |

기존 `wikidocs_to_pdf.py` 는 수정하지 않습니다(래퍼 방식).

## 동작 방식

1. `windows-latest` 러너에서 Python + 의존성 + PyInstaller 설치.
2. **wkhtmltopdf** 를 Chocolatey로 설치 → `wkhtmltopdf/bin` 으로 복사.
3. PyInstaller `--onefile` 로 `entry.py` 를 빌드하며 `--add-data` 로 wkhtmltopdf 동봉.
4. 실행 시 `entry.py` 가 번들된 wkhtmltopdf를 PATH에 추가 → `pdfkit` 이 별도 설치 없이 작동.
5. 결과 `.exe` 를 아티팩트로 업로드(태그 빌드는 Release에도 첨부).

## 트리거 방법

- **수동**: GitHub ▸ Actions ▸ *Build Windows EXE* ▸ **Run workflow**.
- **릴리스**: 버전 태그 push 시 자동 빌드 + Release 첨부.
  ```bash
  git tag v1.0.0
  git push origin v1.0.0
  ```

## 결과물 사용

- 빌드 완료 후 Actions 실행 페이지 ▸ Artifacts ▸ `WebToPDF-cli-windows` 다운로드.
- Windows에서:
  ```bat
  WebToPDF-cli.exe --page 367048 --output wikidocs.pdf
  WebToPDF-cli.exe --limit 10
  ```
- wkhtmltopdf가 내장되어 **추가 설치 불필요**(pdfkit 엔진).

## 로컬에서 직접 빌드(선택)

Windows PC에서:
```bat
pip install requests beautifulsoup4 pdfkit pyinstaller
choco install wkhtmltopdf -y
mkdir wkhtmltopdf\bin & copy "C:\Program Files\wkhtmltopdf\bin\*" wkhtmltopdf\bin
pyinstaller --onefile --name WebToPDF-cli --paths . --add-data "wkhtmltopdf;wkhtmltopdf" winbuild\entry.py
```

## 주의

- 이 `.exe` 는 **pdfkit(wkhtmltopdf)** 엔진만 내장합니다. `--engine weasyprint` 는
  GTK 런타임이 별도로 필요하여 기본 번들에서 제외했습니다.
- 저장소 루트가 `fable5/` 라는 가정입니다. 상위 폴더를 루트로 푸시하는 모노레포라면
  워크플로의 경로(`winbuild/entry.py`, `--paths .`)를 그에 맞게 조정하세요.
- 코드사인이 없으면 Windows SmartScreen 경고가 표시될 수 있습니다(서명 인증서로 해결).
