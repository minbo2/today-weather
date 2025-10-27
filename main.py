import requests
from fastapi import FastAPI
import datetime
import os
from dotenv import load_dotenv # .env 파일용
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

load_dotenv() # .env 파일 읽어오기

# ----------------- 🤖 AZURE OPENAI 설정 -----------------
from openai import AzureOpenAI 

# (이 값들은 .env 파일에서 자동으로 읽어옴)
AZURE_OPENAI_ENDPOINT = os.environ.get("AZURE_OPENAI_ENDPOINT")
AZURE_OPENAI_KEY = os.environ.get("AZURE_OPENAI_KEY")

# ⭐️ (중요) 네 Azure 배포 이름을 정확히 넣어줘
AZURE_DEPLOYMENT_NAME = "gpt-4o-mini"

# (Azure OpenAI 클라이언트 초기화)
if not AZURE_OPENAI_ENDPOINT or not AZURE_OPENAI_KEY:
    print("🛑 경고: AZURE_OPENAI_ENDPOINT 또는 AZURE_OPENAI_KEY 환경 변수가 설정되지 않았습니다.")
    print("   테스트를 위해 AI 시뮬레이션 모드로 실행됩니다.")
    ai_client = None
else:
    ai_client = AzureOpenAI(
        azure_endpoint=AZURE_OPENAI_ENDPOINT, 
        api_key=AZURE_OPENAI_KEY,
        api_version="2024-12-01-preview" # ⭐️ 400 에러 해결 버전
    )
# --------------------------------------------------------

app = FastAPI()

# ⭐️ "static" 폴더를 서버에 연결 (마운트)
# 이 코드는 /static 경로를 static 폴더에 연결해줌. (지금 당장 쓰진 않지만 CSS/JS용)
app.mount("/static", StaticFiles(directory="static"), name="static")


def get_seoul_daily_weather():
    """서울의 '오늘' 하루치 날씨 예보를 Open-Meteo에서 가져옵니다."""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": 37.5665, "longitude": 126.9800, # (경도 오타 수정 126.9780)
        "daily": [
            "weather_code", "temperature_2m_max", "temperature_2m_min",
            "apparent_temperature_max", "apparent_temperature_min",
            "precipitation_probability_max", "wind_speed_10m_max"
        ],
        "timezone": "Asia/Seoul", "forecast_days": 1
    }
    response = requests.get(url, params=params)
    response.raise_for_status()
    data = response.json()
    daily_data = data.get('daily', {})
    today_weather = {
        "city": "서울",
        "weather_code": daily_data.get('weather_code', [None])[0],
        "temp_max": daily_data.get('temperature_2m_max', [None])[0],
        "temp_min": daily_data.get('temperature_2m_min', [None])[0],
        "feels_like_max": daily_data.get('apparent_temperature_max', [None])[0],
        "precip_prob": daily_data.get('precipitation_probability_max', [None])[0],
        "wind_speed": daily_data.get('wind_speed_10m_max', [None])[0]
    }
    return today_weather

# -----------------------------------------------------------------
# ⭐️⭐️⭐️ 디버깅 코드가 포함된 핵심 함수 ⭐️⭐️⭐️
# -----------------------------------------------------------------
def generate_ai_recommendation(weather_data):
    """
    날씨 데이터를 기반으로 AI(Azure OpenAI)에 보낼 프롬프트를 만들고,
    '진짜' AI의 응답을 반환합니다. (디버깅 로그 포함)
    """
    
    # (프롬프트는 동일)
    prompt = f"""
    너는 친절하고 캐주얼한 톤의 날씨 캐스터야. 
    아래 [날씨 데이터]를 보고, 오늘 서울 날씨를 요약하고 옷차림과 준비물을 추천하는 문장을 만들어줘.

    [규칙]
    - 반드시 한글로, 3문장 이내의 짧고 친근한 말투로 말해줘.
    - 날씨에 맞는 이모지를 1~2개 포함해 줘.
    - 최고/최저 기온을 꼭 언급해 줘.
    - 강수 확률이 40% 이상이면 '우산'을 챙기라고 말해줘.

    [날씨 데이터]
    - 최고 기온: {weather_data['temp_max']}°C
    - 최저 기온: {weather_data['temp_min']}°C
    - 체감 최고 기온: {weather_data['feels_like_max']}°C
    - 강수 확률: {weather_data['precip_prob']}%
    - 최대 풍속: {weather_data['wind_speed']} km/h

    이제, 추천 문장을 생성해 줘:
    """
    
    print("--- 🤖 AI에게 보낼 프롬프트 ---")
    print(prompt)
    print("---------------------------------")

    # (시뮬레이션 모드 - 그대로)
    if ai_client is None:
        print("--- ⚠️ AI 시뮬레이션 모드 ---")
        return "(시뮬레이션 모드입니다. .env 파일을 확인하세요)"

    # (API 호출 부분 - 400 에러 해결 버전)
    try:
        print(f"--- 🤖 {AZURE_DEPLOYMENT_NAME} 모델 호출 중 ---")
        
        response = ai_client.chat.completions.create(
            model=AZURE_DEPLOYMENT_NAME, 
            messages=[
                {"role": "system", "content": "너는 친절하고 캐주얼한 톤의 날씨 캐스터야."},
                {"role": "user", "content": prompt}
            ],
            max_completion_tokens=2000, # ⭐️ 400 에러 해결
            # temperature=0.7 (삭제됨) # ⭐️ 400 에러 해결
        )
        
        # --- ⭐️ 여기가 핵심 디버깅 로그 ⭐️ ---
        # Azure가 보낸 응답 객체(JSON) 전체를 터미널에 출력
        print("--- 🔍 Azure AI Raw Response (원시 데이터) ---")
        print(response.model_dump_json(indent=2)) # ⭐️ JSON으로 예쁘게 출력
        print("---------------------------------")
        
        # ⭐️ AI 응답이 비었는지 확인 ⭐️
        ai_message = None
        finish_reason = "N/A"

        if response.choices:
            ai_message = response.choices[0].message.content
            finish_reason = response.choices[0].finish_reason
        
        # ⭐️ 빈 값(None 이거나 "") 처리 추가 ⭐️
        if not ai_message:
            print(f"❌ AI 응답이 비어있습니다. (종료 사유: {finish_reason})")
            
            if finish_reason == "content_filter":
                return "AI가 응답을 생성했지만, Azure 콘텐츠 필터에 의해 차단됐어요! 😥 (Azure 포털에서 '안전장치 및 제어'를 '낮음'으로 설정하세요!)"
            else:
                return f"AI가 응답을 생성하지 못했어요. (종료 사유: {finish_reason})"
        
        print(f"--- ✅ AI 응답 수신 --- \n{ai_message}\n")
        return ai_message.strip()

    except Exception as e:
        print(f"❌ Azure OpenAI API 호출 에러: {e}")
        return "AI 요약 생성에 실패했어요. (API 에러)"


# (엔드포인트 부분 - 그대로)
@app.get("/weather/ai-summary")
def get_weather_ai_summary():
    """
    '오늘의 서울 날씨' 데이터와 'AI 요약'을 함께 반환하는 API
    """
    try:
        weather_data = get_seoul_daily_weather()
        ai_summary = generate_ai_recommendation(weather_data)
        
        return {
            "city": "서울",
            "ai_summary": ai_summary,
            "source_data": weather_data
        }
        
    except requests.exceptions.RequestException as e:
        return {"error": "날씨 API(Open-Meteo) 요청 실패", "details": str(e)}
    except Exception as e:
        return {"error": "서버 처리 중 오류 발생", "details": str(e)}
    
# ⭐️ 루트("/") 주소로 접속하면 index.html 파일을 보여주는 엔드포인트 추가
# (이게 제일 중요!)
@app.get("/")
async def read_index():
    # static 폴더 안에 있는 index.html 파일을 응답으로 보냄
    return FileResponse('static/index.html')