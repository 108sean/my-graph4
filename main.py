import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# 1. 페이지 설정
st.set_page_config(
    page_title="K-콘텐츠 간행물 서브카테고리별 조회수 분석",
    page_icon="📊",
    layout="wide"
)

# 2. 타이틀 및 설명
st.title("📊 K-콘텐츠 간행물 서브카테고리별 조회수 대시보드")
st.markdown("간행물 데이터를 바탕으로 메인 카테고리 안의 **서브카테고리별 조회수** 현황을 시각화합니다.")

# 3. 가상 데이터 로드 (상위 카테고리와 서브카테고리 포함)
@st.cache_data
def load_data():
    np.random.seed(42)
    n_samples = 800
    
    # 카테고리 구조 매핑
    category_map = {
        '정책': ['정부지원', '규제개선', '진흥전략'],
        '산업': ['미디어', '웹툰/웹소설', '게임', '음원'],
        '트렌드': ['소비자조사', '해외진출', '신기술'],
        '기술': ['AI/DX', '메타버스/XR'],
        '문화/예술': ['콘텐츠IP', '공연전시']
    }
    
    categories = list(category_map.keys())
    selected_cats = np.random.choice(categories, size=n_samples)
    sub_cats = [np.random.choice(category_map[cat]) for cat in selected_cats]
    
    data = {
        'title': [f"간행물 제목 {i+1}" for i in range(n_samples)],
        'category': selected_cats,
        'sub_category': sub_cats,
        'views': np.random.exponential(scale=100000, size=n_samples).astype(int) + 5000
    }
    return pd.DataFrame(data)

df = load_data()

# 4. 사이드바 - 메인 카테고리 선택 필터
st.sidebar.header("🔍 필터 옵션")
selected_main_cat = st.sidebar.selectbox(
    "메인 카테고리를 선택하세요:",
    options=df['category'].unique()
)

# 선택한 메인 카테고리에 해당하는 데이터만 필터링
filtered_df = df[df['category'] == selected_main_cat]

# 5. 핵심 지표 요약 (Metric)
col1, col2, col3 = st.columns(3)
with col1:
    st.metric(label="선택 카테고리 간행물 수", value=f"{len(filtered_df):,} 건")
with col2:
    st.metric(label="총 조회수 합계", value=f"{filtered_df['views'].sum():,} 회")
with col3:
    st.metric(label="평균 조회수", value=f"{int(filtered_df['views'].mean()):,} 회")

st.divider()

# 6. 집계 방식 선택 (총 조회수 vs 평균 조회수)
chart_type = st.radio(
    "📊 그래프 표현 방식을 선택하세요:",
    ("서브카테고리별 총 조회수", "서브카테고리별 평균 조회수"),
    horizontal=True
)

if chart_type == "서브카테고리별 총 조회수":
    grouped_df = filtered_df.groupby('sub_category')['views'].sum().reset_index()
    y_col = 'views'
    y_label = '총 조회수'
else:
    grouped_df = filtered_df.groupby('sub_category')['views'].mean().reset_index()
    y_col = 'views'
    y_label = '평균 조회수'

grouped_df = grouped_df.sort_values(by=y_col, ascending=False)

# 7. Plotly를 활용한 인터랙티브 막대 그래프
fig = px.bar(
    grouped_df,
    x='sub_category',
    y=y_col,
    color='sub_category',
    text=grouped_df[y_col].apply(lambda x: f"{x:,.0f}"),
    title=<b>[{selected_main_cat}] 서브카테고리별 {y_label} 현황</b>,
    labels={'sub_category': '서브카테고리', y_col: y_label}
)

fig.update_traces(textposition='outside')
fig.update_layout(xaxis_title="서브카테고리", yaxis_title=y_label, showlegend=False)

st.plotly_chart(fig, use_container_width=True)

# 8. 원본 데이터 테이블 확인
with st.expander("📋 필터링된 원본 데이터 보기"):
    st.dataframe(filtered_df, use_container_width=True)
