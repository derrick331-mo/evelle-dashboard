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

# 메인 화면 탭 구성 (소싱/마켓제어 탭, 반자동 발주 탭 원상복구!)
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
                        price = float(usd_match.group(1))
                        
            if price is None:
                return {"status": "blocked", "title": title}
                
            return {"status": "success", "title": title, "price": price}
        except Exception as e:
            return {"status": "error", "msg": str(e)}

    ali_url_input = st.text_input("소싱하고 싶은 알리익스프레스 상품 링크(URL)를 입력하세요", placeholder="https://ko.aliexpress.com/item/...")

    if st.button("자르비스, 실시간 원가 분석해줘 🤖"):
        if ali_url_input:
            with st.spinner("알리익스프레스 서버 우회 침투 중... 잠시만 기다려주세요..."):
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
                elif result["status"] == "blocked":
                    st.warning(f"⚠️ 상품명은 [{result['title']}]로 가져왔으나, 알리 보안막에 의해 실시간 가격 차단이 감지되었습니다. (크롬 가상 브라우저 엔진 탑재 필요)")
                else:
                    st.error("링크를 읽는 중 오류가 발생했습니다. 주소를 다시 확인해 주세요.")
        else:
            st.warning("링크를 입력하고 버튼을 눌러주세요!")

    st.markdown("---")
    
    # [버렸던 12종 상품 가격 비교 리스트 완벽 복구!!]
    st.subheader("🛍️ 기본 추천 소싱 상품 리스트")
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
        {"상품명": "초경량 알루미늄 캠핑 백패킹 체어", "알리가($)": 12.3},
        {"상품명": "디지털 디스플레이 고속 보조배터리 20000mAh", "알리가($)": 10.5}
    ]
    
    for i, p in enumerate(products_data):
        ali_val = p.get("알리가($)", 10.0)
        ali_krw = int(ali_val * exchange_rate)
        selling_price = int((ali_krw * (1 + target_margin_pct / 100)) / 100) * 100
        profit = selling_price - ali_krw
        
        c1, c2, c3, c4 = st.columns([4, 2, 2, 2])
        with c1: st.