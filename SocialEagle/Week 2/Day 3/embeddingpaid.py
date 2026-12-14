import os
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings

load_dotenv("/Users/satz./Desktop/CAIE_Program/SocialEagle/.env")
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise RuntimeError("OPENAI_API_KEY not found. Check your .env file.")

openai_embeddings = OpenAIEmbeddings(model="text-embedding-3-small", openai_api_key=api_key)

print("OpenAI Embedding model is ready to use.")