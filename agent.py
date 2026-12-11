from llm import chat_completion
from tools import TOOL_SCHEMAS, execute_tool

MAX_STEPS = 5  


def run_agent(messages, temperature, max_tokens):
   
    for _ in range(MAX_STEPS):
     
        reply = chat_completion(messages, tools=TOOL_SCHEMAS,
                                temperature=temperature, max_tokens=max_tokens)

        tool_calls = reply.get("tool_calls") or []
        assistant_message = {"role": "assistant", "content": reply.get("content") or ""}

     
        if not tool_calls:
            messages.append(assistant_message)
            return assistant_message["content"]

  
        assistant_message["tool_calls"] = tool_calls
        messages.append(assistant_message)

      
        for call in tool_calls:
            name = call["function"]["name"]
            result = execute_tool(name, call["function"]["arguments"])
            messages.append({
                "role": "tool",
                "tool_call_id": call["id"],
                "name": name,
                "content": result,
            })
       

    final = "Sorry, I could not finish the answer after several tool calls."
    messages.append({"role": "assistant", "content": final})
    return final