"""Test helpers and shims.

This file provides a fallback implementation for ``pytest.lazy_fixture`` when the
``pytest-lazy-fixture`` plugin is not installed. The upstream tests in this
repository rely on ``pytest.lazy_fixture(...)`` for parametrization. Some CI or
local environments may not have the plugin installed even after installing
``.[tests]`` extras, so we provide a small shim to keep the test suite working.
"""
from __future__ import annotations

import pytest

try:  # pragma: no cover - passthrough when plugin is available
    from pytest_lazyfixture import lazy_fixture as _lazy_fixture  # type: ignore
except Exception:  # pragma: no cover

    class _LazyFixtureRef:
        def __init__(self, name: str):
            self.name = name

        def __repr__(self) -> str:  # pragma: no cover - debug aid
            return f"<lazy_fixture {self.name}>"

    def _lazy_fixture(name: str) -> "_LazyFixtureRef":
        return _LazyFixtureRef(name)

    def _resolve_lazy_fixtures(item: pytest.Item) -> None:
        # Replace any lazy fixture references with their actual values just-in-time
        for arg_name, arg_val in list(item.funcargs.items()):
            if isinstance(arg_val, _LazyFixtureRef):
                item.funcargs[arg_name] = item._request.getfixturevalue(arg_val.name)

    @pytest.hookimpl(trylast=True, hookwrapper=True)
    def pytest_runtest_call(item: pytest.Item):  # pragma: no cover - test hook
        _resolve_lazy_fixtures(item)
        yield

# Expose attribute on pytest module for compatibility with plugin usage
setattr(pytest, "lazy_fixture", _lazy_fixture)
