from fastapi import FastAPI
from database import get_db, engine
from models import Base
from routers.auth_router import router as auth_router


app = FastAPI()

Base.metadata.create_all(bind=engine)

app.include_router(auth_router)