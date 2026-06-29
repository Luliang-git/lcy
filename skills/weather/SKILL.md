---
name: weather
description: Get current weather and forecasts (no API key required).
homepage: https://open-meteo.com/en/docs
---

# Weather

优先使用内置 `weather` 工具，不要再通过 `curl`、搜索引擎或手写网页抓取去查天气。

推荐调用：

```text
weather(location="杭州")
```

或指定未来天数：

```text
weather(location="杭州", days=5)
```

结果会包含：

- 当前天气
- 当前温度、体感温度、湿度、风速
- 未来几天的最高/最低温与天气概况

使用原则：

- 天气问题优先直接调用 `weather` 工具。
- 地点无法解析时，明确告诉用户未找到地点，不要编造天气。
- 如果外部接口暂时不可用，直接报告接口失败，不要谎称是“用户设备问题”。
