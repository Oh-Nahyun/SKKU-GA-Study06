# FastAPI는 파이썬에서 API 서버를 빠르게 만들어 주는 프레임워크
import csv
import os
import secrets

from fastapi.security import HTTPBearer
from starlette.responses import FileResponse
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel

# 서버 하나를 대표하는 앱 객체
app = FastAPI()

# 계정들: {이메일: 비밀번호}
accounts = {}

# 데이터들
currencies = {}
upgrades = {}

# 플레이어 데이터들
players = {}

# 토큰(=열쇠) -> (로그인 성공하면) 내가 누구인지 신분을 증명할 수 있는 서버가 발급 해주는 문자열
tokens = {}

# HTTP(S) Request에서 헤더에 있는 "Bearer"를 의미
bearer_scheme = HTTPBearer()

# Bearer 토큰을 비교해서 누가(이메일) 보낸 요청인지 알아내는 함수
def get_current_user(credentials=Depends(bearer_scheme)):
    # 요청 헤더에 토큰이 없거나, 우리가 준 토큰이 아니라면 401 에러
    if credentials is None or credentials.credentials not in tokens:
        raise HTTPException(status_code=401, detail="로그인이 필요합니다.")
    # 있다면? 누구 이메일인지 반환
    return {"email": tokens[credentials.credentials]}

@app.get("/player")
def get_player(user=Depends(get_current_user)):
    return players.get(user["email"], {})

@app.post("/player")
def save_player(player_data: dict, user=Depends(get_current_user)):
    players[user["email"]] = player_data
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
    # 중복된 계정이면 에러코드 400과 이유를 반환한다.
    if body.email in accounts:
        raise HTTPException(status_code=400, detail="이미 가입한 이메일입니다.")
    accounts[body.email] = body.password

    # 시크릿 모듈을 이용해서 어려운 16글자 토큰을 만든다.
    token = secrets.token_hex(16)
    tokens[token] = body.email  # 토큰의 주인이 누구 이메일인지 저장

    return {"email": body.email, "access_token": token}

@app.post("/auth/login")
def login(body: AccountRequest):
    # 없거나 틀린 계정은 401로 반환한다.
    if accounts.get(body.email) != body.password:
        raise HTTPException(status_code=401, detail="이메일 또는 비밀번호가 올바르지 않습니다.")

    # 시크릿 모듈을 이용해서 어려운 16글자 토큰을 만든다.
    token = secrets.token_hex(16)
    tokens[token] = body.email  # 토큰의 주인이 누구 이메일인지 저장

    return {"email": body.email, "access_token": token}

@app.get("/tables/attendance_reward")
def attendance_reward():
    rewards = []
    with open('tables/AttendanceRewardTable.csv') as file:
        for row in csv.DictReader(file):
            rewards.append(
                {
                    "day": int(row["day"]),
                    "type": row["type"],
                    "amount": int(row["amount"])
                })
    return {"rewards": rewards}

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
