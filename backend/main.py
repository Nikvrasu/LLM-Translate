from fastapi import FastAPI
from .routes import assist
from .routes import user
from .models.user import Base
from .database import engine

app = FastAPI()

Base.metadata.create_all(bind=engine)

app.include_router(user.router, prefix="/api/user")
app.include_router(assist.router, prefix="/api/assist")