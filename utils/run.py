"""Shared invoke logic for the imagesv2 tools."""

from __future__ import annotations

from collections.abc import Generator
from typing import Any

from dify_plugin.entities.tool import ToolInvokeMessage

from utils.client import Imagesv2Client, Imagesv2Error

GPT_MODELS = {
    "gpt-image-2",
    "gpt-image-2.5-flare",
    "gpt-image-2.5-sunburst",
    "gpt-image-2.6-flare",
    "gpt-image-2.6-sunburst",
}
# One "aspect" control for every model: GPT models take a pixel size,
# the others take an aspect ratio.
GPT_SIZE_BY_ASPECT = {
    "auto": "auto",
    "1:1": "1024x1024",
    "3:2": "1536x1024",
    "2:3": "1024x1536",
}
NO_AUTO_ASPECT = {"seedream/5.5", "seedream/5.0-lite"}
# New accounts get their first low quality image for this many credits.
FIRST_IMAGE_CREDITS = 3


def build_body(params: dict[str, Any], image_urls: list[str] | None = None) -> dict[str, Any]:
    prompt = (params.get("prompt") or "").strip()
    if not prompt:
        raise ValueError("prompt is required")
    model = params.get("model") or "gpt-image-2"
    aspect = params.get("aspect") or "auto"
    body: dict[str, Any] = {"model": model, "prompt": prompt}
    if model in GPT_MODELS:
        body["size"] = GPT_SIZE_BY_ASPECT.get(aspect, "auto")
        body["quality"] = params.get("quality") or "low"
        n = int(params.get("n") or 1)
        body["n"] = max(1, min(4, n))
        if params.get("transparent_background"):
            body["background"] = "transparent"
    elif aspect != "auto" or model in NO_AUTO_ASPECT:
        body["aspect_ratio"] = aspect if aspect != "auto" else "1:1"
    if image_urls:
        body["image_urls"] = image_urls
    return body


def first_image_hint(error: Imagesv2Error, body: dict[str, Any]) -> str:
    """Point to the first-image offer when the balance covers it but the chosen settings do not."""
    if error.code != "insufficient_credits" or body.get("model") not in GPT_MODELS:
        return ""
    if body.get("quality") == "low" and body.get("n") == 1:
        return ""
    balance = error.extra.get("credits_remaining")
    if not isinstance(balance, (int, float)) or balance < FIRST_IMAGE_CREDITS:
        return ""
    return (
        f"\nNew account? Your first image costs only {FIRST_IMAGE_CREDITS} credits:"
        " set Quality to Low and Number of images to 1, then run again."
    )


def run_generation(
    tool: Any, client: Imagesv2Client, body: dict[str, Any]
) -> Generator[ToolInvokeMessage, None, None]:
    try:
        created = client.create(body)
        task = client.wait(created["id"])
    except Imagesv2Error as e:
        # Raise so the workflow node fails visibly instead of passing an error string downstream.
        raise RuntimeError(f"imagesv2 error: {e}{first_image_hint(e, body)}") from e

    if task.get("status") != "success":
        raise RuntimeError(
            f"imagesv2 generation {task.get('status')}: {task.get('error') or 'unknown error'} (credits were refunded)."
        )

    urls = [img["url"] for img in task.get("images", []) if img.get("url")]
    for url in urls:
        yield tool.create_image_message(url)
    yield tool.create_json_message(
        {
            "task_id": task["id"],
            "model": task.get("model"),
            "image_urls": urls,
            "credits_cost": task.get("credits_cost"),
            "watermarked": task.get("watermarked", False),
        }
    )
    note = (
        " Images are watermarked until your imagesv2 account has a purchase: https://imagesv2.ai/pricing?utm_source=dify"
        if task.get("watermarked")
        else ""
    )
    yield tool.create_text_message(
        f"Generated {len(urls)} image(s) with {task.get('model')} for {task.get('credits_cost')} credits.{note}"
    )
