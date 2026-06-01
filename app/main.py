from fastapi import FastAPI

from app.api.routes import router

app = FastAPI(title="Local Meeting Agent")
app.include_router(router)
