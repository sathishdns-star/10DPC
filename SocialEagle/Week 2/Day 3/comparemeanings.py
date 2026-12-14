import numpy as np
import os
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings

load_dotenv("/Users/satz./Desktop/CAIE_Program/SocialEagle/.env")
api_key = os.getenv("OPENAI_API_KEY")
embeddings = OpenAIEmbeddings(model="text-embedding-3-small", openai_api_key=api_key, request_timeout=30, max_retries=2)

def similarity_score(a, b):
    a,b = np.array(a), np.array(b)
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

v1 = embeddings.embed_query("I like dogs.")
v2 = embeddings.embed_query("I like cats.")
v3 = embeddings.embed_query("The car is going fast.")


print("dogs vs cats (similar):", round(similarity_score(v1, v2), 2))
print("dogs vs car (not similar):", round(similarity_score(v1, v3), 2))


                                                        
      