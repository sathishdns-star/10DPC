"""Ask LangChain for 5 healthy breakfast ideas and print them."""

from langchain_openai import ChatOpenAI
from dotenv import load_dotenv


load_dotenv()

# The API key is read automatically from the OPENAI_API_KEY environment variable.
llm = ChatOpenAI(model="gpt-6-luna")

prompt = """Give me exactly 5 healthy South Indian breakfast ideas.

"Healthy" means: has a good source of protein and fibre, has no added sugar,
is not deep-fried, and can be cooked in 30 minutes.

Format: a numbered list from 1 to 5, one line each.
No introduction, no closing line, only the 5 lines."""

reply = llm.invoke(prompt)  # reply is an AIMessage object, not a string
print(reply.content)        # .content holds just the text