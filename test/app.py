import streamlit as st
import requests
from bs4 import BeautifulSoup
import re

st.set_page_config(page_title="EVELLE TOTAL MANAGEMENT", layout="wide")

st.title("👑 EVELLE 통합 마켓플레이스 & 마진 분석 시스템")
st.caption("실시간 환율 연동 및 네이버 스마트스토어 / 쿠팡 윙 API 동시 제어 대시보드")
st.markdown("---")

# 1. 실시간 네이버 환율 크롤링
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
        return 1400.0, "🟡 기본값 대체 (1,400원)"

current_market_rate, rate_status_msg = get_realtime_exchange_rate()

# 사이드바 세팅
st.sidebar.header("🔑 1. 마켓 API 연동 세팅")
with st.sidebar.expander("🟢 네이버 스마트스토어 연동"):
    st.text_input("네이버 Client ID", value="TEST_NAVER_ID", type="password")
    st.text_input("네이버 Client Secret", value="TEST_NAVER_SECRET", type="password")

st.sidebar.markdown("---")
st.sidebar.header("⚙️ 2. 실시간 시장지표 설정")
exchange_rate = st.sidebar.number_input("현재 달러 환율 (원)", min_value=1000, max_value=2000, value=int(current_market_rate))
target_margin_pct = st.sidebar.slider("목표 마진율 (%)", min_value=10, max_value=100, value=35)

# 메인 화면 탭 구성
tab1, tab2 = st.tabs(["🛍️ 소싱 & 마켓 제어 매니저", "🤖 자르비스 반자동 발주 엔진"])

with tab1:
    st.subheader("🔍 🔥 알리익스프레스 상품 정보 실시간 크롤러")

    def crawl_ali_product(url):
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
                'Accept-Language': 'ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7',
            }
            res = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(res.text, 'html.parser')
            
            title_element = soup.find('meta', property='og:title')
            title = title_element['content'] if title_element else "알리익스프레스 소싱 상품"
            title = title.split('|')[0].strip()
            
            price = None
            page_text = res.text
            price_match = re.search(r'"formatedAmount":"\$?([0-9\.]+)"', page_text)
            if price_match:
                price = float(price_match.group(1))
            else:
                desc_element = soup.find('meta', property='og:description')
                if desc_element:
                    desc = desc_element['content']
                    usd_match = re.search(r'US\s*\$\s*([0-9\.]+)', desc)
                    if usd_match:
                        price = float(usd_match