from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

texts = [
    "I love programming in Python.",
    "Dogs and cats are popular pets.",
    "The car is going fast.",
]

vector_store = FAISS.from_texts(texts, embeddings)

print("All texts have been stored in the FAISS vector store.")

#Search by meaning
query = "Tell me about programming languages."

results = vector_store.similarity_search(query, k=2)

print ("Top matches for:", query)
for i, r in enumerate(results):
    print("-", r.page_content)

#Save the vector store to disk
vector_store.save_local("faiss_vector_store")

#load the vector store from disk
loaded_vector_store = FAISS.load_local("faiss_vector_store", embeddings, allow_dangerous_deserialization=True)