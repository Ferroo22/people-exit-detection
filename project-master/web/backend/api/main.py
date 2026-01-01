from fastapi import FastAPI
from .devices import router as devices_router
from .analytics import router as analytics_router
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from dotenv import load_dotenv

load_dotenv()
app = FastAPI(title="Edge Analytics API")

app.include_router(devices_router, prefix="/api")
app.include_router(analytics_router)

# Frontend static files
app.mount(
    "/ui/css",
    StaticFiles(directory="web/frontend/css"),
    name="css",
)

app.mount(
    "/ui/js",
    StaticFiles(directory="web/frontend/js"),
    name="js",
)

app.mount(
    "/ui",
    StaticFiles(directory="web/frontend/html", html=True),
    name="frontend",
)

# redirect / -> /ui
@app.get("/")
def root():
    return RedirectResponse("/ui")

@app.get("/api/health")
def health():
    return {"status": "ok"}
