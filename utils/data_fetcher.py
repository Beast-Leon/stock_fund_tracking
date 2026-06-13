"""AKShare data access helpers with Streamlit caching."""

import akshare as ak
import pandas as pd
import streamlit as st

# 主要指数: 显示名 -> (akshare index_zh_a_hist symbol, 在 stock_zh_index_spot_em 中的代码)
MAJOR_INDICES = {
    "上证指数": "000001",
    "深证成指": "399001",
    "创业板指": "399006",
    "沪深300": "000300",
}


@st.cache_data(ttl=300)
def get_index_spot() -> pd.DataFrame:
    """获取所有指数的实时行情."""
    return ak.stock_zh_index_spot_em()


@st.cache_data(ttl=300)
def get_index_hist(symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
    """获取指数历史日线数据. symbol 形如 '000001'."""
    df = ak.index_zh_a_hist(
        symbol=symbol, period="daily", start_date=start_date, end_date=end_date
    )
    df["日期"] = pd.to_datetime(df["日期"])
    return df.sort_values("日期").reset_index(drop=True)


@st.cache_data(ttl=300)
def get_stock_hist(symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
    """获取A股个股历史日线数据(前复权). symbol 形如 '600519'."""
    df = ak.stock_zh_a_hist(
        symbol=symbol,
        period="daily",
        start_date=start_date,
        end_date=end_date,
        adjust="qfq",
    )
    df["日期"] = pd.to_datetime(df["日期"])
    return df.sort_values("日期").reset_index(drop=True)


@st.cache_data(ttl=120)
def get_stock_spot() -> pd.DataFrame:
    """获取全市场A股实时行情."""
    return ak.stock_zh_a_spot_em()


@st.cache_data(ttl=300)
def get_fund_nav_hist(fund_code: str) -> pd.DataFrame:
    """获取场外基金历史净值. fund_code 形如 '000001'."""
    df = ak.fund_open_fund_info_em(symbol=fund_code, indicator="单位净值走势")
    df["净值日期"] = pd.to_datetime(df["净值日期"])
    return df.sort_values("净值日期").reset_index(drop=True)


@st.cache_data(ttl=3600)
def get_fund_name_map() -> pd.DataFrame:
    """获取全部基金代码与名称对照表."""
    return ak.fund_name_em()


def get_latest_fund_nav(fund_code: str) -> tuple[float, str]:
    """返回(最新单位净值, 净值日期字符串)."""
    df = get_fund_nav_hist(fund_code)
    if df.empty:
        return None, None
    last = df.iloc[-1]
    return float(last["单位净值"]), last["净值日期"].strftime("%Y-%m-%d")


def get_latest_stock_price(symbol: str) -> tuple[float, str, float]:
    """返回(最新价, 名称, 涨跌幅%) ，symbol 不含市场前缀，如 '600519'."""
    spot = get_stock_spot()
    row = spot[spot["代码"] == symbol]
    if row.empty:
        return None, None, None
    row = row.iloc[0]
    return float(row["最新价"]), row["名称"], float(row["涨跌幅"])
