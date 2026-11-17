from fastapi import FastAPI

app = FastAPI()

@app.get("/format")
def greet(name: str = "손님", prefix : str = "안녕"):
    return {f"{prefix}, {name}"}