"""073: holdout schema and command/HTTP/browser runners."""

from __future__ import annotations

import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from swarm import holdout


def _spec(tmp_path: Path, text: str) -> Path:
    spec = tmp_path / "specs" / "product" / "001-demo"
    spec.mkdir(parents=True)
    (spec / "holdout.toml").write_text(text)
    return spec


def test_command_holdout_passes_and_fails(tmp_path: Path) -> None:
    spec = _spec(
        tmp_path,
        '[[scenario]]\nname = "ok"\nkind = "command"\n'
        f'argv = ["{sys.executable}", "-c", "print(\\"ok\\")"]\n'
        'expect_stdout = "ok"\n\n'
        '[[scenario]]\nname = "bad"\nkind = "command"\n'
        f'argv = ["{sys.executable}", "-c", "print(\\"no\\")"]\n'
        'expect_stdout = "ok"\n',
    )
    result = holdout.run_all(spec, root=tmp_path)
    assert result["required"] and result["executed"]
    assert result["failed"] == ["bad"]
    assert result["passed"] is False


def test_selftest_proves_a_passing_holdout_can_fail(tmp_path: Path) -> None:
    spec = _spec(
        tmp_path,
        '[[scenario]]\nname = "ok"\nkind = "command"\n'
        f'argv = ["{sys.executable}", "-c", "print(\\"ok\\")"]\n'
        'expect_stdout = "ok"\n',
    )
    assert holdout.run_all(spec, root=tmp_path)["passed"] is True
    assert holdout.run_all(spec, root=tmp_path, selftest=True)["passed"] is False


def test_http_holdout_uses_status_and_body(tmp_path: Path) -> None:
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            body = b'{"status":"ok"}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args: object) -> None:
            return

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        spec = _spec(
            tmp_path,
            '[[scenario]]\nname = "api"\nkind = "http"\n'
            f'base_url = "http://127.0.0.1:{server.server_port}"\n'
            'path = "/health"\nexpect_status = 200\nexpect_body = \'"status"\'\n',
        )
        result = holdout.run_all(spec, root=tmp_path)
        assert result["passed"] is True
    finally:
        server.shutdown()
        server.server_close()


def test_browser_holdout_delegates_to_the_target_command(tmp_path: Path) -> None:
    spec = _spec(
        tmp_path,
        '[[scenario]]\nname = "browser"\nkind = "browser"\n'
        f'command = ["{sys.executable}", "-c", "print(\\"browser ok\\")"]\n'
        'expect_stdout = "browser ok"\n',
    )
    result = holdout.run_all(spec, root=tmp_path)
    assert result["passed"] is True


def test_missing_holdout_and_disable(tmp_path: Path) -> None:
    empty = tmp_path / "specs" / "product" / "002-empty"
    empty.mkdir(parents=True)
    assert holdout.run_all(empty, root=tmp_path)["required"] is False
    spec = _spec(
        tmp_path,
        '[[scenario]]\nname = "ok"\nkind = "command"\n'
        f'argv = ["{sys.executable}", "-c", "print(\\"ok\\")"]\n',
    )
    assert holdout.run_all(spec, root=tmp_path, env={"SWARM_HOLDOUT": "0"})["disabled"] is True


def test_invalid_schema_is_rejected(tmp_path: Path) -> None:
    spec = _spec(tmp_path, '[[scenario]]\nname = "x"\nkind = "nope"\n')
    with pytest.raises(holdout.HoldoutError):
        holdout.load(spec)
