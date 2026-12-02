"""Render Free 24/7 keepalive + /health.

Render free web service uxlab qolmasligi uchun:
- `/health` HTTP endpoint
- serverning o'ziga davriy ping (RENDER_EXTERNAL_URL / RENDER_INTERNAL_HOSTNAME)

Kompyuter o'chiq bo'lsa ham, bu kod RENDER serverning ichida ishlaydi.
"""
import asyncio
import logging

from aiohttp import web

import config

log = logging.getLogger(__name__)

HEALTH_BODY = "ok"


async def _health(_request: web.Request) -> web.Response:
    return web.Response(text=HEALTH_BODY)


def _ping_url() -> str | None:
    if config.RENDER_EXTERNAL_URL:
        return config.RENDER_EXTERNAL_URL + "/health"
    if config.RENDER_INTERNAL_HOSTNAME:
        host = config.RENDER_INTERNAL_HOSTNAME
        if not host.startswith("http://") and not host.startswith("https://"):
            host = "http://" + host
        return host + f":{config.PORT}/health"
    # Localhost self-ping fallback
    return f"http://127.0.0.1:{config.PORT}/health"


async def start_health_server(app_runner: web.AppRunner | None = None) -> web.AppRunner:
    app = web.Application()
    app.router.add_get("/health", _health)
    app.router.add_get("/", _health)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, host="0.0.0.0", port=config.PORT)
    await site.start()
    log.info("Health server listening on 0.0.0.0:%s/health", config.PORT)
    return runner


async def _keepalive_loop(interval: float) -> None:
    # Birinchi pingdan oldin server biroz boshlashiga ruxsat
    await asyncio.sleep(2)
    while True:
        try:
            await asyncio.sleep(max(30.0, interval))
            url = _ping_url()
            if not url:
                continue
            import httpx2

            async with httpx2.AsyncClient(timeout=15.0) as client:
                response = await client.get(url, headers={"User-Agent": "talabaai-keepalive"})
            log.info("Keepalive ping %s -> %s", url, response.status_code)
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            log.warning("Keepalive ping failed: %s", exc)


def start_keepalive() -> asyncio.Task | None:
    if not config.KEEPALIVE_ENABLED:
        return None
    return asyncio.create_task(_keepalive_loop(config.KEEPALIVE_INTERVAL))


async def stop_health_server(runner: web.AppRunner | None) -> None:
    if runner is None:
        return
    try:
        await runner.cleanup()
    except Exception:
        pass
