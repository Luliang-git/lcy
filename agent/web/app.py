from __future__ import annotations

import json
import os
import uuid
from pathlib import Path

from aiohttp import web
from loguru import logger

from .auth_guard import auth_guard_middleware
from .container import WebContainer
from .origin_guard import origin_guard_middleware
from .routes import (
    assets,
    chat,
    control,
    desktop_pet,
    diagnostics,
    external,
    memory,
    model,
    plans,
    projects,
    scheduler,
    sessions,
    sidebar,
    skills,
    tasks,
    team,
)


@web.middleware
async def error_middleware(request: web.Request, handler):
    try:
        return await handler(request)
    except web.HTTPException as exc:
        if request.path.startswith("/api/"):
            return web.json_response(
                {"error": exc.reason or exc.text},
                status=exc.status,
                dumps=lambda value: json.dumps(value, ensure_ascii=False),
            )
        raise
    except Exception:
        error_id = uuid.uuid4().hex[:12]
        logger.exception("Unhandled exception in {} [{}]", request.path, error_id)
        if request.path.startswith("/api/"):
            return web.json_response(
                {"error": "Internal server error", "errorId": error_id},
                status=500,
                dumps=lambda value: json.dumps(value, ensure_ascii=False),
            )
        raise


def create_app(
    root: Path,
    *,
    webui_host: str | None = None,
    webui_port: int | None = None,
) -> web.Application:
    container = WebContainer.create(root, webui_host=webui_host, webui_port=webui_port)
    state = container.state
    # error_middleware is outermost so guard rejections on /api/* render as JSON.
    app = web.Application(middlewares=[error_middleware, origin_guard_middleware, auth_guard_middleware])
    app["container"] = container
    app["state"] = state
    app["webui_port"] = webui_port
    app["auth_token"] = (os.environ.get("LECAI_WEBUI_TOKEN") or "").strip()
    for register in (
        sessions.register,
        sidebar.register,
        skills.register,
        assets.register,
        memory.register,
        plans.register,
        projects.register,
        control.register,
        diagnostics.register,
        desktop_pet.register,
        tasks.register,
        team.register,
        scheduler.register,
        external.register,
        model.register,
        chat.register,
    ):
        register(app, state)
    _register_browser_frontend(app, root)
    app.router.add_route("*", "/{tail:.*}", state.not_found)
    app.on_startup.append(_startup)
    app.on_cleanup.append(_cleanup)
    return app


def _register_browser_frontend(app: web.Application, root: Path) -> None:
    renderer_dir = root / "desktop" / "out" / "renderer"
    index_file = renderer_dir / "index.html"
    if not index_file.exists():
        logger.info("Browser frontend not found at {}; web mode stays API-only", index_file)
        return

    async def serve_index(_request: web.Request) -> web.FileResponse:
        return web.FileResponse(index_file)

    app.router.add_static("/assets", renderer_dir / "assets", show_index=False)
    favicon = renderer_dir / "favicon.svg"
    if favicon.exists():
        app.router.add_get("/favicon.svg", lambda _request: web.FileResponse(favicon))

    app.router.add_get("/", serve_index)
    app.router.add_get(r"/{path:(?!api/|ws$|assets/|favicon\.svg$).*}", serve_index)


async def _startup(app: web.Application) -> None:
    container: WebContainer = app["container"]
    await container.startup(app)


async def _cleanup(app: web.Application) -> None:
    container: WebContainer = app["container"]
    await container.cleanup(app)
