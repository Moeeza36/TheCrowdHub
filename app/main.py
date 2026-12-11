from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse

from app.routes.events import router as events_router
from app.routes.explorer import router as explorer_router
from app.routes.purchases import router as purchases_router


app = FastAPI(title="The Crowd Hub")

app.include_router(events_router)
app.include_router(purchases_router)
app.include_router(explorer_router)

PAGE = Path(__file__).resolve().parent / "static" / "index.html"


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(PAGE)
