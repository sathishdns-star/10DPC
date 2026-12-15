import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

#The input
question = "What is a token?"

#Step 1: Load the text file


# Path(__file__) is Day 4/rag_demo.py, so going up three levels reaches SocialEagle/
load_dotenv()
DOC_PATH = Path(__file__).resolve().parent.parent.parent / "llm_document.txt"

loader = TextLoader(str(DOC_PATH), encoding="utf-8")
documents = loader.load()   # this line is missing, so add it back

#Step 2: SPLIT the text into small chunks
splitter = RecursiveCharacterTextSplitter (chunk_size=500, chunk_overlap=50)
chunks = splitter.split_documents(documents)

#step 3: EMBED (turn text into numbers) using a free local model
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

#step 4: Store the converted chunks in a FAISS vector store
vector_store = FAISS.from_documents(chunks, embeddings)

#step 5: RETRIEVE the 3 most relevant chunks for the question
results = vector_store.similarity_search(question, k=3)
context = "\n\n".join(r.page_content for r in results)

#step 6: ANSWER the question using Open AI
print("QUESTION:", question)

 # run before the OPENAI_API_KEY check
if os.environ.get("OPENAI_API_KEY"):
    from openai import OpenAI
    from langsmith.wrappers import wrap_openai

#wrap_openai is the only change needed for Langsmith tracking.
    client = wrap_openai(OpenAI())
    prompt = "Use only this text:\n" + context + "\n\nquestion: " + question

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
    )

    print("\nAnswer:")
    print(response.choices[0].message.content)
    print("\nOpen https://smith.langchain.com to see the tracked run. ")
else:
    print("\n(No OPENAI_API_KEY set. Here is the text RAG found:)\n")
    print(context)