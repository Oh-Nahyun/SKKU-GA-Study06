# FastAPI는 파이썬에서 API 서버를 빠르게 만들어 주는 프레임워크
import csv
import os
import secrets

from fastapi.security import HTTPBearer
from pydantic_settings import BaseSettings, SettingsConfigDict
from starlette.responses import FileResponse
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from supabase import create_client
from supabase_auth.errors import AuthApiError

# 서버 하나를 대표하는 앱 객체
app = FastAPI()

# 계정들: {이메일: 비밀번호}
# accounts = {}

# 데이터들
currencies = {}
upgrades = {}

# 플레이어 데이터들
# players = {}

# 토큰(=열쇠) -> (로그인 성공하면) 내가 누구인지 신분을 증명할 수 있는 서버가 발급 해주는 문자열
tokens = {}

# HTTP(S) Request에서 헤더에 있는 "Bearer"를 의미
bearer_scheme = HTTPBearer()

# .env 파일 읽어오기
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")
    supabase_url: str
    supabase_publishable_key: str

settings = Settings()
print(settings.supabase_url)
print(settings.supabase_publishable_key)

# 수파베이스 연결
def make_supabase_client():
    return create_client(settings.supabase_url, settings.supabase_publishable_key)

# Bearer 토큰을 비교해서 누가(이메일) 보낸 요청인지 알아내는 함수
def get_current_user(credentials=Depends(bearer_scheme)):
    # 요청 헤더에 토큰이 없거나, 우리가 준 토큰이 아니라면 401 에러
    if credentials is None: # or credentials.credentials not in tokens:
        raise HTTPException(status_code=401, detail="로그인이 필요합니다.")

    # 수파베이스 연결
    client = make_supabase_client()

    # 클라이언트가 넘겨준 Bearer 토큰을 통해 수파베이스에게 누구인지 물어본다.
    try:
        result = client.auth.get_user(credentials.credentials)
    except AuthApiError as error:
        raise HTTPException(status_code=401, detail="로그인이 필요합니다.")

    # 있다면? 누구 이메일인지 반환
    # return {"email": tokens[credentials.credentials]}
    return {"user_id": result.user.id}

# --------------------------------------------------

@app.get("/")
def root():
    return "카피바라 서버 출동 준비 완료!"

# --------------------------------------------------

@app.get("/player")
def get_player(user=Depends(get_current_user)):
    # 수파베이스 연결
    client = make_supabase_client()

    result = (client.table("player_data")               # 해당 테이블에서
                .select("data")                         # 해당 컬럼의 데이터를 선택
                .eq("user_id", user["user_id"])  # 유저 ID가 같은 것만
                .execute())

    if not result.data:
        return{}
    return result.data[0]["data"]
    #return players.get(user["email"], {})

@app.post("/player")
def save_player(player_data: dict, user=Depends(get_current_user)):
    # 수파베이스 연결
    client = make_supabase_client()

    # upsert vs update와의 차이점 : 넘겨주지 않은 데이터는 null이 아니라 기존 것을 쓴다.
    client.table("player_data").upsert({
        "user_id": user["user_id"],
        "data": player_data
    }, on_conflict="user_id", ).execute()

    # players[user["email"]] = player_data

    return player_data

# --------------------------------------------------

# @app.get("/player")
# def get_player():
#     raise HTTPException(status_code=400, detail="알수없는에러")
#
# @app.post("/player")
# def save_player(player_data: dict):
#     print(player_data)
#     player.clear()
#     player.update(player_data)
#     return player

# --------------------------------------------------

# @app.get("/player/currency")
# def get_currency():
#     return currencies
#
# @app.post("/player/currency")
# def save_currency(currency_data: dict):
#     currencies.clear()
#     currencies.update(currency_data)
#     return currencies
#
# @app.get("/player/upgrade")
# def get_upgrade():
#     return upgrades
#
# @app.post("/player/upgrade")
# def save_upgrade(upgrade_data: dict):
#     upgrades.clear()
#     upgrades.update(upgrade_data)
#     return upgrades

# --------------------------------------------------

# 회원가입 또는 로그인 요청 POST 데이터
class AccountRequest(BaseModel):
    email: str
    password: str

# GET /auth/register?email=capy@dev.com&password=1234qwer!
# POST /auth/register
@app.post("/auth/register")
def register(body: AccountRequest):
    # 수파베이스 연결
    client = make_supabase_client()

    try:
        result = client.auth.sign_up({
            "email" : body.email,
            "password" : body.password
        })
    except AuthApiError as error:
        # 중복된 계정이면 에러코드 400과 이유를 반환한다. (클라이언트는 400을 받으면 로그인으로 넘어간다.)
        if error.code == "user_already_exists" or "already registered" in error.message:
            raise HTTPException(status_code=400, detail="이미 가입한 이메일입니다.")
        # 그 밖의 가입 실패는 수파베이스가 알려준 이유를 서버 로그와 응답에 남긴다.
        print(f"회원가입 실패: {error.code} {error.message}")
        raise HTTPException(status_code=500, detail=f"회원가입 실패: {error.message}")

    # 수파베이스의 이메일 인증(Confirm email)이 켜져 있으면 세션(토큰)이 없다.
    if result.session is None:
        raise HTTPException(status_code=500, detail="세션이 없습니다. 수파베이스에서 이메일 인증(Confirm email)을 꺼 주세요.")

    return {"email": body.email, "access_token": result.session.access_token}

@app.post("/auth/login")
def login(body: AccountRequest):
    # 수파베이스 연결
    client = make_supabase_client()

    try:
        result = client.auth.sign_in_with_password({
            "email": body.email,
            "password": body.password
        })
    except AuthApiError as error:
        raise HTTPException(status_code=401, detail="이메일 또는 비밀번호가 올바르지 않습니다.")

    # # 없거나 틀린 계정은 401로 반환한다.
    # if accounts.get(body.email):
    #     raise HTTPException(status_code=401, detail="이메일 또는 비밀번호가 올바르지 않습니다.")
    #
    # # 시크릿 모듈을 이용해서 어려운 16글자 토큰을 만든다.
    # token = secrets.token_hex(16)
    # tokens[token] = body.email  # 토큰의 주인이 누구 이메일인지 저장

    return {"email": body.email, "access_token": result.session.access_token}

@app.get("/tables/attendance_reward")
def attendance_reward():
    client = make_supabase_client()

    result = (
        # nosql, linq
        client.table("attendance_rewards")
              .select('day,type,amount')
              .order('day')
              .execute())

    return {"rewards": result.data}

    # rewards = []
    # with open('tables/AttendanceRewardTable.csv') as file:
    #     for row in csv.DictReader(file):
    #         rewards.append(
    #             {
    #                 "day": int(row["day"]),
    #                 "type": row["type"],
    #                 "amount": int(row["amount"])
    #             })
    # return {"rewards": rewards}

# 업그레이드 기획 값(스펙) 표를 수파베이스에서 읽어 반환한다.
@app.get("/tables/upgrade_spec")
def upgrade_spec():
    client = make_supabase_client()

    result = (
        client.table("upgrade_specs")
              .select('type,name,description_format,cost_currency_type,'
                      'base_cost,cost_growth_rate,effect_per_level,max_level')
              .execute())

    return {"specs": result.data}

# @app.get("/")
# def root():
#     return "이것은 카피바라 서버입니다."
#
# @app.get("/hello")
# def hello():
#     return {'message': '안녕하세요. 제 이름은 오나현입니다.'}
#
# @app.get("/image/mong")
# def mong():
#     return FileResponse('images/Metamong.png')
#
# @app.get("/image/{name}")
# def image(name: str):
#     """name에 따라 이미지를 제공합니다"""
#     if os.path.exists(f"images/{name}.png"):
#         return FileResponse(f'images/{name}.png')
#     else:
#         raise HTTPException(status_code=404, detail="고른 이미지 없습니다.")
#
# @app.get("/calculate/add")
# def add(number1: int, number2: int, number3: int = 0):
#     return {"result": number1 + number2 + number3}
#
# @app.get("/calculate/sub")
# def sub(number1: int, number2: int):
#     return {"result": number1 - number2}
#
# @app.get("/calculate/mul")
# def mul(number1: int, number2: int):
#     return {"result": number1 * number2}
#
# @app.get("/calculate/div")
# def div(number1: int, number2: int):
#     if number2 == 0:
#         raise HTTPException(status_code=400, detail="0으로 나눌 수 없습니다.")
#     return {"result": number1 / number2}

# --------------------------------------------------

from datetime import datetime, timezone, timedelta

# 세계 표준 시로부터 시차 9시간 적용
KST = timezone(timedelta(hours = 9))

@app.get("/time")
def server_time():
    # 서버 컴퓨터의 기기 시간 -> +- 한국 시차를 반영
    now = datetime.now(KST)
    return {"now": now}
