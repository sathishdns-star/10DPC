import fastapi
from fastapi import FastAPI

app = FastAPI()

@app.get("/greet")
def greet():
    return ["Hello, I am Sathish"]
