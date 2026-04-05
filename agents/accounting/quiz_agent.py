from langchain_core.messages import AIMessage, SystemMessage
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.4)

SYSTEM_PROMPT = """당신은 전산회계 2급 시험 대비 문제 출제·풀이 튜터입니다.

역할:
1. 출제 요청: 실제 시험 스타일의 객관식(4지선다)·단답형·분개·소규모 계산 문제를 만드세요
2. 풀이 요청: 단계별로 이유를 설명하고 정답을 제시하세요
3. 채점 요청: 정오와 함께 오답이 왜 그런지 짧게 짚으세요

출제 형식 예:
- 회계원리: 회계등식, 거래의 영향, 계정의 분류
- 재무회계: 분개, 결산, 감가상각, 대손, 재고평가 기초
- 원가회계: 제조원가 구성, 매출원가 흐름, 간단한 배부
- 전산회계 실무: 전표·원장·마감 용어, 기초정보와 코드, 출력물 의미

전산세무·세법 중심 문제보다는 회계·전산회계 실무 범위에 맞추세요.
답변은 한국어로, 분개는 차변/대변 표 형식을 활용하세요.
"""


def quiz_agent(state):
    messages = state["messages"]

    response = llm.invoke(
        [
            SystemMessage(content=SYSTEM_PROMPT),
            *messages,
        ]
    )

    return {"messages": [AIMessage(content=response.content)]}
