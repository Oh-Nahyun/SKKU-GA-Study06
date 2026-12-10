# 한문장 주석
"""
긴문장 주석
AI 시대의 파이썬은 국민 교양 언어
- 특징으로는 간결하다.
- 키워드가 35개 밖에 안된다.
AI/웹/앱 서비스를 빠르게 개발할 수 있다.
특히 AI 모델 90%는 파이썬 환경에서 학습하였다. -> AI 라이브러리가 많다.
"""

# 1. 변수 : 자료형을 적지 않는다.
gold = 100
name = "카피바라"
isFever = False
print(gold)
print(name)
print(isFever)

# 2. 함수 : def로 선언하고, 매개변수와 반환 타입은 힌트로 표현한다.
# 3. 세미콜론, 중괄호를 쓰지 않고 들여쓰기로 구분한다.
def add(num1: int, num2: int) -> int:
    return num1 + num2

print(add(3, 2))

# 4. 조건문
if gold >= 100 and isFever:
    print("피버모드 활성화!")
else:
    print("돈이 부족합니다.")