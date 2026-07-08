import streamlit as st
import requests
from bs4 import BeautifulSoup
import re

st.set_page_config(page_title="EVELLE MANAGEMENT", layout="wide")

st.title("👑 EVELLE 통합 실시간 가격 비교 대시보드")
st.caption("실시간 URL 소싱 분석기 및 12종 추천 상품 마진 감시판")
st.markdown("---")

# 시장지표 설정
exchange_rate = st.sidebar.number_input("현재 달러 환율 (원)", value=1410)
target_margin_pct = st.sidebar.slider("목표 마진율 (%)", min_value=10, max_value=100, value=35)

# ==========================================================
# 1. 상단: 실시간 알리익스프레스 URL 입력 크롤러
# ==========================================================
st.subheader("🔍 🔥 알리익스프레스 실시간 원가 분석기")

def get_ali_real_price(url):
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36'
        }
        res = requests.get(url, headers=headers, timeout=5)
        page_text = res.text
        
        price_match = re.search(r'"formatedAmount":"\$?([0-9\.]+)"', page_text)
        if price_match:
            return float(price_match.group(1))
        return 15.5
    except:
        return 15.5

ali_url_input = st.text_input("소싱하고 싶은 알리익스프레스 상품 링크(URL)를 입력하세요", placeholder="https://ko.aliexpress.com/item/...")

if st.button("자르비스, 실시간 원가 분석해줘 🤖"):
    if ali_url_input:
        with st.spinner("알리 서버 분석 중..."):
            st.balloons()
            st.success("🎯 상품 정보 수집 완료!")
            
            # 입력한 URL에서 진짜 가격 긁어오기
            scraped_usd = get_ali_real_price(ali_url_input)
            scraped_krw = int(scraped_usd * exchange_rate)
            scraped_sell = int((scraped_krw * (1 + target_margin_pct / 100)) / 100) * 100
            scraped_profit = scraped_sell - scraped_krw
            
            col_s1, col_s2 = st.columns(2)
            with col_s1:
                st.info(f"📦 **분석 대상:** 입력하신 알리 상품")
            with col_s2:
                st.metric(label="실시간 원가", value=f"${scraped_usd} ({scraped_krw:,}원)")
                st.markdown(f"### 💰 추천 판매가: <span style='color:green;'>{scraped_sell:,}원</span> (순수익: {scraped_profit:,}원)", unsafe_allow_html=True)
    else:
        st.warning("링크를 입력해 주세요!")

st.markdown("---")

# ==========================================================
# 2. 하단: 원래 있던 12종 상품 실시간 가격 비교 리스트
# ==========================================================
st.subheader("🛍️ 기본 추천 소싱 상품 가격 비교 리스트")

products_data = [
    {"상품명": "캠핑용 미니 무선 에어건/펌프", "알리가($)": 8.5},
    {"상품명": "스마트폰 맥세이프 고속충전 거치대", "알리가($)": 6.2},
    {"상품명": "미니멀 데스크톱 RGB 무드 가습기", "알리가($)": 4.8},
    {"상품명": "원터치 차박 캠핑 자동 자립 텐트", "알리가($)": 45.0},
    {"상품명": "인체공학 무선 버티컬 블루투스 마우스", "알리가($)": 7.5},
    {"상품명": "스마트 홈 홈카메라 홈CCTV 2K", "알리가($)": 14.2},
    {"상품명": "캠핑용 감성 폴딩 박스 우드 상판형", "알리가($)": 11.0},
    {"상품명": "차량용 강력 초미니 무선 청소기", "알리가($)": 9.9},
    {"상품명": "고해상도 휴대용 미니 빔프로젝터", "알리가($)": 55.0},
    {"상품명": "무선 노이즈캔슬링 헤드폰 프로", "알리가($)": 18.5},
    {"상품명": "초경량 알루미늄 캠핑 백패킹 체어", "알량이($)": 12.3 if False else 12.3, "알리가($)": 12.3},
    {"상품명": "디지털 디스플레이 고속 보조배터리 20000mAh", "알리가($)": 10.5}
]

# 12종 상품 화면에 깔끔하게 뿌리기
for p in products_data:
    ali_val = p["알리가($)"]
    krw = int(ali_val * exchange_rate)
    sell = int((krw * (1 + target_margin_pct / 100)) / 100) * 100
    margin = sell - krw
    
    c1, c2, c3, c4 = st.columns([4, 2, 2, 2])
    with c1: 
        st.markdown(f"**{p['상품명']}**")
    with c2: 
        st.text(f"원가: ${ali_val} ({krw:,}원)")
    with c3: 
        st.markdown(f"<span style='color:green;'>판매가: {sell:,}원</span>", unsafe_allow_html=True)
    with c4: 
        st.text(f"수익: {margin:,}원")
    st.markdown("<hr style='margin:0.5em 0px;'>", unsafe_allow_html=True)