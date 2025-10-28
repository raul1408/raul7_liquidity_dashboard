import streamlit as st
import requests
import pandas as pd
from datetime import datetime
import matplotlib.pyplot as plt

#══════════════════════════════════════════════
# 💎 إعداد الصفحة
#══════════════════════════════════════════════
st.set_page_config(page_title="RAUL7 – خريطة السيولة الذكية", page_icon="💰", layout="wide")
st.markdown("<h1 style='text-align:center; color:#0077b6;'>💎 RAUL7 – خريطة السيولة الذكية + تنبيهات احترافية</h1>", unsafe_allow_html=True)
st.markdown("---")

#══════════════════════════════════════════════
# ⚙️ اختيار الفريم الزمني
#══════════════════════════════════════════════
st.sidebar.header("🕒 إعداد الفريم الزمني")
timeframe = st.sidebar.radio("اختر الفريم الزمني:", ["1h", "4h", "1d"], index=0)

st.sidebar.markdown("🔄 يتم التحديث كل دقيقة تلقائيًا.")
st.sidebar.markdown("---")

#══════════════════════════════════════════════
# 🪙 العملات
#══════════════════════════════════════════════
coins = ["bitcoin", "ethereum", "bnb", "solana", "ripple", "pepe", "dogecoin", "shiba-inu",
         "arbitrum", "optimism", "cardano", "avalanche-2", "chainlink", "polygon", "pump"]

coin_symbols = {
    "bitcoin": "BTC",
    "ethereum": "ETH",
    "bnb": "BNB",
    "solana": "SOL",
    "ripple": "XRP",
    "pepe": "PEPE",
    "dogecoin": "DOGE",
    "shiba-inu": "SHIB",
    "arbitrum": "ARB",
    "optimism": "OP",
    "cardano": "ADA",
    "avalanche-2": "AVAX",
    "chainlink": "LINK",
    "polygon": "MATIC",
    "pump": "PUMP"
}

#══════════════════════════════════════════════
# 📊 جلب البيانات من CoinGecko
#══════════════════════════════════════════════
@st.cache_data(ttl=60)
def get_coin_data():
    url = "https://api.coingecko.com/api/v3/coins/markets"
    params = {
        "vs_currency": "usd",
        "ids": ",".join(coins),
        "order": "market_cap_desc",
        "sparkline": "false",
        "price_change_percentage": "1h,24h,7d"
    }
    r = requests.get(url, params=params)
    if r.status_code == 200:
        return r.json()
    else:
        st.error("⚠️ لم يتمكن النظام من جلب البيانات، حاول لاحقًا.")
        return []

data = get_coin_data()

#══════════════════════════════════════════════
# 🔍 تحديد الفريم الزمني
#══════════════════════════════════════════════
def get_change_field(tf):
    if tf == "1h":
        return "price_change_percentage_1h_in_currency"
    elif tf == "4h":
        return "price_change_percentage_1h_in_currency"
    elif tf == "1d":
        return "price_change_percentage_24h_in_currency"

change_field = get_change_field(timeframe)

#══════════════════════════════════════════════
# 🧠 تحليل البيانات
#══════════════════════════════════════════════
if data:
    rows = []
    alerts = []

    for coin in data:
        change_value = coin.get(change_field) or 0
        if timeframe == "4h":
            change_value *= 4  # تقريب فريم 4 ساعات

        # حساب حجم التداول
        vol = coin.get("total_volume", 0)
        market_cap = coin.get("market_cap", 1)
        vol_ratio = round((vol / market_cap) * 100, 2)

        # حساب السيولة
        buy_pressure = round(50 + change_value / 2, 2)
        buy_pressure = max(0, min(buy_pressure, 100))
        sell_pressure = 100 - buy_pressure

        # توصية ذكية
        if vol_ratio > 10 and buy_pressure > 70:
            recommendation = "شراء قوي 🟢"
        elif vol_ratio > 10 and sell_pressure > 70:
            recommendation = "بيع قوي 🔴"
        elif 55 < buy_pressure <= 70:
            recommendation = "ميل للشراء 🟡"
        elif 55 < sell_pressure <= 70:
            recommendation = "ميل للبيع 🟠"
        else:
            recommendation = "هدوء نسبي ⚪"

        # إضافة تنبيه ذكي
        if buy_pressure >= 80:
            alerts.append(f"🟢 **فرصة شراء قوية:** {coin_symbols.get(coin['id'])} ({buy_pressure}%)")
        elif sell_pressure >= 80:
            alerts.append(f"🔴 **ضغط بيعي مرتفع:** {coin_symbols.get(coin['id'])} ({sell_pressure}%)")

        rows.append({
            "العملة": f"{coin_symbols.get(coin['id'], coin['symbol'].upper())}/USDT",
            "السعر الحالي": f"${coin['current_price']:,}",
            "التغير (%)": f"{change_value:.2f}%",
            "حجم التداول/القيمة (%)": vol_ratio,
            "السيولة الشرائية (%)": buy_pressure,
            "السيولة البيعية (%)": sell_pressure,
            "الاتجاه": "⬆️ صاعد" if change_value > 0 else "⬇️ هابط",
            "التوصية الذكية": recommendation,
            "آخر تحديث": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

    df = pd.DataFrame(rows)

    #══════════════════════════════════════════════
    # 🔔 قسم التنبيهات الذكية
    #══════════════════════════════════════════════
    st.markdown("## 🔔 التنبيهات الذكية الفورية")
    if alerts:
        for alert in alerts:
            st.success(alert)
    else:
        st.info("✅ لا توجد تنبيهات قوية حاليًا – السوق متوازن.")

    st.markdown("---")

    #══════════════════════════════════════════════
    # 🏆 أقوى العملات
    #══════════════════════════════════════════════
    st.markdown(f"### 🏆 أقوى العملات حسب السيولة – فريم {timeframe.upper()}")
    col1, col2 = st.columns(2)

    strongest_buy = df.sort_values("السيولة الشرائية (%)", ascending=False).head(3)
    strongest_sell = df.sort_values("السيولة البيعية (%)", ascending=False).head(3)

    with col1:
        st.markdown("#### 🟢 أقوى 3 عملات شراء")
        st.table(strongest_buy[["العملة", "السيولة الشرائية (%)", "التغير (%)", "حجم التداول/القيمة (%)", "التوصية الذكية"]])

    with col2:
        st.markdown("#### 🔴 أقوى 3 عملات بيع")
        st.table(strongest_sell[["العملة", "السيولة البيعية (%)", "التغير (%)", "حجم التداول/القيمة (%)", "التوصية الذكية"]])

    st.markdown("---")

    #══════════════════════════════════════════════
    # 💹 الجدول الكامل
    #══════════════════════════════════════════════
    st.markdown(f"### 📊 تفاصيل كاملة – فريم {timeframe.upper()}")
    st.dataframe(df, use_container_width=True)

    #══════════════════════════════════════════════
    # 🗺️ خريطة السيولة
    #══════════════════════════════════════════════
    st.markdown(f"### 🗺️ خريطة قوة الشراء والبيع – فريم {timeframe.upper()}")
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.bar(df["العملة"], df["السيولة الشرائية (%)"], color='green', alpha=0.7, label='شراء')
    ax.bar(df["العملة"], df["السيولة البيعية (%)"], bottom=df["السيولة الشرائية (%)"], color='red', alpha=0.6, label='بيع')
    ax.set_ylabel("نسبة السيولة (%)")
    ax.set_title(f"قوة الشراء والبيع ({timeframe.upper()})", fontsize=14)
    ax.legend()
    plt.xticks(rotation=45)
    st.pyplot(fig)

else:
    st.warning("⏳ جاري تحميل البيانات...")

#══════════════════════════════════════════════
# ⚙️ التوقيع النهائي
#══════════════════════════════════════════════
st.markdown("---")
st.markdown(f"<h6 style='text-align:center; color:gray;'>⚙️ Powered by RAUL7 Liquidity Intelligence Dashboard v4.0 | Smart Alerts System | Source: CoinGecko</h6>", unsafe_allow_html=True)
