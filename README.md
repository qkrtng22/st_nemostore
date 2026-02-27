# 🏪 Nemo Store 상가 매물 EDA 대시보드

Nemo Store API를 통해 수집된 상가 매물 데이터를 시각화하고 탐색적 데이터 분석(EDA)을 수행하는 Streamlit 대시보드입니다.

## 🚀 주요 기능
- **데이터 자동 수집**: `collect_nemo.py`를 통해 최신 매물 데이터를 SQLite DB에 저장
- **인터랙티브 EDA**: Plotly를 활용한 분포, 상관관계, 업종별 비교 분석
- **전문가급 UI/UX**: 한국인에게 익숙한 '만원' 단위 금액 변환 및 깔끔한 매물 상세 정보 제공

## 🛠 설치 및 실행 방법

### 1. 환경 설정 (uv 사용 시)
```bash
# 의존성 설치
uv pip install -r requirements.txt
```

### 2. 데이터 수집 (최초 1회 또는 갱신 시)
```bash
uv run collect_nemo.py
```

### 3. 대시보드 실행
```bash
uv run streamlit run dashboard.py
```

## 📂 파일 구조
- `dashboard.py`: 메인 대시보드 실행 파일
- `collect_nemo.py`: 데이터 크롤링 및 DB 저장 스크립트
- `requirements.txt`: 필수 라이브러리 목록
- `data/nemo_data.db`: 수집된 매물 데이터베이스
- `images/`: (생성 시) 시각화 결과 이미지 저장 폴더

## 💻 기술 스택
- **Language**: Python 3.12+
- **Framework**: Streamlit
- **Analysis**: Pandas, Statsmodels
- **Visualization**: Plotly
- **Database**: SQLite3
