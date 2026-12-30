from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def read_root():
    return {"FastAPI": "is running"}
    
@app.get("/products/{name}")
def read_item(name: str):
    return {"Product name is": name}