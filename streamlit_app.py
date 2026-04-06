"""Streamlit 채팅 UI — 과정(전산세무 2급 / 전산회계 2급)별 LangGraph 튜터."""

from __future__ import annotations

import os
from typing import cast

import streamlit as st
from dotenv import load_dotenv
from streamlit.errors import StreamlitSecretNotFoundError
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage

load_dotenv()

from main import GRAPHS_BY_COURSE

COURSE_OPTIONS: dict[str, str] = {
    "accounting": "전산회계 2급",
    "tax": "전산세무 2급",
}

AGENT_LABELS: dict[str, str] = {
    "classification_agent": "분류",
    "teacher_agent": "교사",
    "feynman_agent": "파인만",
    "quiz_agent": "퀴즈",
    "exam_agent": "기출·출제 경향",
    "wrong_note_agent": "오답노트",
    "calculator_agent": "계산",
}


def _bootstrap_secrets() -> None:
    """로컬에 `.streamlit/secrets.toml`이 없으면 `st.secrets` 접근 시 예외가 날 수 있어 무시합니다."""
    try:
        key = st.secrets.get("OPENAI_API_KEY")
        if key:
            os.environ.setdefault("OPENAI_API_KEY", str(key))
    except StreamlitSecretNotFoundError:
        pass
    except (KeyError, TypeError):
        pass


def message_text(msg: BaseMessage) -> str:
    content = msg.content
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for block in content:
            if isinstance(block, dict):
                parts.append(str(block.get("text", block)))
            else:
                parts.append(str(block))
        return "\n".join(parts)
    return str(content)


def _messages_key(course_id: str) -> str:
    return f"lc_messages_{course_id}"


def _last_agent_key(course_id: str) -> str:
    return f"last_agent_{course_id}"


def main() -> None:
    st.set_page_config(
        page_title="전산세무·전산회계 튜터",
        page_icon="📚",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    _bootstrap_secrets()

    sidebar = st.sidebar
    sidebar.header("과정 선택")
    course_id = sidebar.radio(
        "수강 과정",
        options=list(COURSE_OPTIONS.keys()),
        format_func=lambda k: COURSE_OPTIONS[k],
        key="course_id",
    )

    title = COURSE_OPTIONS[course_id]
    st.title(f"{title} AI 튜터")
    if course_id == "tax":
        st.caption(
            "개념·쉬운 설명·퀴즈·기출·오답·세무·회계 계산 등 — 전산세무 2급 범위로 분류 후 응답합니다."
        )
    else:
        st.caption(
            "회계원리·재무회계·원가·전산회계 실무 중심으로 분류 후 응답합니다. (세무 실무는 보조적)"
        )

    st.info("계산 문제 정답은 AI가 실수할 수 있습니다. 금액·기간 계산은 반드시 직접 검산하세요.", icon="⚠️")

    sidebar.header("설정")

    openai_ok = bool(os.getenv("OPENAI_API_KEY"))
    if openai_ok:
        sidebar.success("OpenAI API 키가 로드되었습니다.")
    else:
        sidebar.error("`.env` 또는 Streamlit Secrets에 `OPENAI_API_KEY`를 설정하세요.")

    fire_ok = bool(os.getenv("FIRECRAWL_API_KEY"))
    if not fire_ok:
        sidebar.info("웹 검색(Firecrawl)을 쓰려면 `FIRECRAWL_API_KEY`도 설정하세요.")

    mk, lk = _messages_key(course_id), _last_agent_key(course_id)
    if mk not in st.session_state:
        st.session_state[mk] = []
    if lk not in st.session_state:
        st.session_state[lk] = None

    last = st.session_state[lk]
    if last and isinstance(last, str):
        sidebar.markdown(
            f"**마지막 담당**  \n{AGENT_LABELS.get(last, last)} (`{last}`)"
        )

    if sidebar.button("이 과정 대화 초기화"):
        st.session_state[mk] = []
        st.session_state[lk] = None
        st.rerun()

    graph = GRAPHS_BY_COURSE[course_id]

    for msg in st.session_state[mk]:
        if isinstance(msg, HumanMessage):
            with st.chat_message("user"):
                st.markdown(message_text(msg))
        elif isinstance(msg, AIMessage):
            with st.chat_message("assistant"):
                st.markdown(message_text(msg))

    prompt = st.chat_input("메시지를 입력하세요…")
    if not prompt:
        return

    if not openai_ok:
        st.error("OPENAI_API_KEY가 없어 호출할 수 없습니다.")
        return

    st.session_state[mk].append(HumanMessage(content=prompt))

    try:
        with st.spinner("에이전트가 응답하고 있습니다…"):
            result = graph.invoke(
                {
                    "messages": list(st.session_state[mk]),
                    "current_agent": "classification_agent",
                }
            )
        st.session_state[mk] = list(cast(list, result.get("messages", [])))
        st.session_state[lk] = result.get("current_agent")
    except Exception as e:
        st.session_state[mk].pop()
        st.error(f"호출 중 오류가 났습니다: {e}")
        return

    st.rerun()


if __name__ == "__main__":
    main()
