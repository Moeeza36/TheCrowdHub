from fastapi import FastAPI

from app.routes.events import router as events_router
from app.routes.purchases import router as purchases_router


app = FastAPI(title="The Crowd Hub")

app.include_router(events_router)
app.include_router(purchases_router)