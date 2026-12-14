import fastapi
from fastapi import FastAPI

app = FastAPI()

@app.post("/create")
def create_item():
    return {"Student": "Sathish", "Age": 22, "Course": "Python FastAPI"}

@app.get("/read")
def read_item():
    return {"Student": "Sathish", "Age": 22, "Course": "Python FastAPI"}

@app.put("/update")
def update_item():
    return {"Student": "Sathish", "Age": 23, "Course": "Streamlit FastAPI"} 

@app.delete("/delete")
def delete_item():
    return {"Student": "Sathish", "Age": 23, "Course": "Streamlit FastAPI", "Status": "Deleted"}   

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("tryingfast:app", host="127.0.0.1", port=8001, reload=True)




