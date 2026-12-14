from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_huggingface import HuggingFacePipeline

#1 Prompt: a template with a blank {topic} to fill in
prompt = PromptTemplate.from_template("Explain {topic} in one simple sentence.")

#2 Model: free local model from Hugging Face
model = HuggingFacePipeline.from_model_id(
    model_id="HuggingFaceTB/SmolLM2-360M-Instruct",
    task="text-generation",
    pipeline_kwargs={"max_new_tokens": 60},
)

#3 Output parser: turn the model's reply into plain text
output_parser = StrOutputParser()

print("All three pieces are ready!")

chain = prompt | model | output_parser
print("chain is ready!")

#Run the chain
answer = chain.invoke({"topic": "Python"})
print(answer)