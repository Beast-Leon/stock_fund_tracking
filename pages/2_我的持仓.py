import pandas as pd
import streamlit as st

from utils.data_fetcher import get_latest_fund_nav, get_latest_stock_price
from utils.holdings import add_holding, delete_holding, load_holdings

st.set_page_config(page_title="我的持仓", page_icon="💼", layout="wide")
st.title("💼 我的持仓")

holdings = load_holdings()

if not holdings:
    st.info("暂无持仓记录，请在下方添加。")
else:
    rows = []
    for h in holdings:
        current_price, latest_name, change_pct, price_date = None, None, None, None
        try:
            if h["type"] == "fund":
                current_price, price_date = get_latest_fund_nav(h["code"])
                latest_name = h.get("name")
            else:
                current_price, latest_name, change_pct = get_latest_stock_price(h["code"])
        except Exception:
            pass

        cost = h["shares"] * h["cost_price"]
        market_value = h["shares"] * current_price if current_price else None
        pnl = market_value - cost if market_value is not None else None
        pnl_pct = (pnl / cost * 100) if pnl is not None and cost else None

        rows.append(
            {
                "类型": "基金" if h["type"] == "fund" else "股票",
                "代码": h["code"],
                "名称": h.get("name") or latest_name or "-",
                "持有份额/股数": h["shares"],
                "成本价": h["cost_price"],
                "最新价/净值": current_price,
                "净值日期": price_date,
                "持仓成本": cost,
                "当前市值": market_value,
                "盈亏金额": pnl,
                "盈亏比例(%)": pnl_pct,
            }
        )

    df = pd.DataFrame(rows)

    total_cost = df["持仓成本"].sum()
    total_value = df["当前市值"].sum(skipna=True)
    total_pnl = total_value - total_cost if total_value else None

    m1, m2, m3 = st.columns(3)
    m1.metric("持仓总成本", f"{total_cost:,.2f}")
    m2.metric("当前总市值", f"{total_value:,.2f}" if total_value else "获取中...")
    if total_pnl is not None:
        m3.metric("总盈亏", f"{total_pnl:,.2f}", delta=f"{total_pnl/total_cost*100:.2f}%")

    st.dataframe(
        df.style.format(
            {
                "持有份额/股数": "{:.2f}",
                "成本价": "{:.4f}",
                "最新价/净值": "{:.4f}",
                "持仓成本": "{:,.2f}",
                "当前市值": "{:,.2f}",
                "盈亏金额": "{:,.2f}",
                "盈亏比例(%)": "{:.2f}",
            },
            na_rep="-",
        ),
        use_container_width=True,
    )

    st.subheader("删除持仓")
    del_options = [f"{i}: {r['类型']} {r['代码']} {r['名称']}" for i, r in enumerate(rows)]
    to_delete = st.selectbox("选择要删除的持仓", ["（不删除）"] + del_options)
    if st.button("删除", type="secondary"):
        if to_delete != "（不删除）":
            idx = int(to_delete.split(":")[0])
            delete_holding(idx)
            st.success("已删除，刷新页面查看最新列表")
            st.rerun()

st.divider()

st.subheader("添加持仓")
with st.form("add_holding_form", clear_on_submit=True):
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        h_type = st.selectbox("类型", ["fund", "stock"], format_func=lambda x: "基金" if x == "fund" else "股票")
    with c2:
        h_code = st.text_input("代码", placeholder="如 000001 或 600519")
    with c3:
        h_shares = st.number_input("份额/股数", min_value=0.0, step=1.0, format="%.2f")
    with c4:
        h_cost = st.number_input("成本价", min_value=0.0, step=0.01, format="%.4f")
    h_name = st.text_input("名称（可选，便于显示）")

    submitted = st.form_submit_button("添加")
    if submitted:
        if not h_code or h_shares <= 0 or h_cost <= 0:
            st.error("请填写正确的代码、份额和成本价")
        else:
            add_holding(
                {
                    "type": h_type,
                    "code": h_code.strip(),
                    "name": h_name.strip() or None,
                    "shares": h_shares,
                    "cost_price": h_cost,
                }
            )
            st.success("添加成功")
            st.rerun()
