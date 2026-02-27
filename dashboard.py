import streamlit as st
import pandas as pd
import sqlite3
import os
import plotly.express as px
import plotly.graph_objects as go

# =================================================================
# [데이터 전문가용 더미 데이터 영역]
# 사용자가 스크립트만으로 즉시 테스트할 수 있도록 하드코딩된 데이터 제공
# =================================================================
DUMMY_DATA = [
    {
        "title": "[동부이촌동] 귀한 1층 대로변 카페", "businessLargeCodeName": "휴게음식점", 
        "businessMiddleCodeName": "커피점/카페", "nearSubwayStation": "이촌역",
        "deposit": 45000, "monthlyRent": 1700, "premium": 19000, "maintenanceFee": 90, "size": 16.53
    },
    {
        "title": "강남역 서초대로 상가", "businessLargeCodeName": "일반음식점", 
        "businessMiddleCodeName": "한식단품", "nearSubwayStation": "강남역",
        "deposit": 50000, "monthlyRent": 3500, "premium": 25000, "maintenanceFee": 150, "size": 33.05
    }
]

# =================================================================
# [데이터 분석 로직: 전처리 및 로드]
# =================================================================
@st.cache_data
def get_processed_data():
    db_path = os.path.join(os.getcwd(), 'data', 'nemo_data.db')
    
    # 1. 데이터 로드 (DB 연동 우선, 부재 시 더미 데이터 활용)
    if os.path.exists(db_path):
        conn = sqlite3.connect(db_path)
        df = pd.read_sql_query("SELECT * FROM stores", conn)
        conn.close()
    else:
        df = pd.DataFrame(DUMMY_DATA)

    # 2. 데이터 형변환 및 예외 처리
    numeric_cols = ['deposit', 'monthlyRent', 'premium', 'maintenanceFee', 'size']
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

    # 3. [데이터 전처리 핵심 규칙: 금액 단위 변환]
    # 천원 단위를 10으로 나누어 '만원' 단위의 연속형 변수로 변환
    target_cols = ['deposit', 'monthlyRent', 'premium', 'maintenanceFee']
    for col in target_cols:
        df[col] = df[col] / 10
    
    return df

# =================================================================
# [대시보드 메인 레이아웃 설계]
# =================================================================
st.set_page_config(page_title="Nemo Store EDA Dashboard", layout="wide")

# 사이드바 메뉴 구성
st.sidebar.title("🩺 Nemo Data Expert")
menu = st.sidebar.radio(
    "탐색적 데이터 분석(EDA) 메뉴",
    ["데이터 개요", "단일 변수(분포) 분석", "다중 변수(상관) 분석", "범주형(그룹) 분석"]
)

# 데이터 로드
df = get_processed_data()

# -----------------------------------------------------------------
# 탭 1: 데이터 개요 (Data Overview)
# -----------------------------------------------------------------
if menu == "데이터 개요":
    st.header("📊 데이터 개요 및 기초 통계")
    
    st.subheader("📋 Raw Data (Top 100)")
    st.dataframe(df.head(100), use_container_width=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("📍 주요 수치형 변수 요약 통계")
        st.write(df.describe().T)
    
    with col2:
        st.subheader("❓ 결측치 정보")
        missing_info = df.isnull().sum()
        st.write(missing_info[missing_info > 0] if not missing_info[missing_info > 0].empty else "결측치 없음")

# -----------------------------------------------------------------
# 탭 2: 단일 변수 분석 (Univariate Analysis)
# -----------------------------------------------------------------
elif menu == "단일 변수(분포) 분석":
    st.header("📉 데이터 분포 분석")
    st.write("만원(만원) 및 면적(㎡) 단위의 연속형 변수 분포를 파악합니다.")

    target_var = st.selectbox("분석할 변수를 선택하세요", ["monthlyRent", "deposit", "premium", "size"])
    
    c1, c2 = st.columns(2)
    
    with c1:
        st.subheader(f"🏠 {target_var} 히스토그램")
        fig_hist = px.histogram(df, x=target_var, marginal="rug", 
                                title=f"{target_var} 빈도 분포", 
                                opacity=0.7, color_discrete_sequence=['#1f77b4'])
        st.plotly_chart(fig_hist, use_container_width=True)

    with c2:
        st.subheader(f"📦 {target_var} 박스플롯")
        fig_box = px.box(df, y=target_var, points="all", 
                         title=f"{target_var} 이상치 및 사분위수",
                         color_discrete_sequence=['#ff7f0e'])
        st.plotly_chart(fig_box, use_container_width=True)

# -----------------------------------------------------------------
# 탭 3: 다중 변수 분석 (Bivariate/Correlation Analysis)
# -----------------------------------------------------------------
elif menu == "다중 변수(상관) 분석":
    st.header("🖇️ 상관관계 및 다변량 분석")
    
    # 산점도 분석
    st.subheader("📐 면적 vs 임대 조건 산점도")
    y_axis = st.selectbox("Y축 (금액 단위: 만원)", ["monthlyRent", "deposit", "premium"])
    fig_scatter = px.scatter(df, x="size", y=y_axis, 
                             color="businessMiddleCodeName", 
                             size="viewCount" if "viewCount" in df.columns else None,
                             hover_data=["title", "number"] if "number" in df.columns else ["title"],
                             trendline="ols", labels={"size": "전용면적(㎡)"})
    st.plotly_chart(fig_scatter, use_container_width=True)

    # 히트맵 분석
    st.subheader("🔥 주요 수치형 변수간 상관계수")
    corr_df = df.select_dtypes(include=['float64', 'int64']).corr()
    fig_heatmap = px.imshow(corr_df, text_auto=True, color_continuous_scale='RdBu_r', aspect="auto")
    st.plotly_chart(fig_heatmap, use_container_width=True)

# -----------------------------------------------------------------
# 탭 4: 범주형 데이터 분석 (Categorical Analysis)
# -----------------------------------------------------------------
elif menu == "범주형(그룹) 분석":
    st.header("🏘️ 상권 및 업종별 비교 분석")
    
    # 업종별 빈도
    st.subheader("🏢 업종별 매물 등록 현황")
    group_col = st.selectbox("그룹 기준 선택", ["businessLargeCodeName", "businessMiddleCodeName"])
    type_counts = df[group_col].value_counts().reset_index()
    fig_bar = px.bar(type_counts, x=group_col, y="count", 
                     text="count", color=group_col,
                     title=f"{group_col}별 매물수")
    st.plotly_chart(fig_bar, use_container_width=True)

    # 지하철역별 통계
    st.subheader("🚉 주요 역세권별 평균 임대료/권리금")
    if "nearSubwayStation" in df.columns:
        # 역명만 추출 (문자열 전처리 필요할 수 있음)
        df['station_simple'] = df['nearSubwayStation'].str.split('(').str[0].str.split(',').str[0]
        station_avg = df.groupby('station_simple')[['monthlyRent', 'premium']].mean().sort_values('monthlyRent', ascending=False).reset_index()
        
        fig_avg = px.bar(station_avg.head(15), x='station_simple', y=['monthlyRent', 'premium'],
                         barmode='group', title="상위 15개 역세권 평균 시세 (만원)")
        st.plotly_chart(fig_avg, use_container_width=True)
    else:
        st.info("지하철역 정보가 없습니다.")

# 하단 캡션
st.divider()
st.caption("Expert-grade Nemo Store EDA Dashboard | Built by Python & Streamlit Expert")
