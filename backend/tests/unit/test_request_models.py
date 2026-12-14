"""Every request body refuses a field it does not know (security review
2026-12-14): a client's mistake, or a stranger's probe, is answered 422
instead of passing for a request the server read whole."""

from __future__ import annotations

import types
import typing
from typing import Any

from fastapi.routing import APIRoute
from pydantic import BaseModel

from app.core.config import Settings
from app.main import create_app

# Read on purpose with fields a newer app may add (app/api/v1/client_errors.py).
IGNORES_ON_PURPOSE = {"ClientErrorReport"}


def _models(annotation: Any, found: set[type[BaseModel]]) -> None:
    """The models an annotation holds: itself, its fields', its items'."""
    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        if annotation in found:
            return
        found.add(annotation)
        for field in annotation.model_fields.values():
            _models(field.annotation, found)
        return
    if typing.get_origin(annotation) is typing.Annotated:
        _models(typing.get_args(annotation)[0], found)
        return
    for argument in typing.get_args(annotation):
        _models(argument, found)
    if isinstance(annotation, types.UnionType):
        for argument in annotation.__args__:
            _models(argument, found)


def _routes(routes: list[Any]) -> list[APIRoute]:
    """Every API route, the included routers' too: FastAPI keeps those behind
    an entry of its own (`original_router`) since 0.140."""
    found: list[APIRoute] = []
    for route in routes:
        if isinstance(route, APIRoute):
            found.append(route)
        included = getattr(route, "original_router", None)
        if included is not None:
            found.extend(_routes(included.routes))
    return found


def _bodies() -> set[type[BaseModel]]:
    app = create_app(Settings(_env_file=None, app_env="local"))
    found: set[type[BaseModel]] = set()
    for route in _routes(app.routes):
        for param in route.dependant.body_params:
            _models(param.field_info.annotation, found)
    return found


def test_every_request_body_refuses_a_field_it_does_not_know() -> None:
    bodies = _bodies()
    # The walk reaches the ones that were missing it, nested ones included.
    assert {"ReceiptRequest", "ReceiptLine", "SaleLinePayload", "TelegramAuthRequest"} <= {
        model.__name__ for model in bodies
    }
    lax = sorted(
        model.__name__
        for model in bodies
        if model.model_config.get("extra") != "forbid" and model.__name__ not in IGNORES_ON_PURPOSE
    )
    assert lax == []
