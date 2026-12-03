import streamlit as st
import pandas as pd
import plotly.express as px

# 1. 페이지 설정
st.set_page_config(
    page_title="K-콘텐츠 간행물 서브카테고리별 평균 조회수 분석",
    page_icon="📊",
    layout="wide"
)

# 2. 타이틀 및 설명
st.title("📊 K-콘텐츠 간행물 서브카테고리별 평균 서브조회수 대시보드")
st.markdown("모바일에서도 간편하게 데이터를 분석할 수 있습니다. 아래 버튼을 눌러 CSV 파일을 업로드해주세요!")

# 3. 파일 업로더
uploaded_file = st.file_uploader("📂 CSV 파일을 업로드하세요", type=['csv'])

if uploaded_file is not None:
    try:
        # 업로드된 파일 객체를 직접 pandas로 읽기
        df = pd.read_csv(uploaded_file, encoding='cp949')
    except UnicodeDecodeError:
        uploaded_file.seek(0)
        df = pd.read_csv(uploaded_file, encoding='utf-8')
    except Exception as e:
        st.error(f"파일을 읽는 중 오류가 발생했습니다: {e}")
        df = pd.DataFrame()

    if not df.empty:
        # 4. 사이드바 - 서브카테고리 멀티 선택 필터
        st.sidebar.header("🔍 필터 옵션")
        
        available_sub_cats = df['서브카테고리'].dropna().unique()
        
        selected_sub_cats = st.sidebar.multiselect(
            "조회할 서브카테고리를 선택하세요:",
            options=available_sub_cats,
            default=available_sub_cats
        )

        # 데이터 필터링
        filtered_df = df[df['서브카테고리'].isin(selected_sub_cats)].dropna(subset=['서브조회수'])

        # 5. 핵심 지표 요약 (Metric)
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric(label="분석 대상 서브게시물 수", value=f"{len(filtered_df):,} 건")
        with col2:
            st.metric(label="전체 서브조회수 합계", value=f"{filtered_df['서브조회수'].sum():,.0f} 회")
        with col3:
            overall_mean = filtered_df['서브조회수'].mean() if len(filtered_df) > 0 else 0
            st.metric(label="전체 평균 서브조회수", value=f"{overall_mean:,.1f} 회")

        st.divider()

        # 6. 서브카테고리별 평균 서브조회수 집계
        if not filtered_df.empty:
            grouped_df = filtered_df.groupby('서브카테고리')['서브조회수'].mean().reset_index()
            grouped_df = grouped_df.sort_values(by='서브조회수', ascending=False)

            # 7. Plotly를 활용한 인터랙티브 막대 그래프
            fig = px.bar(
                grouped_df,
                x='서브카테고리',
                y='서브조회수',
                color='서브카테고리',
                text=grouped_df['서브조회수'].apply(lambda x: f"{x:,.1f}"),
                title="<b>서브카테고리별 평균 서브조회수 현황</b>",
                labels={'서브카테고리': '서브카테고리', '서브조회수': '평균 서브조회수'}
            )

            fig.update_traces(textposition='outside')
            fig.update_layout(xaxis_title="서브카테고리", yaxis_title="평균 서브조회수", showlegend=False)

            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("선택된 조건에 해당하는 데이터가 없습니다.")

        # 8. 원본 데이터 테이블 확인
        with st.expander("📋 필터링된 원본 데이터 보기"):
            st.dataframe(filtered_df, use_container_width=True)
else:
    st.info("👆 위의 **'Browse files'** 버튼을 눌러 분석할 CSV 파일을 업로드해 주세요.")
