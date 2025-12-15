import sys
import os
import httpx
from typing import Any, Optional
from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv

# 環境変数読み込み
load_dotenv()

# 環境変数から設定を取得
API_KEY = os.getenv("OPENWEATHER_API_KEY")
BASE_URL = os.getenv("OPENWEATHER_BASE_URL")

# APIKeyチェック
if not API_KEY:
    raise ValueError(
        "OpenWeather APIKey is not set. "
        "Please create a .env file with your APIKey."
    )

# MCPサーバー初期化
mcp = FastMCP("openweather-mcp")

# print("Weather MCP Server initialized")
# print(f"Using API base URL: {BASE_URL}")


def convert_degrees_to_direction(degrees: float) -> str:
    """風向き（度）を方角に変換"""
    directions = [
        "北",
        "北北東",
        "北東",
        "東北東",
        "東",
        "東南東",
        "南東",
        "南南東",
        "南",
        "南南西",
        "南西",
        "西南西",
        "西",
        "西北西",
        "北西",
        "北北西"
    ]
    index = round(degrees / 22.5) % 16

    return directions[index]


def format_weather_response(data: dict[str, Any]) -> str:
    """
    天気データを読みやすい形式にフォーマットする

    Args:
        data: OpenWeather Map APIのレスポンス

    Returns:
        フォーマットされた天気情報
    """
    # データから必要な情報を抽出
    city_name = data.get("name", "不明")
    country = data.get("sys", {}).get("country", "")

    # 天気情報
    weather = data.get("weather", [{}])[0]
    description = weather.get("description", "不明")

    # 温度情報
    main = data.get("main", {})
    temp = main.get("temp", 0)
    feels_like = main.get("feels_like", 0)
    temp_min = main.get("temp_min", 0)
    temp_max = main.get("temp_max", 0)
    humidity = main.get("humidity", 0)
    pressure = main.get("pressure", 0)

    # 風情報
    wind = data.get("wind", {})
    wind_speed = wind.get("speed", 0)
    wind_deg = wind.get("deg", 0)

    # 風向きを方角に変換
    wind_direction = convert_degrees_to_direction(wind_deg)

    # フォーマットされた応答を作成
    response = f"""
{city_name}, {country}の現在の天気

天候：{description}
現在の気温：{temp:.1f}度
体感温度：{feels_like:.1f}度
最低／最高気温：{temp_min:.1f}度／{temp_max:.1f}度
湿度：{humidity}%
気圧：{pressure}hPa
風：{wind_direction} {wind_speed}m/s
    """

    return response.strip()


async def fetch_weather_data(city: str) -> Optional[dict[str, Any]]:
    """
    OpenWeather Map APIから天気データを取得する

    Args:
        city: 都市名(英語)

    Returnns:
        天気データのdict、エラーの場合はNone
    """
    url = f"{BASE_URL}/weather"
    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric",
        "lang": "ja",
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                sys.stderr.write(f"City not found: {city}\n")
            elif e.response.status_code == 401:
                sys.stderr.write("Invalid API Key\n")
            else:
                sys.stderr.write(f"HTTP error: {e}\n")
            return None
        except Exception as e:
            sys.stderr.write(f"Error fetching weather data: {e}\n")
            return None


@mcp.tool()
async def get_weather(city: str) -> str:
    """
    指定された都市の現在の天気を取得します

    Args:
        city: 都市名(例: Tokyo, London, New York)

    Returns:
        天気情報のフォーマットされた文字列
    """
    # 入力の検証
    if not city or not city.strip():
        return "エラー：都市名を入力してください"

    # 天気データを取得
    weather_data = await fetch_weather_data(city.strip())

    if weather_data is None:
        return f"すみません。'{city}'の天気情報を取得できませんでした。都市名を確認してもう一度試して下さい。"

    return format_weather_response(weather_data)


def main():
    mcp.run()


if __name__ == "__main__":
    main()
