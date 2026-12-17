from fastapi import FastAPI
from src.routers import router

app = FastAPI(
    title="Coimbatore Real Estate ML API",
    description="Production-ready property valuation engine covering 50+ Coimbatore micro-markets.",
    version="1.0.0",
)

app.include_router(router)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)