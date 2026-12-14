from langchain_huggingface import HuggingFaceEmbeddings
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

print("Embedding model loaded successfully.")

#turn text into a vector
text = "I love programming in Python!"
embedding_vector = embeddings.embed_query(text)
print("How many numbers in this vector?", len(embedding_vector))    
print("First 5 numbers:", embedding_vector[:5])