"""技术指标计算与信号判断."""

import pandas as pd


def add_moving_averages(df: pd.DataFrame, price_col: str, windows=(5, 20, 60)) -> pd.DataFrame:
    """在 df 上添加 MA{window} 列."""
    df = df.copy()
    for w in windows:
        df[f"MA{w}"] = df[price_col].rolling(window=w).mean()
    return df


def compute_rsi(series: pd.Series, window: int = 14) -> pd.Series:
    """计算 RSI 指标."""
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(window=window).mean()
    avg_loss = loss.rolling(window=window).mean()
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return rsi


def drawdown_from_high(series: pd.Series, window: int = 60) -> float:
    """计算最新值相对于过去 window 个周期最高点的回撤幅度(%), 负数表示下跌."""
    recent = series.tail(window)
    high = recent.max()
    last = series.iloc[-1]
    if high == 0 or pd.isna(high):
        return None
    return (last - high) / high * 100


def ma_cross_signal(df: pd.DataFrame, price_col: str, short: int = 5, long: int = 20) -> str:
    """判断最近一次 MA{short}/MA{long} 是否发生金叉或死叉.

    返回 "金叉" / "死叉" / "无信号".
    """
    df = add_moving_averages(df, price_col, windows=(short, long))
    short_col, long_col = f"MA{short}", f"MA{long}"
    valid = df.dropna(subset=[short_col, long_col])
    if len(valid) < 2:
        return "无信号"
    prev, last = valid.iloc[-2], valid.iloc[-1]
    if prev[short_col] <= prev[long_col] and last[short_col] > last[long_col]:
        return "金叉"
    if prev[short_col] >= prev[long_col] and last[short_col] < last[long_col]:
        return "死叉"
    return "无信号"


def evaluate_opportunity(df: pd.DataFrame, price_col: str) -> dict:
    """对一个标的的历史数据进行机会信号评估, 返回信号字典."""
    signals = []

    rsi_series = compute_rsi(df[price_col])
    latest_rsi = rsi_series.iloc[-1] if not rsi_series.empty else None
    if latest_rsi is not None and not pd.isna(latest_rsi):
        if latest_rsi < 30:
            signals.append(f"RSI超卖({latest_rsi:.1f})")
        elif latest_rsi > 70:
            signals.append(f"RSI超买({latest_rsi:.1f})")

    cross = ma_cross_signal(df, price_col)
    if cross != "无信号":
        signals.append(f"MA5/MA20 {cross}")

    dd = drawdown_from_high(df[price_col], window=60)
    if dd is not None and dd <= -15:
        signals.append(f"较60日高点回撤{dd:.1f}%")

    return {
        "rsi": round(latest_rsi, 1) if latest_rsi is not None and not pd.isna(latest_rsi) else None,
        "ma_cross": cross,
        "drawdown_60d": round(dd, 1) if dd is not None else None,
        "signals": signals,
    }
