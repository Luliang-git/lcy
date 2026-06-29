from __future__ import annotations

from agent.tools.weather import WeatherTool


def test_weather_tool_renders_current_and_daily_forecast(monkeypatch) -> None:
    calls: list[str] = []

    def fake_json_get(url: str):
        calls.append(url)
        if "geocoding-api.open-meteo.com" in url:
            return {
                "results": [
                    {
                        "name": "杭州",
                        "latitude": 30.2741,
                        "longitude": 120.1551,
                        "admin1": "浙江",
                        "country": "中国",
                        "timezone": "Asia/Shanghai",
                    }
                ]
            }
        return {
            "timezone": "Asia/Shanghai",
            "current": {
                "time": "2026-06-28T22:00",
                "temperature_2m": 30.2,
                "relative_humidity_2m": 74,
                "apparent_temperature": 34.1,
                "weather_code": 2,
                "wind_speed_10m": 11.5,
            },
            "daily": {
                "time": ["2026-06-28", "2026-06-29", "2026-06-30"],
                "weather_code": [2, 61, 3],
                "temperature_2m_max": [33.0, 31.0, 29.0],
                "temperature_2m_min": [26.0, 25.0, 24.0],
            },
        }

    monkeypatch.setattr("agent.tools.weather._json_get", fake_json_get)
    result = WeatherTool().execute(location="杭州", days=3)

    assert "杭州 / 浙江 / 中国 天气" in result
    assert "- 当前天气: 局部多云" in result
    assert "- 当前温度: 30.2°C" in result
    assert "- 2026-06-29: 小雨，25.0°C ~ 31.0°C" in result
    assert len(calls) == 2


def test_weather_tool_reports_lookup_failure(monkeypatch) -> None:
    monkeypatch.setattr(
        "agent.tools.weather._json_get",
        lambda url: {"results": []} if "geocoding-api.open-meteo.com" in url else {},
    )
    result = WeatherTool().execute(location="不存在的地方")
    assert result.startswith("Error: weather lookup failed")
