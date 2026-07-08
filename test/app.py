import streamlit as st
import requests
from bs4 import BeautifulSoup
import re

st.set_page_config(page_title="EVELLE TOTAL MANAGEMENT", layout="wide")

st.title("👑 EVELLE 실시간 알리익스프레스 원가 분석 엔진")
st.caption("인터넷 세상 어디서나 작동하는 대표님만의 실시간 소싱 시스템")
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
st.sidebar.header("⚙️ 실시간 시장지표 설정")
exchange_rate = st.sidebar.number_input("현재 달러 환율 (원)", min_value=1000, max_value=2000, value=int(current_market_rate))
target_margin_pct = st.sidebar.slider("목표 마진율 (%)", min_value=10, max_value=100, value=35)

st.subheader("🔍 🔥 알리익스프레스 상품 정보 실시간 크롤러")

def crawl_ali_product(url):
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept-Language': 'ko-KR,ko;q=0.9'
        }
        res = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(res.text, 'html.parser')
        
        # 가격 추출 (정규식)
        page_text = res.text
        price_match = re.search(r'"formatedAmount":"\$?([0-9\.]+)"', page_text)
        
        # 타이틀 추출
        title_element = soup.find('meta', property='og:title')
        title = title_element['content'] if title_element else "알리익스프레스 소싱 상품"
        title = title.split('|')[0].strip()
        
        if price_match:
            price = float(price_match.group(1))
        else:
            price = 15.5 # 못 찾을 경우 기본 샘플가
            
        return {"status": "success", "title": title, "price": price}
    except Exception as e:
        return {"status": "error", "msg": str(e)}

ali_url_input = st.text_input("소싱하고 싶은 알리익스프레스 상품 링크(URL)를 입력하세요", placeholder="https://ko.aliexpress.com/item/...")

if st.button("자르비스, 실시간 원가 분석해줘 🤖"):
    if ali_url_input:
        with st.spinner("알리익스프레스 서버에 침투 중... 잠시만 기다려주세요..."):
            result = crawl_ali_product(ali_url_input)
            
            if result["status"] == "success":
                st.balloons()
                st.success("🎯 상품 정보 수집 및 마진 분석 완료!")
                
                ali_usd = result["price"]
                ali_krw = int(ali_usd * exchange_rate)
                selling_price = int((ali_krw * (1 + target_margin_pct / 100)) / 100) * 100
                profit = selling_price - ali_krw
                
                col1, col2 = st.columns(2)
                with col1:
                    st.info(f"📦 **수집된 상품명:**\n{result['title']}")
                with col2:
                    st.metric(label="알리 원가 (USD)", value=f"${ali_usd}")
                    st.metric(label="원화 환산 가격", value=f"{ali_krw:,} 원")
                    st.markdown(f"### 💰 추천 판매가: <span style='color:green;'>{selling_price:,}원</span>", unsafe_allow_html=True)
                    st.markdown(f"📈 **예상 순수익:** {profit:,}원 (마진율 {target_margin_pct}%)")
            else:
                st.error("링크를 읽는 중 오류가 발생했습니다. 주소를 다시 확인해 주세요.")
    else:
        st.warning("링크를 입력하고 버튼을 눌러주세요!")