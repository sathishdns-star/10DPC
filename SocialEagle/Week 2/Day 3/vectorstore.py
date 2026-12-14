from langchain_huggingface import HuggingFaceEmbeddings

texts = [
    "Python is a high-level programming language.",
    "Java is a versatile programming language used for building applications.",
    "JavaScript is a popular language for web development.",
    "C++ is a powerful language for system programming."
]

embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
print ("Ready!")