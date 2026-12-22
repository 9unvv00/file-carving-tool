# 파일 카빙 도구

바이너리 파일에서 이미지 파일의 시그니처를 찾아 추출하는 Python 프로그램입니다. 파일을 선택하면 JPG, PNG, GIF의 시작과 끝을 검색하고 발견한 데이터를 별도 파일로 저장합니다.

제작: 정건우

## 주요 기능

- JPG, PNG, GIF 헤더와 푸터 검색
- 추출한 이미지를 `recovered_files` 폴더에 저장
- 분석 로그와 진행률 표시
- PyQt6 기반 그래픽 사용자 인터페이스

## 실행 환경

- Python 3
- PyQt6

Windows PowerShell에서 다음 명령을 순서대로 실행합니다.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .\filecarving.py
```

## 사용 방법

1. 프로그램에서 **Load Image & Start Carving** 버튼을 누릅니다.
2. 분석할 바이너리 파일이나 덤프 파일을 선택합니다.
3. 진행률과 로그를 확인합니다.
4. 프로그램을 실행한 폴더의 `recovered_files`에서 추출된 파일을 확인합니다.

## 동작 방식과 한계

파일을 메모리로 읽은 뒤 헤더와 그 뒤에 나오는 첫 번째 푸터를 기준으로 데이터를 추출합니다. 시그니처가 일치하더라도 정상 이미지가 아닐 수 있고, 파일이 조각나 있거나 푸터가 손상된 경우에는 복구가 어려울 수 있습니다. 이미지의 형식을 완전히 검증하는 기능은 포함되어 있지 않습니다.

같은 위치에서 다시 실행하면 `recovered_files`의 같은 이름 파일을 덮어쓸 수 있습니다. 이전 결과를 보관해야 한다면 실행 전에 다른 위치로 옮겨 주세요. 큰 입력 파일은 전체 크기만큼의 메모리가 필요할 수 있습니다.

## 파일 구성

```text
filecarving.py    카빙 및 GUI 소스코드
requirements.txt  실행에 필요한 Python 패키지
```
