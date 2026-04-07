from fastapi import FastAPI

app = FastAPI(title="Demo App", version="1.0.0")

@app.get("/")
def read_root():
    return {"message": "Hello from FastAPI on ECS Fargate!"}

@app.get("/health")
def health():
    return {"status": "healthy"}