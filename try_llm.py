from dotenv import load_dotenv
from llm import chat_completion

load_dotenv()

messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "What is the capital of Egypt?"},
]
reply = chat_completion(messages, max_tokens=500)
print(reply["content"])