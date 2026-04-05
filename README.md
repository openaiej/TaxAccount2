# tutor-agent

LangGraph 기반 **전산세무 2급**·**전산회계 2급** 학습용 AI 튜터입니다. 분류 노드가 사용자 요청을 파악한 뒤, 교사·파인만·퀴즈·기출·오답·계산 등 역할별 에이전트로 라우팅합니다.

- **전산세무 2급** (`agents/tax/`): 재무·원가·부가세·소득세·TAT 실무 중심
- **전산회계 2급** (`agents/accounting/`): 회계원리·재무회계·원가 기초·전산회계 실무 중심

동일한 그래프 토폴로지는 `graph_builder.py`의 `compile_tutor_graph()`로 공유하고, 코스별로 컴파일된 그래프는 `main.py`의 `graph_tax`, `graph_accounting`입니다.

## 요구 사항

- Python **3.13+**
- [uv](https://github.com/astral-sh/uv) (권장)

## 설치

```bash
cd TaxAccount2
uv sync
```

노트북용 개발 의존성까지 쓰려면:

```bash
uv sync --group dev
```

## 환경 변수

프로젝트 루트에 `.env`를 두면 `python-dotenv`가 로드합니다. (`.env`는 Git에 올리지 마세요. `.gitignore`에 포함되어 있습니다.)

| 변수 | 필수 | 설명 |
|------|------|------|
| `OPENAI_API_KEY` | 예 | OpenAI API 키 (에이전트 모델) |
| `FIRECRAWL_API_KEY` | 아니오 | [Firecrawl](https://www.firecrawl.dev/) 키 — 웹 검색 도구 사용 시 |

`langgraph.json`의 `"env": "./env"`는 **LangGraph CLI**가 읽는 경로입니다. CLI만 쓸 때는 `.env` 내용을 프로젝트 루트의 `env` 파일로 복사하거나, 설정을 맞춰 주세요.

## 실행

### Streamlit UI (권장)

사이드바에서 **전산세무 2급** / **전산회계 2급** 중 하나를 고른 뒤 채팅합니다. 과정마다 대화 기록은 서로 분리되어 저장됩니다.

```bash
uv run streamlit run streamlit_app.py
```

Windows에서 경로에 한글이 포함되어 `uv run`이 `uv trampoline failed to canonicalize script path` 오류를 내면, 가상환경 Python으로 직접 실행하세요.

```bash
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

### LangGraph 개발 서버 (Studio)

```bash
uv run langgraph dev
```

또는 동기 I/O 경고가 계속되면:

```bash
uv run langgraph dev --allow-blocking
```

`langgraph.json`에 정의된 그래프 ID:

| ID | 설명 |
|----|------|
| `tutor` | 기본 — 전산세무 2급 (`main.py:graph`) |
| `tutor_tax` | 전산세무 2급 (`graph_tax`) |
| `tutor_accounting` | 전산회계 2급 (`graph_accounting`) |

#### Blocking I/O 관련

`langgraph dev`는 이벤트 루프에서 동기 I/O를 감지하면 오류를 낼 수 있습니다. 개발 시 `--allow-blocking`, 배포·운영 시에는 [LangGraph 환경 변수](https://langchain-ai.github.io/langgraph/cloud/reference/env_var/#bg_job_isolated_loops) `BG_JOB_ISOLATED_LOOPS=true` 등을 참고하세요.

### 코드에서 그래프 호출

```python
from main import graph_tax, graph_accounting, GRAPHS_BY_COURSE

# 또는 기본 export (세무)
from main import graph

result = graph_tax.invoke({
    "messages": [...],
    "current_agent": "classification_agent",
})
```

## 프로젝트 구조

```
TaxAccount2/
├── main.py                 # 그래프 조립, graph / graph_tax / graph_accounting / GRAPHS_BY_COURSE
├── graph_builder.py        # TutorState, compile_tutor_graph()
├── streamlit_app.py        # Streamlit 채팅 UI (과정 선택)
├── langgraph.json          # CLI 의존 파일 목록·그래프 엔트리
├── pyproject.toml          # 의존성 (uv)
├── agents/
│   ├── tax/                # 전산세무 2급 에이전트
│   └── accounting/         # 전산회계 2급 에이전트
└── tools/                  # 공용 도구
```

각 코스 폴더에는 동일한 역할명의 모듈이 있습니다: `classification_agent`, `teacher_agent`, `feynman_agent`, `quiz_agent`, `exam_agent`, `wrong_note_agent`, `calculator_agent`.

## Streamlit Community Cloud 배포 시 참고

- 저장소에 **`requirements.txt`**가 있으면 Cloud가 의존성을 설치합니다. `uv pip compile` 등으로 `pyproject.toml`과 맞추거나, 주요 패키지를 나열해 두세요.
- API 키는 앱 설정의 **Secrets**에 `OPENAI_API_KEY` 등으로 넣고, 코드에서는 `st.secrets` 또는 환경 변수로 읽도록 구성하는 방식이 일반적입니다. (현재 앱은 `python-dotenv` + `.env`를 가정합니다.)
- 자세한 절차는 [Streamlit Community Cloud 문서](https://docs.streamlit.io/deploy/streamlit-community-cloud)를 참고하세요.

## 라이선스

저장소 상위 디렉터리 또는 조직 정책을 따릅니다.
