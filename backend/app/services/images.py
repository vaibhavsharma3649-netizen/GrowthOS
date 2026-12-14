import base64
import re
from dataclasses import dataclass
from html import escape
from pathlib import Path
from urllib.parse import quote

import httpx

from app.config import get_settings

settings = get_settings()


@dataclass
class ImageResult:
    path: str
    url: str
    provider: str
    is_simulated: bool


def make_svg(path: Path, brand_name: str, headline: str, body: str, cta: str) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    def wrap(text: str, width: int = 42) -> list[str]:
        words = text.split()
        lines: list[str] = []
        current = ""
        for word in words:
            candidate = f"{current} {word}".strip()
            if len(candidate) > width and current:
                lines.append(current)
                current = word
            else:
                current = candidate
        if current:
            lines.append(current)
        return lines

    headline_lines = wrap(headline, 28)
    body_lines = wrap(body, 52)
    headline_svg = "".join(
        f'<tspan x="80" dy="{0 if i == 0 else 64}">{escape(line)}</tspan>'
        for i, line in enumerate(headline_lines)
    )
    body_svg = "".join(
        f'<tspan x="80" dy="{0 if i == 0 else 36}">{escape(line)}</tspan>'
        for i, line in enumerate(body_lines)
    )
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="628" viewBox="0 0 1200 628">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#0b1220"/>
      <stop offset="0.55" stop-color="#12263f"/>
      <stop offset="1" stop-color="#1d4ed8"/>
    </linearGradient>
    <radialGradient id="glow" cx="0.85" cy="0.1" r="0.8">
      <stop offset="0" stop-color="#60a5fa" stop-opacity="0.55"/>
      <stop offset="1" stop-color="#60a5fa" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="1200" height="628" fill="url(#bg)"/>
  <rect width="1200" height="628" fill="url(#glow)"/>
  <circle cx="1010" cy="120" r="170" fill="#ffffff" opacity="0.06"/>
  <circle cx="1080" cy="480" r="120" fill="#ffffff" opacity="0.05"/>
  <text x="80" y="86" fill="#93c5fd" font-family="Segoe UI, Arial, sans-serif" font-size="26" font-weight="600" letter-spacing="3">{escape(brand_name.upper())}</text>
  <text x="80" y="220" fill="#ffffff" font-family="Segoe UI, Arial, sans-serif" font-size="60" font-weight="700">{headline_svg}</text>
  <text x="80" y="420" fill="#dbeafe" font-family="Segoe UI, Arial, sans-serif" font-size="27">{body_svg}</text>
  <rect x="80" y="510" width="310" height="70" rx="35" fill="#3b82f6"/>
  <text x="235" y="555" text-anchor="middle" fill="#ffffff" font-family="Segoe UI, Arial, sans-serif" font-size="28" font-weight="600">{escape(cta)}</text>
  <text x="1120" y="590" text-anchor="end" fill="#bfdbfe" font-family="Segoe UI, Arial, sans-serif" font-size="18" opacity="0.8">Simulated demo creative</text>
</svg>
'''
    path.write_text(svg, encoding="utf-8")
    return path


def media_root() -> Path:
    root = Path(get_settings().media_dir)
    root.mkdir(parents=True, exist_ok=True)
    return root


class _EndpointGone(Exception):
    pass


async def _generate_via_api(
    prompt: str,
    target_dir: Path,
    campaign_id: str,
    index: int,
    config: dict,
) -> ImageResult:
    api_key = config["api_key"]
    base_url = (config.get("base_url") or "").strip().rstrip("/")
    model = (config.get("model") or "").strip()
    headers = {"Authorization": f"Bearer {api_key}", "Accept": "application/json"}

    if api_key.startswith("nvapi-") or "nvidia.com" in base_url:
        raw_model = model or "stabilityai/stable-diffusion-3-medium"
        if raw_model.startswith("http"):
            endpoint = raw_model
        else:
            chosen_model = re.sub(r"^/?(?:v1/)?(?:genai/)?", "", raw_model).strip("/")
            if base_url and ("/genai/" in base_url or base_url.endswith(chosen_model)):
                endpoint = base_url
            elif base_url.endswith("/genai"):
                endpoint = f"{base_url}/{chosen_model}"
            else:
                endpoint = f"https://ai.api.nvidia.com/v1/genai/{chosen_model}"

        candidates = [endpoint]
        for alt in (
            "https://ai.api.nvidia.com/v1/genai/black-forest-labs/flux.1-schnell",
            "https://ai.api.nvidia.com/v1/genai/stabilityai/stable-diffusion-3.5-large",
        ):
            if alt not in candidates:
                candidates.append(alt)

        body = None
        first_error = ""
        async with httpx.AsyncClient(timeout=60.0) as client:
            for url in candidates:
                if "klein" in url.lower():
                    payload = {"prompt": prompt}
                elif "schnell" in url.lower():
                    payload = {"prompt": prompt, "width": 1024, "height": 1024, "seed": 0, "steps": 4}
                elif "flux" in url.lower():
                    payload = {
                        "prompt": prompt,
                        "mode": "base",
                        "cfg_scale": 3.5,
                        "width": 1024,
                        "height": 1024,
                        "seed": 0,
                        "steps": 50,
                    }
                else:
                    payload = {"prompt": prompt}
                response = await client.post(url, json=payload, headers=headers)
                if response.status_code in {400, 422} and payload != {"prompt": prompt}:
                    response = await client.post(url, json={"prompt": prompt}, headers=headers)
                if response.status_code in {404, 410}:
                    if not first_error:
                        first_error = f"HTTP {response.status_code} for {url}: {response.text[:160]}"
                    continue
                if response.status_code >= 400:
                    raise RuntimeError(f"HTTP {response.status_code} for {url}: {response.text[:240]}")
                body = response.json()
                break
        if body is None:
            raise RuntimeError(first_error or "NVIDIA image endpoint returned 404/410")
        b64 = ""
        if isinstance(body.get("artifacts"), list) and body["artifacts"]:
            b64 = body["artifacts"][0].get("base64", "")
        elif isinstance(body.get("data"), list) and body["data"]:
            b64 = body["data"][0].get("b64_json", "")
        elif isinstance(body.get("image"), str):
            b64 = body["image"]
        if not b64:
            raise ValueError("NVIDIA image API returned no image payload")
        png_path = target_dir / f"image-{index}.png"
        png_path.write_bytes(base64.b64decode(b64))
        return ImageResult(
            path=str(png_path),
            url=f"/media/{campaign_id}/image-{index}.png",
            provider="nvidia",
            is_simulated=False,
        )

    endpoint_base = base_url or "https://api.openai.com/v1"
    chosen_model = model or "dall-e-3"
    async with httpx.AsyncClient(timeout=45.0) as client:
        response = await client.post(
            f"{endpoint_base}/images/generations",
            json={
                "model": chosen_model,
                "prompt": prompt,
                "size": "1024x1024",
                "response_format": "b64_json",
            },
            headers=headers,
        )
        response.raise_for_status()
        body = response.json()
    item = (body.get("data") or [{}])[0]
    png_path = target_dir / f"image-{index}.png"
    if item.get("b64_json"):
        png_path.write_bytes(base64.b64decode(item["b64_json"]))
    elif item.get("url"):
        async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
            img_res = await client.get(item["url"])
            img_res.raise_for_status()
            png_path.write_bytes(img_res.content)
    else:
        raise ValueError("Image API returned no image data")
    return ImageResult(
        path=str(png_path),
        url=f"/media/{campaign_id}/image-{index}.png",
        provider="openai",
        is_simulated=False,
    )


async def generate_image(
    prompt: str,
    brand,
    campaign_id: str,
    index: int,
    db=None,
    org_id: str | None = None,
) -> ImageResult:
    target_dir = media_root() / campaign_id
    target_dir.mkdir(parents=True, exist_ok=True)

    if db is not None and org_id:
        from app.services.integrations import get_integration_config

        image_config = get_integration_config(db, org_id, "image")
        if image_config.get("api_key"):
            return await _generate_via_api(prompt, target_dir, campaign_id, index, image_config)

    if settings.image_provider != "svg":
        try:
            encoded = quote(prompt, safe="")
            image_url = (
                f"https://image.pollinations.ai/prompt/{encoded}"
                f"?width=1024&height=1024&nologo=true&seed={index}"
            )
            async with httpx.AsyncClient(timeout=12.0, follow_redirects=True) as client:
                response = await client.get(image_url)
            response.raise_for_status()
            if response.content:
                jpg_path = target_dir / f"image-{index}.jpg"
                jpg_path.write_bytes(response.content)
                return ImageResult(
                    path=str(jpg_path),
                    url=f"/media/{campaign_id}/image-{index}.jpg",
                    provider="pollinations",
                    is_simulated=False,
                )
        except Exception:
            pass

    svg_path = target_dir / f"image-{index}.svg"
    make_svg(
        svg_path,
        getattr(brand, "name", "Brand"),
        prompt[:90],
        "Simulated creative generated locally; no image model was used.",
        "Learn more",
    )
    return ImageResult(
        path=str(svg_path),
        url=f"/media/{campaign_id}/image-{index}.svg",
        provider="svg",
        is_simulated=True,
    )
