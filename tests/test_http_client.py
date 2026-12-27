"""Regression tests for the lazy singleton alias in ``api.http_client``."""

from __future__ import annotations

import asyncio
import importlib
import sys

import httpx
import pytest


def test_http_alias_returns_lazy_async_client_singleton():
    sys.modules.pop("api.http_client", None)
    mod = importlib.import_module("api.http_client")
    try:
        # Importing the module must not eagerly open a client pool.
        assert mod._client is None

        from api.http_client import http

        assert not isinstance(http, property)
        assert isinstance(http, httpx.AsyncClient)
        assert http is mod.get_http_client()

        with pytest.raises(AttributeError):
            _ = mod.does_not_exist
    finally:
        asyncio.run(mod.close_http_client())


def test_http_alias_recreates_client_after_close():
    mod = importlib.import_module("api.http_client")
    first = mod.http
    try:
        asyncio.run(mod.close_http_client())
        assert mod._client is None
        second = mod.http
        assert isinstance(second, httpx.AsyncClient)
        assert second is not first
    finally:
        asyncio.run(mod.close_http_client())
