import os
from dotenv import load_dotenv
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_huggingface import HuggingFacePipeline

load_dotenv("/Users/satz/Desktop/CAIE_Program/SocialEagle/.env")

prompt = PromptTemplate.from_template("Explain {topic} in one simple sentence.")

model = HuggingFacePipeline.from_model_id(
    model_id="HuggingFaceTB/SmolLM2-360M-Instruct",
    task="text-generation",
    pipeline_kwargs={"max_new_tokens": 60},
)

chain = prompt | model | StrOutputParser()
print(chain.invoke({"topic": "LangSmith"}))

from langsmith import traceable

@traceable
def make_greeting(name):
    return f"Hello {name}, Welcome to GENAI"

print(make_greeting("Satz"))
