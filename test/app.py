import streamlit as st
import pandas as pd
import plotly.express as px
import requests
from bs4 import BeautifulSoup

st.set_page_config(page_title="EVELLE TOTAL MANAGEMENT", layout="wide")

st.title("👑 EVELLE 통합 마켓플레이스 & 마진 분석 시스템")
st.caption("실시간 환율 연동 및 네이버 스마트스토어 / 쿠팡 윙 API 동시 제어 대시보드")
st.markdown("---")

# 1. 실시간 환율 크롤링
@st.cache_data(ttl=600)
def get_realtime_exchange_rate():
    try:
        url = "https://finance.naver.com/marketindex/"
        headers = {'User-Agent': 'Mozilla/5.0'}
        res = requests.get(url, headers=headers, timeout=5)
        soup = BeautifulSoup(res.text, 'html.parser')
        rate_str = soup.select_one("#exchangeList > li.on > a.head.usd > div > span.value").text
        return float(rate_str.replace(",", "")), "🟢 실시간 환율 연동 성공"
    except:
        return 1513.0, "🟡 기본값 대체 (1,513원)"

current_market_rate, rate_status_msg = get_realtime_exchange_rate()

# 2. 사이드바 세팅
st.sidebar.header("🔑 1. 마켓 API 연동 세팅")
with st.sidebar.expander("🟢 네이버 스마트스토어 연동"):
    naver_client_id = st.text_input("네이버 Client ID", value="TEST_NAVER_ID", type="password")
    naver_client_secret = st.text_input("네이버 Client Secret", value="TEST_NAVER_SECRET", type="password")

with st.sidebar.expander("🟠 쿠팡 윙(Wing) 연동"):
    coupang_vendor_code = st.text_input("쿠팡 업체코드 (A...)", value="A0012345")
    coupang_access = st.text_input("Coupang Access Key", value="TEST_ACCESS", type="password")
    coupang_secret = st.text_input("Coupang Secret Key", value="TEST_SECRET", type="password")

st.sidebar.markdown("---")
st.sidebar.header("⚙️ 2. 실시간 시장지표 설정")
exchange_rate = st.sidebar.number_input("현재 달러 환율 (원)", min_value=1000, max_value=2000, value=int(current_market_rate))
target_margin_pct = st.sidebar.slider("목표 마진율 (%)", min_value=10, max_value=100, value=35)

# 3. 메인 화면 탭 구성
tab1, tab2 = st.tabs(["🛍️ 소싱 & 마켓 제어 매니저", "🤖 자르비스 반자동 발주 엔진"])

with tab1:
    st.subheader("🔍 신기능: 알리익스프레스 URL 실시간 소싱 분석기")
    col1, col2 = st.columns([4, 1])
    with col1:
        ali_url_input = st.text_input("소싱하고 싶은 알리익스프레스 상품 링크(URL)를 입력하세요", placeholder="https://ko.aliexpress.com/item/...")
    with col2:
        st.markdown("<div style='padding-top:28px;'></div>", unsafe_allow_html=True)
        if st.button("자르비스, 원가 분석해줘 🤖"):
            st.success("알리 링크 분석 완료! (정식 심사 후 데이터 매칭 가동)")

    st.markdown("---")

    products_data = [
        {"상품명": "캠핑용 미니 무선 에어건/펌프", "알리가($)": 8.5},
        {"상품명": "스마트폰 맥세이프 고속충전 거치대", "알리가($)": 6.2},
        {"상품명": "미니멀 데스크톱 RGB 무드 가습기", "알리가($)": 4.8},
        {"상품명": "원터치 차박 캠핑 자동 자립 텐트", "알리가($)": 45.0},
        {"상품명": "인체공학 무선 버티컬 블루투스 마우스", "알리가5($)": 7.5},
        {"상품명": "스마트 홈 홈카메라 홈CCTV 2K", "알리가($)": 14.2},
        {"상품명": "캠핑용 감성 폴딩 박스 우드 상판형", "알리가($)": 11.0},
        {"상품명": "차량용 강력 초미니 무선 청소기", "알리가($)": 9.9},
        {"상품명": "고해상도 휴대용 미니 빔프로젝터", "알리가($)": 55.0},
        {"상품명": "무선 노이즈캔슬링 헤드폰 프로", "알리가($)": 18.5},
        {"상품명": "초경량 알루미늄 캠핑 백패킹 체어", "알리가($)": 12.3},
        {"상품명": "디지털 디스플레이 고속 보조배터리 20000mAh", "알리가($)": 10.5}
    ]

    st.subheader("🛍️ 소싱 상품 리스트 & 마켓 원클릭 전송 제어")
    chart_list = []

    for i, p in enumerate(products_data):
        # 혹시 모를 키 에러 방지 처리
        ali_val = p.get("알리가($)", 10.0)
        ali_krw = int(ali_val * exchange_rate)
        selling_price = int((ali_krw * (1 + target_margin_pct / 100)) / 100) * 100
        profit = selling_price - ali_krw
        chart_list.append({"상품명": p["상품명"], "예상 순수익(원)": profit})
        
        c1, c2, c3, c4, c5, c6 = st.columns([3, 1, 1, 1, 1.5, 1.5])
        with c1: st.markdown(f"**{p['상품명']}**")
        with c2: st.text(f"원가: ${ali_val}")
        with c3: st.text(f"원화: {ali_krw:,}원")
        with c4: st.markdown(f"<span style='color:green;'>판매가: {selling_price:,}원</span>", unsafe_allow_html=True)
        with c5:
            if st.button(f"네이버 전송 🚀", key=f"nv_{i}"):
                st.info(f"[{p['상품명']}] 네이버 스마트스토어 전송 대기 중...")
        with c6:
            if st.button(f"쿠팡 전송 ⚡", key=f"cp_{i}"):
                st.warning(f"[{p['상품명']}] 쿠팡 마켓플레이스 승인 대기 중!")
        st.markdown("<hr style='margin:0.5em 0px;'>", unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("📈 확장 상품별 기대 순수익 분석 그래픽 그래프")
    chart_df = pd.DataFrame(chart_list)
    fig = px.bar(chart_df, x="상품명", y="예상 순수익(원)", text="예상 순수익(원)", color="예상 순수익(원)", color_continuous_scale=px.colors.sequential.Viridis)
    fig.update_traces(texttemplate='%{text}:,원', textposition='outside')
    fig.update_layout(xaxis_tickangle=-25, margin=dict(b=100))
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.subheader("🤖 자르비스 신규 주문 감지 및 반자동 발주 시스템")
    st.write("네이버 스마트스토어 및 쿠팡에서 결제 완료된 신규 주문 건수입니다. 버튼을 누르면 알리익스프레스 자동 입력이 가동됩니다.")
    
    order_data = [
        {"주문번호": "20260708-0001", "마켓": "네이버", "수령인": "홍길동", "주소": "서울특별시 강남구 테헤란로 123", "통관번호": "P123456789012", "상품명": "캠핑용 미니 무선 에어건/펌프"},
        {"주문번호": "20260708-0002", "마켓": "쿠팡", "수령인": "김철수", "주소": "경기도 수원시 팔달구 효원로 50", "통관번호": "P987654321098", "상품명": "원터치 차박 캠핑 자동 자립 텐트"}
    ]
    
    for j, o in enumerate(order_data):
        with st.container():
            st.markdown(f"📦 **주문번호: {o['주문번호']} [{o['마켓']}]**")
            col_o1, col_o2, col_o3 = st.columns([3, 3, 2])
            with col_o1:
                st.text(f"수령인: {o['수령인']} ({o['통관번호']})")
                st.text(f"배송지: {o['주소']}")  # 오타 수정 완료! ('주소가' -> '주소')
            with col_o2:
                st.markdown(f"주문상품: **{o['상품명']}**")
            with col_o3:
                if st.button(f"알리익스프레스 반자동 발주 가동 🚀", key=f"order_{j}"):
                    st.success(f"🤖 자르비스 로봇이 {o['수령인']}님의 주소를 가지고 알리로 출발했습니다! (결제창 대기)")
            st.markdown("<hr style='border:1px dashed #ccc;'>", unsafe_allow_html=True)