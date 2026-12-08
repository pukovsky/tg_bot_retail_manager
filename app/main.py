from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session
from fastapi import Request
from fastapi.templating import Jinja2Templates

from app.db import get_db
from app.web.routes.orders import router as orders_router

templates = Jinja2Templates(directory="app/web/templates")

app = FastAPI(
    title="Order Intake & Stock Copilot",
    version="0.1.0",
)

app.include_router(orders_router)


@app.get("/health")
def healthcheck(db: Session = Depends(get_db)) -> dict[str, str]:
    try:
        db.execute(text("SELECT 1"))
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database connection failed",
        ) from exc

    return {"status": "ok", "database": "connected"}


@app.get("/")
def dashboard(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={"page_title": "Dashboard"},
    )
