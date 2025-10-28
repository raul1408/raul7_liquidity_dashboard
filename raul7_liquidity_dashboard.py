import streamlit as st
import requests
import pandas as pd
from datetime import datetime

# إعداد الصفحة
st.set_page_config(page_title="RAUL7 Live Liquidity Dashboard", page_icon="💧", layout="wide")

st.markdown("<h1 style='text-align:center;color:#2a8dd2;'>💧 RAUL7 Live Liquidity Dashboard</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center;color:gray;'>تحديث مباشر من Binance API لعرض السيولة الشرائية والبيعية لكل عملة</p>", unsafe_allow_html=True)
st.markdown("---")

# العملات المطلوب تتبعها
symbols = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT", "PUMPUSDT"]

def get_order_book(symbol):
    url = f"https://api.binance.com/api/v3/depth?symbol={symbol}&limit=100"
    try:
        res = requests.get(url, timeout=10)
        if res.status_code != 200:
            return {"العملة": symbol, "سيولة الشراء 💚": "🚫 API Error", "سيولة البيع ❤️": "🚫", "الإجمالي 💰": "—"}

        data = res.json()
        if "bids" not in data or "asks" not in data:
            return {"العملة": symbol, "سيولة الشراء 💚": "⚠️ لا توجد بيانات", "سيولة البيع ❤️": "⚠️", "الإجمالي 💰": "—"}

        bids = sum(float(bid[1]) for bid in data["bids"])
        asks = sum(float(ask[1]) for ask in data["asks"])
        total = bids + asks

        if total == 0:
            return {"العملة": symbol, "سيولة الشراء 💚": "—", "سيولة البيع ❤️": "—", "الإجمالي 💰": "—"}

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

# جلب البيانات لجميع العملات
data = [get_order_book(sym) for sym in symbols]
df = pd.DataFrame(data)

# عرض النتائج في جدول أنيق
st.dataframe(df.style.highlight_max(axis=0, color='#dff0d8'), use_container_width=True)

# وقت التحديث
st.markdown(
    f"<p style='text-align:center;color:gray;'>🕒 آخر تحديث: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} (يتم التحديث كل دقيقة)</p>",
    unsafe_allow_html=True
)
