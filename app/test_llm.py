from app.llm import ask_llm

reply = ask_llm(
    system_prompt="You are a helpful assistant.",
    user_prompt="Say 'Groq connection working' and nothing else.",
)

print(reply)
