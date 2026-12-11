# GenAI Project: Chat and Agent App

A Streamlit chatbot that remembers the conversation and can call three tools.
The model calls and the tool loop are written in plain Python with `requests`.
No LLM frameworks are used. Model: `openai/gpt-oss-120b` on Groq (free tier).

## How to run
1. `python -m venv .venv` then `.venv\Scripts\activate`
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and put your Groq API key in it
4. `streamlit run app.py`

## Files
- `app.py` – Streamlit UI: chat, sidebar settings, history, New conversation
- `agent.py` – the tool loop (call model → run tools → call again)
- `llm.py` – sends the message list to the model over HTTP
- `tools.py` – the three tools, their schemas, and `execute_tool()`
- `data/products.json` – small product catalog for the lookup tool
## Test scripts (used while building)
- `test_connection.py` – first test: sends one message to the model
- `list_models.py` – lists the models my API key can use
- `try_llm.py` – tests the `chat_completion()` function in `llm.py`
- `try_tools.py` – tests the three tools and `execute_tool()` without the model

## Tools
- `calculator` – safe math using `ast` (no `eval()`)
- `lookup_product` – searches `data/products.json` by id, name or category
- `get_current_datetime` – current date, time and weekday for a UTC offset

## Credits
Parts of the code were written with help from Claude and then reviewed and tested by me.