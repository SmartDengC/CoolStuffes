# 复盘报告输出模板

## 每日复盘标准模板

```markdown
## 📊 YYYY年M月D日（周X）多市场复盘

### 🇨🇳 A 股
- 五大指数表格（代码 / 收盘价 / 涨跌幅 / 成交额）
  - 上证指数（000001）[🔗](https://xueqiu.com/S/SH000001)
  - 深证成指（399001）[🔗](https://xueqiu.com/S/SZ399001)
  - 创业板指（399006）[🔗](https://xueqiu.com/S/SZ399006)
  - 科创50（000688）[🔗](https://xueqiu.com/S/SH000688)
  - 沪深300（000300）[🔗](https://xueqiu.com/S/SH000300)
- 市场全景（成交额 / 涨跌家数 / 涨停家数 / 跌停家数 / 资金流向）
- 🔥 领涨板块 + 🩸 领跌板块
- 🔥 A股热点消息
  - 消息1：摘要 + [来源链接]
  - 消息2：摘要 + [来源链接]
- 📌 A股小结

### 🇭🇰 港股
- 三大指数表格（代码 / 收盘价 / 涨跌幅 / 成交额）
  - 恒生指数（HSI）[🔗](https://xueqiu.com/S/HSI)
  - 恒生科技指数（HSTECH）[🔗](https://xueqiu.com/S/HSTECH)
  - 国企指数（HSCEI）[🔗](https://xueqiu.com/S/HSCEI)
- 南向资金
- 领涨领跌个股表格（代码 / 名称 / 涨跌幅 / 链接）
- 🔥 港股热点消息
- 📌 港股小结

### 🇺🇸 美股（前一日收盘）
- 三大指数表格（代码 / 收盘价 / 涨跌幅）
  - 道琼斯工业指数（.DJI）[🔗](https://xueqiu.com/S/.DJI)
  - 纳斯达克综合指数（.IXIC）[🔗](https://xueqiu.com/S/.IXIC)
  - 标普500指数（.SPX）[🔗](https://xueqiu.com/S/.SPX)
- 重点板块/个股
- 🔥 美股热点消息
- 📌 美股小结

### 🗾 日韩
- 两大指数表格（代码 / 收盘价 / 涨跌幅）
  - 日经225（N225）[🔗](https://xueqiu.com/S/N225)
  - 韩国KOSPI（KOSPI）[🔗](https://xueqiu.com/S/KOSPI)
- 重点个股：软银集团（9984）[🔗](https://xueqiu.com/S/9984)、铠侠（285A）[🔗](https://xueqiu.com/S/285A)、三星电子（005930）[🔗](https://xueqiu.com/S/005930)、SK海力士（000660）[🔗](https://xueqiu.com/S/000660)
- 🔥 日韩热点消息
- 📌 日韩小结

### 🥇 现货黄金
- 收盘价/涨跌幅/日内高低（XAUUSD）[🔗](https://finance.sina.com.cn/futures/quotes/XAUUSD.shtml)
- 🔥 黄金热点消息
- 技术关键位（阻力/支撑/形态判断）
- 🏆 黄金小结

### 🛢️ 原油
- WTI / 布伦特原油收盘价、涨跌幅
  - WTI原油 [🔗](https://finance.sina.com.cn/futures/quotes/CL.shtml)
  - 布伦特原油 [🔗](https://finance.sina.com.cn/futures/quotes/OIL.shtml)
- 🔥 原油热点消息
- 技术关键位（阻力/支撑/趋势判断）
- 🛢️ 原油小结

### 🔷 核心矛盾总结
- 当日最核心的1-3条主线
- 核心标的（附代码和雪球/新浪链接）

> 📁 复盘已存档至 /Users/dengc4r/Documents/dhh_LiveFile/reviews/YYYY-MM-DD.md
```

## 雪球链接构造规则

| 市场类型 | 示例 | 构造规则 |
|----------|------|----------|
| A股指数 | `上证指数（000001）` | `https://xueqiu.com/S/SH000001` |
| A股个股/ETF | `贵州茅台（600519）` | `https://xueqiu.com/S/SH600519` |
| 港股 | `腾讯控股（00700）` | `https://xueqiu.com/S/00700` |
| 美股 | `苹果（AAPL）` | `https://xueqiu.com/S/AAPL` |
| 日经225 | `日经225（N225）` | `https://xueqiu.com/S/N225` |
| 韩国KOSPI | `KOSPI（KOSPI）` | `https://xueqiu.com/S/KOSPI` |
| 日韩个股 | `软银集团（9984）` | `https://xueqiu.com/S/9984` |
| 黄金 | `XAUUSD` | `https://finance.sina.com.cn/futures/quotes/XAUUSD.shtml` |
| WTI原油 | `WTI原油` | `https://finance.sina.com.cn/futures/quotes/CL.shtml` |
| 布伦特原油 | `布伦特原油` | `https://finance.sina.com.cn/futures/quotes/OIL.shtml` |

规则：`https://xueqiu.com/S/{代码}`，A股代码加 `SH`/`SZ` 前缀（上证 SH、深证 SZ），港股/美股/日韩直接用代码。

备选：新浪财经 `https://finance.sina.com.cn/realstock/company/{代码}/nc.shtml`（A股）

## 周报补充

周报位于 `/Users/dengc4r/Documents/dhh_LiveFile/reviews/weekly/YYYY-Www.md`（ISO 周编号）。

标准结构：①每日速览表 ②本周标志性事件 ③本周主线 ④宏观数据 ⑤全球资产周变化 ⑥下周焦点。

**ISO 周数计算**：从每年第一个周四所在周开始 W1。

补充流程：
1. 读当前周 `weekly/YYYY-Www.md`，确认已填到哪一天
2. 缺失交易日数据从当日日报提取；周报单独跟踪核心标的「长鑫科技（688825）」：`python3 scripts/mxq.py "长鑫科技 YYYY年M月D日 收盘价 涨跌幅"`
3. 更新每日速览表、标志性事件、主线、全球资产周变化（周初→周末全周涨跌幅），表头「进行中」改为「收官」+ 更新日期
4. 完成后汇报日报与周报的存档路径
