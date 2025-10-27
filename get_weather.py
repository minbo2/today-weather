import requests
import json

def get_seoul_weather():
    # Open-Meteo API URL
    # 서울의 위도(37.5665)와 경도(126.9780) 사용
    url = "https://api.open-meteo.com/v1/forecast"
    
    # 요청할 파라미터
    # current=True : 현재 날씨 데이터를 요청
    # current 항목에 temperature_2m (기온), relative_humidity_2m (습도), weather_code (날씨 코드) 요청
    # timezone=Asia/Seoul : 시간대를 서울 기준으로 설정
    params = {
        "latitude": 37.5665,
        "longitude": 126.9780,
        "current": ["temperature_2m", "relative_humidity_2m", "weather_code", "wind_speed_10m"],
        "timezone": "Asia/Seoul"
    }

    try:
        # API 요청 보내기
        response = requests.get(url, params=params)
        
        # 응답 상태 코드가 200 (성공)인지 확인
        if response.status_code == 200:
            data = response.json()
            
            # 현재 날씨 정보 파싱
            current_weather = data.get("current", {})
            time = current_weather.get("time")
            temp = current_weather.get("temperature_2m")
            humidity = current_weather.get("relative_humidity_2m")
            weather_code = current_weather.get("weather_code")
            wind_speed = current_weather.get("wind_speed_10m")

            print("--- 📍 현재 서울 날씨 (Open-Meteo) ---")
            print(f"측정 시간: {time}")
            print(f"🌡️ 기온: {temp}°C")
            print(f"💧 습도: {humidity}%")
            print(f"🌬️ 풍속: {wind_speed}km/h")
            print(f"☀️ 날씨 코드: {weather_code} (아래 WMO 코드 참고)")
            print("-----------------------------------------")
            
            # WMO 날씨 코드에 대한 간단한 설명 (참고용)
            print("\n* WMO 날씨 코드 (간단 예시):")
            print("  0: 맑음 ☀️")
            print("  1, 2, 3: 대체로 맑음, 구름 조금 🌤️")
            print("  45, 48: 안개 🌫️")
            print("  51, 53, 55: 이슬비 🌦️")
            print("  61, 63, 65: 비 🌧️")
            print("  71, 73, 75: 눈 🌨️")
            print("  95, 96, 99: 뇌우 ⛈️")

        else:
            print(f"에러: API 요청 실패 (상태 코드: {response.status_code})")

    except requests.exceptions.RequestException as e:
        print(f"에러: 요청 중 문제 발생 - {e}")

# 함수 실행
if __name__ == "__main__":
    get_seoul_weather()