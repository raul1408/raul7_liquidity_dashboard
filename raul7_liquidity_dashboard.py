import streamlit as st
import requests
import pandas as pd
from datetime import datetime

# إعداد الصفحة
st.set_page_config(page_title="RAUL7 Live Liquidity Dashboard", page_icon="💧", layout="wide")

st.markdown("<h1 style='text-align:center;color:#2a8dd2;'>💧 RAUL7 Live Liquidity Dashboard</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center;color:gray;'>لوحة مباشرة تعرض اتجاهات السيولة من Binance API</p>", unsafe_allow_html=True)
st.markdown("---")

# قائمة العملات للمراقبة
symbols = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT", "PUMPUSDT"]

# دالة لجلب البيانات من Binance
def get_order_book(symbol):
    url = f"https://api.binance.com/api/v3/depth?symbol={symbol}&limit=500"
    try:
        res = requests.get(url, timeout=10)
        data = res.json()

        bids = sum(float(bid[1]) for bid in data["bids"])
        asks = sum(float(ask[1]) for ask in data["asks"])

        total = bids + asks
        buy_ratio = (bids / total) * 100
        sell_ratio = (asks / total) * 100

        return {
            "العملة": symbol,
            "سيولة الشراء 💚": f"${bids:,.0f} ({buy_ratio:.1f}%)",
            "سيولة البيع ❤️": f"${asks:,.0f} ({sell_ratio:.1f}%)",
            "الإجمالي 💰": f"${total:,.0f}"
        }
    except Exception as e:
        return {"العملة": symbol, "سيولة الشراء 💚": "❌", "سيولة البيع ❤️": "❌", "الإجمالي 💰": str(e)}

# جلب البيانات لكل العملات
data = [get_order_book(sym) for sym in symbols]
df = pd.DataFrame(data)

# عرض الجدول
st.dataframe(df, use_container_width=True)

# وقت التحديث
st.markdown(
    f"<p style='text-align:center;color:gray;'>🕒 آخر تحديث: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} (يتم التحديث كل دقيقة)</p>",
    unsafe_allow_html=True
)
