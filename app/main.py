from fastapi import FastAPI, status
from app.routes import Query
# from app.routers import users

app = FastAPI(title="Local Lense")
app.include_router(Query.router, prefix="/api/v1")
# app.include_router(users.router, prefix="/api/v1")

@app.get("/test", status_code=status.HTTP_200_OK)
def read_test():
    return {"message": "This is a test endpoint"}