import ast
import json
import re
import socket
import subprocess
import sys

from pathlib import Path

import pytest

import zbrush_mcp_cli


def test_cli_syntax_is_compatible_with_python_39():
    source = Path(zbrush_mcp_cli.__file__).read_text(encoding="utf-8")

    ast.parse(source, feature_version=(3, 9))


def test_repository_has_no_personal_python_path():
    root = Path(__file__).resolve().parents[1]
    checked_files = [
        *sorted(root.rglob("*.md")),
        root / "e2e_smoke.py",
        *sorted((root / "tests").glob("test_m*.py")),
    ]

    for path in checked_files:
        content = path.read_text(encoding="utf-8")
        assert re.search(r"C:\\+Users\\+Admin", content) is None, path


def test_install_script_checks_native_command_failures():
    root = Path(__file__).resolve().parents[1]
    script = (root / "scripts" / "install.ps1").read_text(encoding="utf-8")

    assert script.count("if ($LASTEXITCODE -ne 0)") >= 3


def test_doctor_reports_unreachable_bridge(capsys):
    result = zbrush_mcp_cli.main(
        ["doctor", "--host", "127.0.0.1", "--port", "1", "--timeout", "0.05"]
    )

    payload = json.loads(capsys.readouterr().out)
    assert result == 1
    assert payload == {
        "host": "127.0.0.1",
        "port": 1,
        "status": "unreachable",
    }


def test_doctor_reports_reachable_bridge(capsys):
    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    listener.listen(1)
    port = listener.getsockname()[1]
    try:
        result = zbrush_mcp_cli.main(
            ["doctor", "--host", "127.0.0.1", "--port", str(port)]
        )
    finally:
        listener.close()

    payload = json.loads(capsys.readouterr().out)
    assert result == 0
    assert payload == {
        "host": "127.0.0.1",
        "port": port,
        "status": "reachable",
    }


@pytest.mark.parametrize("override, expected", [(None, 9877), ("20123", 20123)])
def test_bundled_bridge_server_and_doctor_agree(monkeypatch, override, expected):
    # Exercise the plugin bootstrap without loading the host or binding a port.
    monkeypatch.setitem(sys.modules, "zbrush.commands", None)
    from third_party import dcc_mcp_zbrush_socket_bridge as plugin

    for name in ("ZBRUSH_BRIDGE_HOST", "DCC_MCP_ZBRUSH_SOCKET_HOST",
                 "DCC_MCP_ZBRUSH_BRIDGE_LOG"):
        monkeypatch.delenv(name, raising=False)
    for name in ("ZBRUSH_BRIDGE_PORT", "DCC_MCP_ZBRUSH_SOCKET_PORT"):
        if override is None:
            monkeypatch.delenv(name, raising=False)
        else:
            monkeypatch.setenv(name, override)
    monkeypatch.setattr(plugin, "_running_in_zbrush", lambda: True)
    monkeypatch.setattr(plugin, "_install_menu", lambda: True)
    monkeypatch.setattr(plugin, "_start_bridge", lambda host, port: (host, port))
    assert plugin.bootstrap_bridge() == ("127.0.0.1", expected)

    # The server reads the environment at import, just like a new MCP process.
    run = subprocess.run([
        sys.executable, "-c",
        "import server, zbrush_mcp_cli as cli; "
        "cli._doctor = lambda host, port, timeout: print(host, port); "
        "print(server.BRIDGE_HOST, server.BRIDGE_PORT); cli.main(['doctor'])",
    ], cwd=Path(zbrush_mcp_cli.__file__).parent, check=True, capture_output=True, text=True)
    assert run.stdout.splitlines() == [f"127.0.0.1 {expected}"] * 2


def test_serve_delegates_to_existing_server(monkeypatch):
    monkeypatch.setattr(zbrush_mcp_cli.server, "main", lambda: 7)

    assert zbrush_mcp_cli.main(["serve"]) == 7
