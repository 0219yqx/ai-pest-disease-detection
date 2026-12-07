"""农事气象：按河南地市查询 Open-Meteo 实况和短期预报，并做短缓存。

坐标取自 Open-Meteo 地理编码里河南省地级市的驻地（PPLA / PPLA2）。
天气数字只来自预报接口，接口失败时不回退到示例数据。
"""
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date as date_cls

from fastapi import APIRouter, HTTPException, Query

router = APIRouter()

# 与 frontend/src/data/henanChartDemo.js 的地市名单一致（不含「全省」）。
REGIONS = {
    "郑州市": (34.75778, 113.64861),
    "开封市": (34.79860, 114.30742),
    "洛阳市": (34.67345, 112.43684),
    "平顶山市": (33.73091, 113.31554),
    "安阳市": (36.09600, 114.38278),
    "鹤壁市": (35.73231, 114.28616),
    "新乡市": (35.19033, 113.80151),
    "焦作市": (35.23925, 113.23914),
    "濮阳市": (35.75641, 115.04363),
    "许昌市": (34.03189, 113.86299),
    "漯河市": (33.57424, 114.03261),
    "三门峡市": (34.78081, 111.19287),
    "南阳市": (33.00524, 112.54659),
    "商丘市": (34.41430, 115.65613),
    "信阳市": (32.12278, 114.06556),
    "周口市": (33.61473, 114.64986),
    "驻马店市": (32.98385, 114.02586),
    "济源示范区": (35.08912, 112.58815),
}

# WMO Weather interpretation codes，见 https://open-meteo.com/en/docs
WMO = {
    0: "晴",
    1: "大部晴朗",
    2: "多云",
    3: "阴",
    45: "雾",
    48: "雾凇",
    51: "小毛毛雨",
    53: "毛毛雨",
    55: "大毛毛雨",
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
    86: "阵雪",
    95: "雷暴",
    96: "雷暴伴冰雹",
    99: "强雷暴伴冰雹",
}

RAIN_CODES = {51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82, 95, 96, 99}
SNOW_CODES = {71, 73, 75, 77, 85, 86}
WIND_DIRS = ["北风", "东北风", "东风", "东南风", "南风", "西南风", "西风", "西北风"]
# 蒲福风级下限（米/秒），0 级单独处理。
BEAUFORT_MS = (0.3, 1.6, 3.4, 5.5, 8.0, 10.8, 13.9, 17.2, 20.8, 24.5, 28.5, 32.7)
WEEKDAYS = "一二三四五六日"

CACHE_SECONDS = 10 * 60
TIMEOUT = 8
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
SOURCE = "Open-Meteo"
SOURCE_URL = "https://open-meteo.com/"

_cache = {}


class UnknownRegion(Exception):
    pass


class WeatherUnavailable(Exception):
    pass


def condition_label(code):
    try:
        code = int(code)
    except (TypeError, ValueError):
        return "未知"
    return WMO.get(code, f"天气代码 {code}")


def beaufort(speed_ms):
    speed = float(speed_ms)
    level = 0
    for index, bound in enumerate(BEAUFORT_MS, start=1):
        if speed >= bound:
            level = index
    return level


def wind_text(speed_ms, direction_deg):
    level = beaufort(speed_ms)
    if level == 0:
        return "静风"
    try:
        direction = float(direction_deg)
    except (TypeError, ValueError):
        return f"{level}级"
    name = WIND_DIRS[int((direction + 22.5) // 45) % 8]
    return f"{name} {level}级"


def day_label(date_str, index):
    if index == 0:
        return "今天"
    if index == 1:
        return "明天"
    year, month, day = (int(part) for part in date_str.split("-"))
    weekday = WEEKDAYS[date_cls(year, month, day).weekday()]
    return f"周{weekday}"


def farm_advice(code, temperature_c, wind_ms, precipitation_mm):
    code = int(code)
    label = condition_label(code)
    notes = []
    if code in RAIN_CODES or code in SNOW_CODES:
        notes.append(f"当前{label}，不宜喷药。")
    elif float(precipitation_mm) >= 0.1:
        notes.append("当前有降水，不宜喷药。")
    elif float(wind_ms) >= 5.5:
        notes.append("风速达到4级及以上，药液容易飘移，暂缓喷施。")
    else:
        notes.append("当前风速较低、无明显降水，可以安排田间作业。")
    if float(temperature_c) >= 35:
        notes.append("气温偏高，避开正午并注意防暑。")
    elif float(temperature_c) <= 0:
        notes.append("气温在冰点附近，注意冻害。")
    return "".join(notes)


def _num(value, digits=1):
    return round(float(value), digits)


def parse_forecast(region, raw):
    current = raw.get("current") if isinstance(raw, dict) else None
    daily = raw.get("daily") if isinstance(raw, dict) else None
    if not isinstance(current, dict) or not isinstance(daily, dict):
        raise WeatherUnavailable(f"暂时获取不到{region}的实况气象，请稍后再试。")
    try:
        dates = daily["time"]
        codes = daily["weather_code"]
        highs = daily["temperature_2m_max"]
        lows = daily["temperature_2m_min"]
        precips = daily["precipitation_sum"]
        days = []
        for index, date_str in enumerate(dates):
            days.append({
                "date": date_str,
                "label": day_label(date_str, index),
                "weather_code": int(codes[index]),
                "condition": condition_label(codes[index]),
                "high_c": _num(highs[index]),
                "low_c": _num(lows[index]),
                "precipitation_mm": _num(precips[index], 2),
            })
        if not days:
            raise ValueError("empty daily")
        code = int(current["weather_code"])
        temperature = _num(current["temperature_2m"])
        humidity = int(round(float(current["relative_humidity_2m"])))
        wind_ms = _num(current["wind_speed_10m"])
        precipitation = _num(current["precipitation"], 2)
        wind = wind_text(current["wind_speed_10m"], current.get("wind_direction_10m"))
    except (KeyError, TypeError, ValueError, IndexError) as exc:
        raise WeatherUnavailable(f"暂时获取不到{region}的实况气象，请稍后再试。") from exc
    lat, lon = REGIONS[region]
    return {
        "region": region,
        "latitude": lat,
        "longitude": lon,
        "timezone": raw.get("timezone") or "Asia/Shanghai",
        "observed_at": current.get("time") or "",
        "source": SOURCE,
        "source_url": SOURCE_URL,
        "current": {
            "temperature_c": temperature,
            "humidity_pct": humidity,
            "weather_code": code,
            "condition": condition_label(code),
            "wind_speed_ms": wind_ms,
            "wind_text": wind,
            "precipitation_mm": precipitation,
        },
        "daily": days,
        "advice": farm_advice(
            code,
            current["temperature_2m"],
            current["wind_speed_10m"],
            current["precipitation"],
        ),
    }


def fetch_forecast(latitude, longitude):
    query = urllib.parse.urlencode({
        "latitude": latitude,
        "longitude": longitude,
        "current": ",".join([
            "temperature_2m",
            "relative_humidity_2m",
            "weather_code",
            "wind_speed_10m",
            "wind_direction_10m",
            "precipitation",
        ]),
        "daily": ",".join([
            "weather_code",
            "temperature_2m_max",
            "temperature_2m_min",
            "precipitation_sum",
        ]),
        "timezone": "Asia/Shanghai",
        "forecast_days": 4,
        "wind_speed_unit": "ms",
    })
    req = urllib.request.Request(
        f"{FORECAST_URL}?{query}",
        headers={"User-Agent": "TiananWeather/1.0", "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            if resp.status != 200:
                raise WeatherUnavailable("暂时获取不到实况气象，请稍后再试。")
            return json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
        raise WeatherUnavailable("暂时获取不到实况气象，请稍后再试。") from exc


def weather_payload(region, now=None):
    name = (region or "").strip()
    if name not in REGIONS:
        raise UnknownRegion(name)
    now = time.time() if now is None else now
    hit = _cache.get(name)
    if hit and now - hit["at"] < CACHE_SECONDS:
        data = dict(hit["data"])
        data["cached"] = True
        return data
    lat, lon = REGIONS[name]
    parsed = parse_forecast(name, fetch_forecast(lat, lon))
    parsed["cached"] = False
    _cache[name] = {"at": now, "data": parsed}
    return parsed


def clear_cache():
    _cache.clear()


@router.get("/api/weather")
async def get_weather(region: str = Query("郑州市")):
    try:
        payload = weather_payload(region)
    except UnknownRegion:
        raise HTTPException(status_code=400, detail="只能查询河南省地市的农事气象。")
    except WeatherUnavailable as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    return {"code": 200, "data": payload}
