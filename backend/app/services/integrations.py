import base64
import hashlib
import importlib.util
import json
import secrets
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

import httpx
import jwt
from cryptography.fernet import Fernet, InvalidToken

from app.config import get_settings
from app.models import Integration

GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v2/userinfo"
GOOGLE_SCOPES = [
    "openid",
    "email",
    "profile",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/calendar.events",
]

PROVIDERS: dict[str, dict] = {
    "tavily": {
        "label": "Tavily",
        "description": "Real web search and page extraction for market, competitor, and content research.",
        "required_fields": ["api_key"],
        "optional_fields": [],
        "secret_fields": ["api_key"],
        "docs_url": "https://app.tavily.com",
        "required": True,
    },
    "google": {
        "label": "Google Workspace",
        "description": "Gmail sending and Google Calendar events after a free Google Cloud OAuth client is created.",
        "required_fields": ["client_id", "client_secret"],
        "optional_fields": [],
        "secret_fields": ["client_secret", "refresh_token", "access_token"],
        "docs_url": "https://console.cloud.google.com/apis/credentials",
        "required": True,
    },
    "openai": {
        "label": "NVIDIA Build / OpenAI-compatible LLM",
        "description": (
            "Optional real model endpoint. NVIDIA Build uses "
            "https://integrate.api.nvidia.com/v1 with an nvapi key. Set one model per task, or "
            "leave a task blank to use the default model."
        ),
        "required_fields": ["api_key"],
        "optional_fields": [
            "base_url",
            "model",
            "research_model",
            "strategy_model",
            "copy_model",
            "script_model",
            "chat_model",
        ],
        "secret_fields": ["api_key"],
        "docs_url": "https://build.nvidia.com",
        "required": False,
    },
    "image": {
        "label": "Image generation",
        "description": (
            "Optional API key for OpenAI-compatible or NVIDIA Build image generation "
            "(leave blank to use free Pollinations)."
        ),
        "required_fields": [],
        "optional_fields": ["api_key", "base_url", "model"],
        "secret_fields": ["api_key"],
        "docs_url": "https://build.nvidia.com",
        "required": False,
    },
    "leadgen": {
        "label": "Lead Engine",
        "description": "Open-data local-business prospecting with no API key. Install the CLI/MCP connector to enable discovery.",
        "required_fields": [],
        "optional_fields": [],
        "secret_fields": [],
        "docs_url": "https://github.com/Dukotah/leadgen",
        "required": False,
    },
}

HIDDEN_FIELDS = {"api_key", "client_secret", "refresh_token", "access_token"}


def _fernet() -> Fernet:
    secret = get_settings().jwt_secret.encode()
    key = base64.urlsafe_b64encode(hashlib.sha256(secret).digest())
    return Fernet(key)


def encrypt_config(config: dict) -> str:
    return _fernet().encrypt(json.dumps(config, sort_keys=True).encode()).decode()


def decrypt_config(value: str) -> dict:
    if not value:
        return {}
    try:
        return json.loads(_fernet().decrypt(value.encode()).decode())
    except (InvalidToken, ValueError, TypeError):
        return {}


def _clean(config: dict) -> dict:
    return {
        str(key): str(value).strip()
        for key, value in (config or {}).items()
        if str(value).strip()
    }


def _row(db, org_id: str, provider: str) -> Integration | None:
    return db.query(Integration).filter_by(org_id=org_id, provider=provider).first()


def get_integration_config(db, org_id: str, provider: str) -> dict:
    row = _row(db, org_id, provider)
    return decrypt_config(row.config_encrypted) if row else {}


def masked_config(config: dict) -> dict:
    result = {}
    for key, value in config.items():
        if key in HIDDEN_FIELDS:
            text = str(value)
            result[key] = f"••••{text[-4:]}" if len(text) > 4 else "••••"
        else:
            result[key] = value
    return result


def save_integration(db, org_id: str, provider: str, config: dict) -> Integration:
    spec = PROVIDERS.get(provider)
    if spec is None:
        raise ValueError(f"Unknown integration: {provider}")

    cleaned = _clean(config)
    row = _row(db, org_id, provider)
    if row is None:
        row = Integration(org_id=org_id, provider=provider)
        db.add(row)
    else:
        previous = decrypt_config(row.config_encrypted)
        cleaned = {**previous, **cleaned}

    if provider == "openai":
        cleaned.setdefault("base_url", "https://integrate.api.nvidia.com/v1")
        cleaned.setdefault("model", "meta/llama-3.1-8b-instruct")

    missing = [field for field in spec["required_fields"] if not cleaned.get(field)]
    if missing:
        raise ValueError(f"Missing required field(s): {', '.join(missing)}")

    row.config_encrypted = encrypt_config(cleaned)
    row.last_error = ""
    if provider == "google":
        row.is_connected = bool(cleaned.get("refresh_token") or cleaned.get("access_token"))
        row.status = "connected" if row.is_connected else "needs_oauth"
    else:
        row.is_connected = False
        row.status = "configured"
    row.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(row)
    return row


def delete_integration(db, org_id: str, provider: str) -> None:
    row = _row(db, org_id, provider)
    if row is not None:
        db.delete(row)
        db.commit()


def _google_credentials(config: dict) -> tuple[str, str]:
    settings = get_settings()
    client_id = config.get("client_id") or settings.google_client_id
    client_secret = config.get("client_secret") or settings.google_client_secret
    return client_id, client_secret


def google_connect_url(db, org_id: str, user_id: str) -> str:
    config = get_integration_config(db, org_id, "google")
    client_id, client_secret = _google_credentials(config)
    if not client_id or not client_secret:
        raise ValueError("Save the Google client ID and client secret first.")
    settings = get_settings()
    now = datetime.now(timezone.utc)
    state = jwt.encode(
        {
            "sub": user_id,
            "org_id": org_id,
            "provider": "google",
            "nonce": secrets.token_urlsafe(12),
            "iat": now,
            "exp": now + timedelta(minutes=10),
        },
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
    )
    params = {
        "client_id": client_id,
        "redirect_uri": settings.google_redirect_uri,
        "response_type": "code",
        "scope": " ".join(GOOGLE_SCOPES),
        "access_type": "offline",
        "prompt": "consent",
        "include_granted_scopes": "true",
        "state": state,
    }
    return f"{GOOGLE_AUTH_URL}?{urlencode(params)}"


async def complete_google_oauth(db, code: str, state: str) -> str:
    settings = get_settings()
    try:
        payload = jwt.decode(
            state, settings.jwt_secret, algorithms=[settings.jwt_algorithm]
        )
    except Exception:
        raise ValueError("Invalid or expired OAuth state.")
    if payload.get("provider") != "google" or not payload.get("org_id"):
        raise ValueError("Invalid OAuth state.")

    org_id = payload["org_id"]
    config = get_integration_config(db, org_id, "google")
    client_id, client_secret = _google_credentials(config)
    if not client_id or not client_secret:
        raise ValueError("Google credentials are missing.")

    async with httpx.AsyncClient(timeout=25) as client:
        token_response = await client.post(
            GOOGLE_TOKEN_URL,
            data={
                "code": code,
                "client_id": client_id,
                "client_secret": client_secret,
                "redirect_uri": settings.google_redirect_uri,
                "grant_type": "authorization_code",
            },
        )
        if token_response.status_code >= 400:
            raise ValueError(
                f"Google token exchange failed: {token_response.text[:300]}"
            )
        tokens = token_response.json()
        access_token = tokens.get("access_token")
        if not access_token:
            raise ValueError("Google did not return an access token.")

        email = config.get("email", "")
        try:
            userinfo = await client.get(
                GOOGLE_USERINFO_URL,
                headers={"Authorization": f"Bearer {access_token}"},
            )
            if userinfo.status_code < 400:
                email = userinfo.json().get("email", email)
        except Exception:
            pass

    expires_in = int(tokens.get("expires_in") or 3600)
    config.update(
        {
            "access_token": access_token,
            "token_type": tokens.get("token_type", "Bearer"),
            "scope": tokens.get("scope", ""),
            "expires_at": (
                datetime.now(timezone.utc) + timedelta(seconds=expires_in)
            ).isoformat(),
            "email": email,
        }
    )
    if tokens.get("refresh_token"):
        config["refresh_token"] = tokens["refresh_token"]
    save_integration(db, org_id, "google", config)
    return org_id


def _status(row: Integration | None, provider: str) -> dict:
    spec = PROVIDERS[provider]
    config = decrypt_config(row.config_encrypted) if row else {}
    if row is None:
        status = "not_configured"
        configured = False
        connected = False
        details: dict = {}
    else:
        status = row.status
        configured = bool(config)
        connected = row.is_connected
        details = masked_config(config)
    return {
        "provider": provider,
        "label": spec["label"],
        "description": spec["description"],
        "required": spec["required"],
        "required_fields": spec["required_fields"],
        "optional_fields": spec["optional_fields"],
        "docs_url": spec["docs_url"],
        "configured": configured,
        "is_connected": connected,
        "status": status,
        "details": details,
        "last_error": row.last_error if row else "",
        "updated_at": row.updated_at if row else None,
    }


def integration_statuses(db, org_id: str) -> dict:
    items = []
    for provider in PROVIDERS:
        if provider == "image":
            row = _row(db, org_id, "image")
            if row is not None:
                items.append(_status(row, "image"))
            else:
                items.append(
                    {
                        "provider": "image",
                        "label": PROVIDERS["image"]["label"],
                        "description": PROVIDERS["image"]["description"],
                        "required": False,
                        "required_fields": [],
                        "optional_fields": PROVIDERS["image"]["optional_fields"],
                        "docs_url": PROVIDERS["image"]["docs_url"],
                        "configured": True,
                        "is_connected": True,
                        "status": "built_in",
                        "details": {"provider": "auto"},
                        "last_error": "",
                        "updated_at": None,
                    }
                )
        elif provider == "leadgen":
            installed = (
                importlib.util.find_spec("leadgen") is not None
                or importlib.util.find_spec("leadgen_mcp") is not None
            )
            items.append(
                {
                    "provider": "leadgen",
                    "label": PROVIDERS["leadgen"]["label"],
                    "description": PROVIDERS["leadgen"]["description"],
                    "required": False,
                    "required_fields": [],
                    "optional_fields": [],
                    "docs_url": PROVIDERS["leadgen"]["docs_url"],
                    "configured": True,
                    "is_connected": installed,
                    "status": "connected" if installed else "not_installed",
                    "details": {},
                    "last_error": "",
                    "updated_at": None,
                }
            )
        else:
            items.append(_status(_row(db, org_id, provider), provider))

    required_ready = all(
        item["configured"] for item in items if item["required"]
    )
    return {
        "items": items,
        "onboarding_required": not required_ready,
        "required_ready": required_ready,
    }


async def test_integration(db, org_id: str, provider: str) -> dict:
    if provider not in PROVIDERS:
        raise ValueError(f"Unknown integration: {provider}")
    config = get_integration_config(db, org_id, provider)
    row = _row(db, org_id, provider)

    if provider == "leadgen":
        return {"ok": True, "status": "ready", "message": "No API key required."}

    if provider == "image":
        if not config or not config.get("api_key"):
            return {"ok": True, "status": "ready", "message": "Built-in image fallback ready (no API key set)."}
        if row is not None:
            row.is_connected = True
            row.status = "connected"
            row.last_error = ""
            row.updated_at = datetime.now(timezone.utc)
            db.commit()
        return {"ok": True, "status": "connected", "message": "Image generation API key saved and ready."}

    if not config:
        return {"ok": False, "status": "not_configured", "message": "Save credentials first."}

    if provider == "google":
        if not config.get("refresh_token"):
            return {
                "ok": False,
                "status": "needs_oauth",
                "message": "Save credentials, then click Connect Google to grant Gmail and Calendar access.",
            }
        client_id, client_secret = _google_credentials(config)
        if not client_id or not client_secret:
            return {
                "ok": False,
                "status": "not_configured",
                "message": "Google client credentials are incomplete.",
            }
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                response = await client.post(
                    GOOGLE_TOKEN_URL,
                    data={
                        "client_id": client_id,
                        "client_secret": client_secret,
                        "refresh_token": config["refresh_token"],
                        "grant_type": "refresh_token",
                    },
                )
                response.raise_for_status()
                tokens = response.json()
            config["access_token"] = tokens.get("access_token", config.get("access_token", ""))
            config["expires_at"] = (
                datetime.now(timezone.utc)
                + timedelta(seconds=int(tokens.get("expires_in") or 3600))
            ).isoformat()
            save_integration(db, org_id, "google", config)
            return {
                "ok": True,
                "status": "connected",
                "message": f"Google connected as {config.get('email') or 'authorized account'}.",
            }
        except Exception as exc:
            if row is not None:
                row.is_connected = False
                row.status = "error"
                row.last_error = str(exc)[:500]
                db.commit()
            return {"ok": False, "status": "error", "message": str(exc)[:300]}

    try:
        async with httpx.AsyncClient(timeout=20) as client:
            if provider == "tavily":
                response = await client.post(
                    "https://api.tavily.com/search",
                    json={
                        "api_key": config["api_key"],
                        "query": "Stripe payments market",
                        "max_results": 1,
                        "search_depth": "basic",
                    },
                )
                response.raise_for_status()
                body = response.json()
                ok = isinstance(body.get("results"), list)
                message = f"Tavily connected. {len(body.get('results', []))} test result(s)."
            elif provider == "openai":
                headers = {}
                if config.get("api_key"):
                    headers["Authorization"] = f"Bearer {config['api_key']}"
                response = await client.get(
                    f"{config['base_url'].rstrip('/')}/models", headers=headers
                )
                response.raise_for_status()
                ok = True
                message = "Model endpoint reachable."
            else:
                return {"ok": False, "status": "unknown", "message": "Unsupported provider."}
    except Exception as exc:
        if row is not None:
            row.is_connected = False
            row.status = "error"
            row.last_error = str(exc)[:500]
            db.commit()
        return {"ok": False, "status": "error", "message": str(exc)[:300]}

    if row is not None:
        row.is_connected = ok
        row.status = "connected" if ok else "error"
        row.last_error = "" if ok else message
        row.updated_at = datetime.now(timezone.utc)
        db.commit()
    return {"ok": ok, "status": row.status if row else "ready", "message": message}


async def tavily_search(db, org_id: str, query: str, max_results: int = 5) -> dict:
    config = get_integration_config(db, org_id, "tavily")
    api_key = config.get("api_key") or get_settings().tavily_api_key
    if not api_key:
        return {"ok": False, "error": "Tavily is not configured.", "results": []}
    try:
        async with httpx.AsyncClient(timeout=25) as client:
            response = await client.post(
                "https://api.tavily.com/search",
                json={
                    "api_key": api_key,
                    "query": query,
                    "max_results": max_results,
                    "search_depth": "basic",
                    "include_answer": False,
                    "include_raw_content": False,
                },
            )
            response.raise_for_status()
            body = response.json()
        results = [
            {
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "content": (item.get("content") or "")[:800],
                "score": item.get("score", 0),
            }
            for item in body.get("results", [])
            if item.get("url")
        ]
        return {"ok": True, "results": results, "error": ""}
    except Exception as exc:
        return {"ok": False, "results": [], "error": str(exc)[:300]}
