import asyncio
from pathlib import Path
from types import SimpleNamespace

import httpx

import app.services.images as images


def test_image_provider_falls_back_to_svg(monkeypatch):
    monkeypatch.setattr(images.settings, "image_provider", "auto")

    async def boom(*args, **kwargs):
        raise httpx.ConnectError("pollinations down")

    monkeypatch.setattr(httpx.AsyncClient, "get", boom)
    result = asyncio.run(
        images.generate_image(
            "Prove Stripe pays for itself", SimpleNamespace(name="Stripe"), "img-test", 0
        )
    )
    assert result.provider == "svg"
    assert result.is_simulated is True
    assert Path(result.path).exists()
