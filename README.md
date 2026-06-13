# stock_fund_tracking

Track Shares and Funds in A-share, Hong Kong &amp; US Stock Market

一个基于 [AKShare](https://akshare.akfamily.xyz/) + [Streamlit](https://streamlit.io/) 的个人基金/股票分析工具，
帮助了解大盘走势、跟踪个人持仓、发现潜在机会。**仅供学习参考，不构成投资建议。**

## 功能

- **大盘走势**：上证指数、深证成指、创业板指、沪深300 实时行情 + 历史K线 + 均线
- **我的持仓**：本地记录基金/股票持仓（代码、份额、成本价），自动计算市值与盈亏
- **机会雷达**：对自选/持仓标的进行 MA 金叉死叉、RSI 超买超卖、60日回撤幅度等信号扫描

## 快速开始

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

浏览器会自动打开 `http://localhost:8501`，左侧导航栏切换三个页面。

## 数据存储

持仓和自选列表保存在本地 JSON 文件中：

- `data/holdings.json` — 我的持仓
- `data/watchlist.json` — 机会雷达自选列表

可直接在页面中增删，或手动编辑 JSON 文件。

## 项目结构

```
app.py                  # 首页
pages/
  1_大盘走势.py
  2_我的持仓.py
  3_机会雷达.py
utils/
  data_fetcher.py       # AKShare 数据获取(带缓存)
  indicators.py         # 技术指标计算
  holdings.py           # 持仓数据读写
  watchlist.py          # 自选列表读写
data/
  holdings.json
  watchlist.json
```
