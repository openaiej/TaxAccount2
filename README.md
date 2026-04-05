# tutor-agent

LangGraph 기반 튜터 에이전트입니다. 분류(classification) 노드에서 학습자 요청을 파악한 뒤, 교사·파인만·퀴즈 등 전문 에이전트로 라우팅합니다.

## 요구 사항

- Python **3.13+**
- [uv](https://github.com/astral-sh/uv) (권장)

## 설치

```bash
cd tutor-agent
uv sync
```

노트북용 개발 의존성까지 쓰려면:

```bash
uv sync --group dev
```

## 환경 변수

프로젝트 루트에 `.env`를 두고 `python-dotenv`로 읽습니다.

| 변수 | 설명 |
|------|------|
| `OPENAI_API_KEY` | OpenAI API 키 (에이전트 모델) |
| `FIRECRAWL_API_KEY` | [Firecrawl](https://www.firecrawl.dev/) 키 (`web_search_tool` 사용 시) |

`langgraph.json`의 `"env": "./env"`는 LangGraph CLI가 참조하는 경로입니다. CLI만 쓸 때는 `.env` 내용을 `env` 파일로 복사하거나, 경로를 맞춰 주세요.

## 실행

### LangGraph 개발 서버 (Studio)

```bash
uv run langgraph dev
```

그래프 ID는 `langgraph.json`의 `graphs.tutor` 설정을 따릅니다.

#### `Blocking call to io.BufferedWriter.write` (또는 기타 blocking 경고)

`langgraph dev`는 이벤트 루프에서 동기 I/O를 감지하면 오류를 냅니다. 이 프로젝트의 **Firecrawl 검색**과 **퀴즈 생성(LLM 동기 호출)** 은 스레드에서 실행되도록 되어 있습니다. 그래도 같은 메시지가 나오면:

- 개발: `uv run langgraph dev --allow-blocking`
- 배포: 환경 변수 `BG_JOB_ISOLATED_LOOPS=true` ([LangGraph 문서](https://langchain-ai.github.io/langgraph/cloud/reference/env_var/#bg_job_isolated_loops))

### 코드에서 그래프 사용

`main.py`의 `graph`를 import하여 `invoke` / `stream` 등으로 호출하면 됩니다.

## 프로젝트 구조

- `main.py` — 상태 그래프 정의 및 컴파일
- `agents/` — 분류·교사·파인만·퀴즈 에이전트
- `tools/` — 공용 도구(에이전트 전환, 웹 검색 등)
- `langgraph.json` — LangGraph CLI 의존성·그래프 엔트리

## 라이선스

저장소 상위 디렉터리 정책을 따릅니다.

uvicorn main:app

REST Client exetnsion 설치
--> API rountes를 테스트할수 있다.
배포
railway.com



#==============================================
"전산세무2급"과 "전산회계2급" 을 한 앱에서서
목표
지금 agents/는 전산세무 2급 도메인에 맞춰져 있으니, 전산회계 2급은 “같은 앱 안의 두 강좌”로 볼지, “완전히 다른 제품”으로 볼지에 따라 나뉩니다.

추천 방향 (대부분의 경우)
1) “강좌(코스)”를 상태에 두고, 그래프를 두 갈래로 나누기

TutorState에 예: course: Literal["tax", "accounting"] (또는 "전산세무2급" / "전산회계2급") 추가.
START → 코스 선택(사용자가 UI에서 고르거나, 한 문장으로 LLM/규칙으로 분류) → 해당 코스 전용 분류 노드 → 해당 코스 전용 전문 에이전트들.
이유:

세무/회계는 시스템 프롬프트·출제 범위·용어가 달라서, 한 노드에 if course == ...만 잔뜩 넣는 것보다 코스별 에이전트 파일이 유지보수에 유리합니다.
LangGraph에서는 코스별로 서브그래프를 두거나, 같은 패턴의 노드를 agents/tax/, agents/accounting/처럼 디렉터리로 묶는 방식이 읽기 좋습니다.
2) 폴더 구조 예시

agents/tax/ — 지금 있는 분류·교사·퀴즈 등 (이름만 정리)
agents/accounting/ — 회계 2급용 동일 역할(또는 일부만)
tools/ — 세무·회계 공통 도구만 두고, 코스 전용 도구는 각 폴더로
3) 그래프 엔트리

옵션 A: main.py 하나에서 코스에 따라 다른 노드/엣지 연결 (단일 graph).
옵션 B: graph_tax.py, graph_accounting.py로 그래프 두 개 컴파일하고, Streamlit/LangGraph Studio에서는 상위에서 어떤 그래프를 부를지만 선택.
Studio/CLI를 코스별로 완전히 분리하고 싶으면 B가 단순하고, 앱 UX가 “한 채팅창에서 코스 전환”이면 A가 자연스럽습니다.

공통으로 빼기 vs 복제하기
프롬프트·과목 범위·예시가 다르면 → 노드는 복제(또는 코스별 모듈) 가 맞는 경우가 많습니다.
진짜 동일한 로직(예: 단순 계산기, 범용 오답 패턴)만 → tools/ 또는 agents/common/로 공유.
“DRY에 집착해서 한 파일에 분기만 늘리기”는 나중에 세무/회계 프롬프트가 섞이거나 테스트가 어려워지기 쉽습니다.

UI/제품 측면
Streamlit이면 사이드바나 첫 화면에서 코스 선택 → session_state["course"]에 저장 후 invoke 시 state에 넣기.
한 스레드에서 코스를 바꿀지 정책만 정하면 됩니다 (바꾸면 lc_messages 초기화 권장).
정리
구조: course 상태 + 코스별 에이전트 디렉터리 + (선택) 코스별 서브그래프 또는 그래프 두 개.
분기 위치: 최상단에서 코스를 고른 뒤, 지금의 classification_agent와 동일한 역할을 회계용으로 따로 두는 방식이 가장 깔끔합니다.
공유는 최소화: 도구/유틸만 공유하고, LLM 역할·프롬프트는 코스별로 두는 쪽을 우선 고려하면 좋습니다.