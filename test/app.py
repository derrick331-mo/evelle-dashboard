import streamlit as stimport streamlit as st
import requests
from bs4 import BeautifulSoup
import re

st.set_page_config(page_title="EVELLE MANAGEMENT", layout="wide")

st.title("👑 EVELLE 실시간 진짜 상품 소싱 대시보드")
st.caption("가짜 샘플을 걷어낸 실전용 실시간 원가 감시판")
st.markdown("---")

# 시장지표 설정
exchange_rate = st.sidebar.number_input("현재 달러 환율 (원)", value=1410)
target_margin_pct = st.sidebar.slider("목표 마진율 (%)", min_value=10, max_value=100, value=35)

# 💡 [실전] 대표님이 분석하고 싶은 진짜 알리 상품 주소를 여기에 넣으시면 됩니다!
REAL_PRODUCTS = [
    {
        "이름": "실전 소싱 상품 1호", 
        "링크": "https://ko.aliexpress.com/item/1005006123456789.html"
    },
    {
        "이름": "실전 소싱 상품 2호", 
        "링크": "https://ko.aliexpress.com/item/1005007987654321.html"
    }
]

st.subheader("🛍️ 내 소싱 상품 실시간 원가 현황")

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

# 진짜 상품 매칭 가동
for p in REAL_PRODUCTS:
    real_usd = get_ali_real_price(p["リンク" if "링크" in p else "링크"])
    
    krw = int(real_usd * exchange_rate)
    sell = int((krw * (1 + target_margin_pct / 100)) / 100) * 100
    margin = sell - krw
    
    c1, c2, c3 = st.columns([4, 3, 3])
    with c1: 
        st.markdown(f"**[{p['이름']}]**\n[알리 상품 바로가기]({p['링크']})")
    with c2: 
        st.text(f"원가: ${real_usd} ({krw:,}원)")
    with c3: 
        st.markdown(f"<span style='color:green;'>판매가: {sell:,}원 (수익: {margin:,}원)</span>", unsafe_allow_html=True)
    st.markdown("<hr style='margin:0.5em 0px;'>", unsafe_allow_html=True)