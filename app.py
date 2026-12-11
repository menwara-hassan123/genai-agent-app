import json
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from agent import run_agent          
from llm import LLMError

load_dotenv()
HISTORY_FILE = Path(__file__).parent / "chat_history.json"


def load_history():
    """تقرا المحادثة المحفوظة، أو ترجّع None لو مفيش."""
    if not HISTORY_FILE.exists():
        return None
    try:
        return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None


def save_history(messages):
    HISTORY_FILE.write_text(json.dumps(messages, ensure_ascii=False, indent=2),
                            encoding="utf-8")


DEFAULT_SYSTEM_PROMPT = (
    "You are a helpful assistant for a small electronics store. "
    "Use the calculator tool for any arithmetic, the lookup_product tool for "
    "anything about products, prices or stock, and the get_current_datetime tool "
    "for the date or time. Never make up product data. "
    "Answer in the same language the user writes in."
)

st.set_page_config(page_title="Agent Chat", page_icon="🤖")

if "messages" not in st.session_state:
    st.session_state.messages = load_history() or [
        {"role": "system", "content": DEFAULT_SYSTEM_PROMPT}
    ]
if "system_prompt" not in st.session_state:
    st.session_state.system_prompt = st.session_state.messages[0]["content"]


def new_conversation():
    st.session_state.messages = [{"role": "system", "content": st.session_state.system_prompt}]
    if HISTORY_FILE.exists():
        HISTORY_FILE.unlink()  # نمسح الملف كمان
with st.sidebar:
    st.header("Settings")
    st.text_area("System prompt", key="system_prompt", height=200)
    temperature = st.slider("Temperature", 0.0, 2.0, 0.7, 0.1)
    max_tokens = st.number_input("Max tokens", min_value=64, max_value=8192, value=1024, step=64)
    st.button("🗑️ New conversation", on_click=new_conversation, use_container_width=True)

st.session_state.messages[0]["content"] = st.session_state.system_prompt

st.title("🤖 Agent Chat")
st.caption("Tools: calculator · product lookup · current date and time")


def render_message(msg):  
    if msg["role"] == "user":
        with st.chat_message("user"):
            st.markdown(msg["content"])
    elif msg["role"] == "assistant":
        with st.chat_message("assistant"):
            if msg.get("content"):
                st.markdown(msg["content"])
            for call in msg.get("tool_calls", []):
                st.caption(f"🔧 Calling `{call['function']['name']}` "
                           f"with `{call['function']['arguments']}`")
    elif msg["role"] == "tool":
        with st.chat_message("assistant", avatar="🔧"):
            with st.expander(f"Result of {msg['name']}"):
                st.code(msg["content"], language="json")


for msg in st.session_state.messages[1:]:
    render_message(msg)

if prompt := st.chat_input("Ask something…"):
    length_before = len(st.session_state.messages)
    st.session_state.messages.append({"role": "user", "content": prompt})
    render_message(st.session_state.messages[-1])

    with st.spinner("Thinking…"):
        try:
            run_agent(st.session_state.messages, temperature, int(max_tokens))  
        except LLMError as exc:
            del st.session_state.messages[length_before:]  
            st.error(str(exc))
            st.stop()
    save_history(st.session_state.messages)
    st.rerun()
    st.rerun() 