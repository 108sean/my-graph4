import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# 1. 페이지 설정
st.set_page_config(
    page_title="K-콘텐츠 간행물 카테고리별 조회수 분석",
    page_icon="📊",
    layout="wide"
)

# 2. 타이틀 및 설명
st.title("📊 K-콘텐츠 간행물 카테고리별 조회수 대시보드")
st.markdown("간행물 데이터를 기반으로 카테고리별 조회수 현황을 분석하고 막대 그래프로 시각화합니다.")

# 3. 데이터 로드 (실제 파일 사용 시: pd.read_csv('파일명.csv') 또는 pd.read_excel('파일명.xlsx'))
@st.cache_data
def load_data():
    # 예시 데이터 생성 (총 800행 규모)
    np.random.seed(42)
    n_samples = 800
    categories = ['정책', '산업', '트렌드', '기술', '문화/예술']
    
    data = {
        'title': [f"간행물 제목 {i+1}" for i in range(n_samples)],
        'category': np.random.choice(categories, size=n_samples, p=[0.3, 0.25, 0.2, 0.15, 0.1]),
        'sub_length': np.random.randint(5, 51, size=n_samples),
        'views': np.random.exponential(scale=100000, size=n_samples).astype(int) + 5000
    }
    return pd.DataFrame(data)

df = load_data()

# 4. 사이드바 - 필터 기능
st.sidebar.header("🔍 필터 옵션")
selected_categories = st.sidebar.multiselect(
    "조회할 카테고리를 선택하세요:",
    options=df['category'].unique(),
    default=df['category'].unique()
)

# 데이터 필터링
filtered_df = df[df['category'].isin(selected_categories)]

# 5. 핵심 지표 요약 (Metric)
col1, col2, col3 = st.columns(3)
with col1:
    st.metric(label="총 간행물 수", value=f"{len(filtered_df):,} 건")
with col2:
    st.metric(label="총 조회수 합계", value=f"{filtered_df['views'].sum():,} 회")
with col3:
    st.metric(label="평균 조회수", value=f"{int(filtered_df['views'].mean()):,} 회")

st.divider()

# 6. 카테고리별 조회수 집계 방식 선택
chart_type = st.radio(
    "📊 그래프 표현 방식을 선택하세요:",
    ("카테고리별 총 조회수", "카테고리별 평균 조회수"),
    horizontal=True
)

if chart_type == "카테고리별 총 조회수":
    # 카테고리별 총 조회수 집계
    grouped_df = filtered_df.groupby('category')['views'].sum().reset_index()
    y_col = 'views'
    y_label = '총 조회수'
else:
    # 카테고리별 평균 조회수 집계
    grouped_df = filtered_df.groupby('category')['views'].mean().reset_index()
    y_col = 'views'
    y_label = '평균 조회수'

# 정렬 (높은 순)
grouped_df = grouped_df.sort_values(by=y_col, ascending=False)

# 7. Plotly를 활용한 인터랙티브 막대 그래프 그리기
fig = px.bar(
    grouped_df,
    x='category',
    y=y_col,
    color='category',
    text=grouped_df[y_col].apply(lambda x: f"{x:,.0f}"),
    title=f"<b>카테고리별 {y_label} 현황</b>",
    labels={'category': '카테고리', y_col: y_label}
)

fig.update_traces(textposition='outside')
fig.update_layout(xaxis_title="카테고리", yaxis_title=y_label, showlegend=False)

# 스트림릿에 그래프 출력
st.plotly_chart(fig, use_container_width=True)

# 8. 원본 데이터 테이블 확인 탭
with st.expander("📋 필터링된 원본 데이터 보기"):
    st.dataframe(filtered_df, use_container_width=True)
