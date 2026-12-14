long_text = """In the realm of social media management, the ability to efficiently handle and process large volumes of text data is crucial. 
One of the key challenges faced by social media managers is the need to split long pieces of text into manageable chunks for analysis, posting, or further processing. 
This is where a text splitter comes into play."""
print("Total number of characters in the long text:", len(long_text))

from langchain_text_splitters import RecursiveCharacterTextSplitter
splitter = RecursiveCharacterTextSplitter(chunk_size=100, chunk_overlap=20)
chunks = splitter.split_text(long_text)
print("Number of chunks created:", len(chunks))
for i, chunk in enumerate(chunks):
    print(f"Chunk {i+1}: {chunk}")
    print (chunk)