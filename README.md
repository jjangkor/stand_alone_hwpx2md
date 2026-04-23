# HWPX → MD 변환기

HWP / HWPX 파일을 마크다운(.md)으로 변환하는 Streamlit 스탠드얼론 앱.

## 기능

- HWP / HWPX 파일 다중 업로드 (드래그앤드롭)
- 변환 결과 개별 다운로드 / ZIP 일괄 다운로드 / 지정 폴더 저장
- 변환된 마크다운 텍스트 미리보기
- 문서 내 이미지 → `[그림]` 자동 대체
- 변환 실패 파일은 건너뛰고 오류 목록 표시

## 설치

Python 3.10 이상 필요.

```bash
pip install -r requirements.txt
```

## 실행

```bash
python -m streamlit run app.py
```

브라우저에서 http://localhost:8501 접속.

## 파일 구조

```
hwpx2md/
├── app.py           # Streamlit UI
├── converter.py     # pyhwp2md 변환 로직
├── requirements.txt
└── README.md
```

## 사용된 라이브러리

- [pyhwp2md](https://github.com/pitzcarraldo/pyhwp2md) — HWP/HWPX → Markdown 변환
- [Streamlit](https://streamlit.io) — 웹 UI

## 감사의 말

이 앱의 핵심 변환 기능은 **pitzcarraldo**님이 개발한 오픈소스 라이브러리 [pyhwp2md](https://github.com/pitzcarraldo/pyhwp2md) 덕분에 구현할 수 있었습니다. 좋은 라이브러리를 공개해 주셔서 감사합니다.
