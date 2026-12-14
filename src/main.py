# FastAPI는 파이썬에서 API 서버를 빠르게 만들어 주는 프레임워크
import csv
import os
from fastapi import FastAPI, HTTPException
from starlette.responses import FileResponse

# 서버 하나를 대표하는 앱 객체
app = FastAPI()

@app.get("/")
def root():
    return "이것은 카피바라 서버입니다."

@app.get("/hello")
def hello():
    return {'message': '안녕하세요. 제 이름은 오나현입니다.'}

@app.get("/image/mong")
def mong():
    return FileResponse('images/Metamong.png')

@app.get("/image/{name}")
def image(name: str):
    """name에 따라 이미지를 제공합니다"""
    if os.path.exists(f"images/{name}.png"):
        return FileResponse(f'images/{name}.png')
    else:
        raise HTTPException(status_code=404, detail="고른 이미지 없습니다.")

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

@app.get("/calculate/add")
def add(number1: int, number2: int, number3: int = 0):
    return {"result": number1 + number2 + number3}

@app.get("/calculate/sub")
def sub(number1: int, number2: int):
    return {"result": number1 - number2}

@app.get("/calculate/mul")
def mul(number1: int, number2: int):
    return {"result": number1 * number2}

@app.get("/calculate/div")
def div(number1: int, number2: int):
    if number2 == 0:
        raise HTTPException(status_code=400, detail="0으로 나눌 수 없습니다.")
    return {"result": number1 / number2}
