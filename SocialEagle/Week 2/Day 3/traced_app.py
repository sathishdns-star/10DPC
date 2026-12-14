from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model="gpt-4o-mini")

prompts = [
    "In one sentence, what is a LangChain chain?",
    "Explain the difference between tracing and logging in software, with two short examples.",
    "Write a detailed 500-word beginner's guide to structuring a Python project with tests, a README and a virtual environment.",
]

for i, p in enumerate(prompts, start=1):
    answer = llm.invoke(p).content
    print(f"--- Prompt {i}: {p[:50]}... ---")
    print(answer)
    print()

