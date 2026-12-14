from urllib.parse import urlencode

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import get_db
from app.deps import get_current_user
from app.models import User
from app.services.integrations import (
    PROVIDERS,
    complete_google_oauth,
    delete_integration,
    google_connect_url,
    integration_statuses,
    save_integration,
    test_integration,
)

router = APIRouter(prefix="/api/integrations", tags=["integrations"])


class IntegrationUpdate(BaseModel):
    config: dict[str, str]


@router.get("")
def list_integrations(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    return integration_statuses(db, user.org_id)


def _frontend_redirect(ok: bool, message: str) -> RedirectResponse:
    base = get_settings().frontend_url.rstrip("/")
    query = urlencode(
        {
            "google": "connected" if ok else "error",
            "message": message[:300],
        }
    )
    return RedirectResponse(f"{base}/integrations?{query}", status_code=303)


@router.get("/google/connect")
def connect_google(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    try:
        return {"url": google_connect_url(db, user.org_id, user.id)}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))


@router.get("/google/callback")
async def google_callback(
    code: str = "",
    state: str = "",
    error: str = "",
    db: Session = Depends(get_db),
):
    if error:
        return _frontend_redirect(False, f"Google authorization was not completed: {error}")
    if not code or not state:
        return _frontend_redirect(False, "Google did not return an authorization code.")
    try:
        await complete_google_oauth(db, code, state)
    except ValueError as exc:
        return _frontend_redirect(False, str(exc))
    return _frontend_redirect(True, "Google connected.")


@router.put("/{provider}")
def update_integration(
    provider: str,
    payload: IntegrationUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if provider not in PROVIDERS:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Unknown integration")
    try:
        save_integration(db, user.org_id, provider, payload.config)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    return integration_statuses(db, user.org_id)


@router.delete("/{provider}")
def remove_integration(
    provider: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if provider not in PROVIDERS:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Unknown integration")
    delete_integration(db, user.org_id, provider)
    return integration_statuses(db, user.org_id)


@router.post("/{provider}/test")
async def test_connection(
    provider: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if provider not in PROVIDERS:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Unknown integration")
    try:
        return await test_integration(db, user.org_id, provider)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
