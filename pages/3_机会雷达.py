from datetime import date, timedelta

import pandas as pd
import streamlit as st

from utils.data_fetcher import get_fund_nav_hist, get_stock_hist
from utils.holdings import load_holdings
from utils.indicators import evaluate_opportunity
from utils.watchlist import add_watchlist_item, delete_watchlist_item, load_watchlist

st.set_page_config(page_title="机会雷达", page_icon="🛰️", layout="wide")
st.title("🛰️ 机会雷达")

st.markdown(
    "对自选列表和持仓中的标的进行技术指标扫描，提示 **MA5/MA20 金叉死叉**、"
    "**RSI 超买超卖**、**60日大幅回撤** 等信号。仅供参考，不构成投资建议。"
)

watchlist = load_watchlist()
holdings = load_holdings()

# 合并自选 + 持仓，按 (type, code) 去重
seen = set()
targets = []
for item in watchlist + [{"type": h["type"], "code": h["code"], "name": h.get("name")} for h in holdings]:
    key = (item["type"], item["code"])
    if key in seen:
        continue
    seen.add(key)
    targets.append(item)

end_date = date.today()
start_date = end_date - timedelta(days=200)

if not targets:
    st.info("暂无自选或持仓标的，请在下方添加。")
else:
    results = []
    for item in targets:
        try:
            if item["type"] == "fund":
                df = get_fund_nav_hist(item["code"])
                df = df.rename(columns={"单位净值": "价格"})
                price_col = "价格"
            else:
                df = get_stock_hist(
                    item["code"],
                    start_date=start_date.strftime("%Y%m%d"),
                    end_date=end_date.strftime("%Y%m%d"),
                )
                df = df.rename(columns={"收盘": "价格"})
                price_col = "价格"

            df = df.tail(120)
            evald = evaluate_opportunity(df, price_col)
            results.append(
                {
                    "类型": "基金" if item["type"] == "fund" else "股票",
                    "代码": item["code"],
                    "名称": item.get("name") or "-",
                    "最新价": df[price_col].iloc[-1],
                    "RSI(14)": evald["rsi"],
                    "MA5/MA20": evald["ma_cross"],
                    "60日回撤(%)": evald["drawdown_60d"],
                    "信号": "、".join(evald["signals"]) if evald["signals"] else "-",
                }
            )
        except Exception as e:
            results.append(
                {
                    "类型": "基金" if item["type"] == "fund" else "股票",
                    "代码": item["code"],
                    "名称": item.get("name") or "-",
                    "最新价": None,
                    "RSI(14)": None,
                    "MA5/MA20": None,
                    "60日回撤(%)": None,
                    "信号": f"获取失败: {e}",
                }
            )

    df_res = pd.DataFrame(results)

    def highlight_signal(val):
        if val and val != "-" and not val.startswith("获取失败"):
            return "background-color: #fff3cd"
        return ""

    st.dataframe(
        df_res.style.applymap(highlight_signal, subset=["信号"]).format(
            {"最新价": "{:.4f}", "RSI(14)": "{:.1f}", "60日回撤(%)": "{:.1f}"}, na_rep="-"
        ),
        use_container_width=True,
    )

st.divider()

st.subheader("自选列表管理")

if watchlist:
    del_options = [f"{i}: {('基金' if w['type']=='fund' else '股票')} {w['code']} {w.get('name','')}" for i, w in enumerate(watchlist)]
    to_delete = st.selectbox("从自选列表移除", ["（不移除）"] + del_options)
    if st.button("移除"):
        if to_delete != "（不移除）":
            idx = int(to_delete.split(":")[0])
            delete_watchlist_item(idx)
            st.success("已移除")
            st.rerun()
else:
    st.caption("自选列表为空")

with st.form("add_watchlist_form", clear_on_submit=True):
    c1, c2, c3 = st.columns(3)
    with c1:
        w_type = st.selectbox("类型", ["fund", "stock"], format_func=lambda x: "基金" if x == "fund" else "股票")
    with c2:
        w_code = st.text_input("代码", placeholder="如 000001 或 600519")
    with c3:
        w_name = st.text_input("名称（可选）")

    submitted = st.form_submit_button("添加到自选")
    if submitted:
        if not w_code:
            st.error("请输入代码")
        else:
            add_watchlist_item({"type": w_type, "code": w_code.strip(), "name": w_name.strip() or None})
            st.success("已添加")
            st.rerun()
