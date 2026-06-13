from datetime import date, timedelta

import plotly.graph_objects as go
import streamlit as st

from utils.data_fetcher import MAJOR_INDICES, get_index_hist, get_index_spot
from utils.indicators import add_moving_averages

st.set_page_config(page_title="大盘走势", page_icon="📊", layout="wide")
st.title("📊 大盘走势分析")

# ---- 主要指数实时行情 ----
st.subheader("主要指数")
try:
    spot = get_index_spot()
    spot_view = spot[spot["名称"].isin(MAJOR_INDICES.keys())]
    cols = st.columns(len(MAJOR_INDICES))
    for col, name in zip(cols, MAJOR_INDICES.keys()):
        row = spot_view[spot_view["名称"] == name]
        if row.empty:
            col.metric(name, "无数据")
            continue
        row = row.iloc[0]
        col.metric(
            label=name,
            value=f"{row['最新价']:.2f}",
            delta=f"{row['涨跌幅']:.2f}%",
        )
except Exception as e:
    st.warning(f"获取实时行情失败: {e}")

st.divider()

# ---- 历史走势 ----
st.subheader("历史走势")

c1, c2, c3 = st.columns([2, 1, 1])
with c1:
    index_name = st.selectbox("选择指数", list(MAJOR_INDICES.keys()))
with c2:
    days = st.selectbox("时间范围", [60, 120, 250, 500], index=2, format_func=lambda d: f"近{d}个交易日")
with c3:
    ma_windows = st.multiselect("均线", [5, 20, 60, 120], default=[20, 60])

end_date = date.today()
start_date = end_date - timedelta(days=int(days * 1.6) + 10)  # 留余量覆盖非交易日

try:
    symbol = MAJOR_INDICES[index_name]
    df = get_index_hist(
        symbol=symbol,
        start_date=start_date.strftime("%Y%m%d"),
        end_date=end_date.strftime("%Y%m%d"),
    )
    df = df.tail(days)
    df = add_moving_averages(df, "收盘", windows=ma_windows) if ma_windows else df

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df["日期"], y=df["收盘"], name="收盘价", line=dict(color="royalblue")))
    for w in ma_windows:
        fig.add_trace(go.Scatter(x=df["日期"], y=df[f"MA{w}"], name=f"MA{w}"))
    fig.update_layout(
        title=f"{index_name} 收盘价走势",
        xaxis_title="日期",
        yaxis_title="点位",
        height=500,
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    st.plotly_chart(fig, use_container_width=True)

    latest = df.iloc[-1]
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("最新收盘", f"{latest['收盘']:.2f}")
    m2.metric("涨跌幅", f"{latest['涨跌幅']:.2f}%")
    m3.metric("区间最高", f"{df['收盘'].max():.2f}")
    m4.metric("区间最低", f"{df['收盘'].min():.2f}")

except Exception as e:
    st.error(f"获取历史数据失败: {e}")
