from __future__ import annotations

import json
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any

from loguru import logger

from .base import Tool, tool_parameters
from .schema import IntegerSchema, StringSchema, tool_parameters_schema

_DEFAULT_DAYS = 3
_MAX_DAYS = 7
_USER_AGENT = "LeCai-AI/0.1 weather-tool"
_WEATHER_CODES = {
    0: "晴",
    1: "大体晴朗",
    2: "局部多云",
    3: "阴",
    45: "有雾",
    48: "严重雾凇",
    51: "小毛毛雨",
    53: "毛毛雨",
    55: "强毛毛雨",
    56: "冻毛毛雨",
    57: "强冻毛毛雨",
    61: "小雨",
    63: "中雨",
    65: "大雨",
    66: "冻雨",
    67: "强冻雨",
    71: "小雪",
    73: "中雪",
    75: "大雪",
    77: "雪粒",
    80: "小阵雨",
    81: "阵雨",
    82: "强阵雨",
    85: "小阵雪",
    86: "强阵雪",
    95: "雷暴",
    96: "雷暴伴小冰雹",
    99: "雷暴伴强冰雹",
}


@dataclass(frozen=True)
class _ResolvedLocation:
    name: str
    latitude: float
    longitude: float
    admin1: str
    country: str
    timezone: str


def _json_get(url: str) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": _USER_AGENT})  # noqa: S310
    with urllib.request.urlopen(req, timeout=10) as resp:  # noqa: S310
        payload = resp.read()
    data = json.loads(payload.decode("utf-8"))
    if not isinstance(data, dict):
        raise ValueError("unexpected non-object response")
    return data


def _resolve_location(location: str) -> _ResolvedLocation:
    query = urllib.parse.quote_plus(location.strip())
    url = (
        "https://geocoding-api.open-meteo.com/v1/search"
        f"?name={query}&count=1&language=zh&format=json"
    )
    data = _json_get(url)
    results = data.get("results")
    if not isinstance(results, list) or not results:
        raise ValueError(f"未找到地点：{location}")
    item = results[0]
    if not isinstance(item, dict):
        raise ValueError("地理编码响应格式异常")
    return _ResolvedLocation(
        name=str(item.get("name") or location),
        latitude=float(item["latitude"]),
        longitude=float(item["longitude"]),
        admin1=str(item.get("admin1") or ""),
        country=str(item.get("country") or ""),
        timezone=str(item.get("timezone") or "auto"),
    )


def _weather_label(code: Any) -> str:
    try:
        normalized = int(code)
    except (TypeError, ValueError):
        return "未知"
    return _WEATHER_CODES.get(normalized, f"天气代码 {normalized}")


def _render_location(loc: _ResolvedLocation) -> str:
    parts = [loc.name]
    if loc.admin1 and loc.admin1 != loc.name:
        parts.append(loc.admin1)
    if loc.country:
        parts.append(loc.country)
    return " / ".join(parts)


@tool_parameters(tool_parameters_schema(
    location=StringSchema("城市或地区名称，例如 杭州、Hangzhou、Tokyo"),
    days=IntegerSchema("未来预报天数，默认 3，最大 7", minimum=1, maximum=_MAX_DAYS),
))
class WeatherTool(Tool):
    name = "weather"
    description = (
        "查询指定城市或地区的当前天气和未来几天天气预报。"
        "优先用于天气类问题，不要再用 curl、搜索引擎或手写网页抓取流程绕过。"
        "结果来自公开气象接口，若地点解析失败或接口异常，应直接报告，不要编造天气。"
    )
    read_only = True
    max_result_chars = 8_000

    def execute(self, location: str, days: int = _DEFAULT_DAYS) -> str:
        normalized = str(location or "").strip()
        if not normalized:
            return "Error: location is required"
        safe_days = max(1, min(int(days or _DEFAULT_DAYS), _MAX_DAYS))
        logger.info(f"[天气查询]: {normalized} ({safe_days}d)")
        try:
            resolved = _resolve_location(normalized)
            url = (
                "https://api.open-meteo.com/v1/forecast"
                f"?latitude={resolved.latitude}"
                f"&longitude={resolved.longitude}"
                f"&timezone={urllib.parse.quote(resolved.timezone or 'auto', safe='')}"
                "&current=temperature_2m,relative_humidity_2m,apparent_temperature,"
                "weather_code,wind_speed_10m"
                "&daily=weather_code,temperature_2m_max,temperature_2m_min"
                f"&forecast_days={safe_days}"
            )
            data = _json_get(url)
        except Exception as exc:
            logger.warning(f"Weather lookup failed: {normalized}: {exc}")
            return f"Error: weather lookup failed for {normalized}: {exc}"

        current = data.get("current") or {}
        daily = data.get("daily") or {}
        if not isinstance(current, dict) or not isinstance(daily, dict):
            return f"Error: weather lookup failed for {normalized}: unexpected response format"

        lines = [
            f"{_render_location(resolved)} 天气",
            f"- 当前时间: {current.get('time') or '未知'}",
            f"- 当前天气: {_weather_label(current.get('weather_code'))}",
            f"- 当前温度: {current.get('temperature_2m')}°C",
            f"- 体感温度: {current.get('apparent_temperature')}°C",
            f"- 相对湿度: {current.get('relative_humidity_2m')}%",
            f"- 风速: {current.get('wind_speed_10m')} km/h",
            f"- 时区: {data.get('timezone') or resolved.timezone}",
            "",
            f"未来 {safe_days} 天预报:",
        ]

        dates = daily.get("time") if isinstance(daily.get("time"), list) else []
        codes = daily.get("weather_code") if isinstance(daily.get("weather_code"), list) else []
        maxes = daily.get("temperature_2m_max") if isinstance(daily.get("temperature_2m_max"), list) else []
        mins = daily.get("temperature_2m_min") if isinstance(daily.get("temperature_2m_min"), list) else []
        for idx, date in enumerate(dates[:safe_days]):
            code = codes[idx] if idx < len(codes) else None
            high = maxes[idx] if idx < len(maxes) else "?"
            low = mins[idx] if idx < len(mins) else "?"
            lines.append(f"- {date}: {_weather_label(code)}，{low}°C ~ {high}°C")

        return "\n".join(lines).strip()
