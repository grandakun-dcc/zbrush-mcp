"""Exercise the real wire format and vendored queue without a live ZBrush."""

import json
import sys
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

import server


@pytest.fixture
def wire(monkeypatch):
    # Ensure the standalone plugin cannot bootstrap a host or socket.
    monkeypatch.setitem(sys.modules, "zbrush.commands", None)
    monkeypatch.delenv("DCC_MCP_ZBRUSH_BRIDGE_LOG", raising=False)
    from third_party import dcc_mcp_zbrush_socket_bridge as bridge

    clock = SimpleNamespace(now=1700000000.0)
    monkeypatch.setattr(server, "time", SimpleNamespace(time=lambda: clock.now))
    monkeypatch.setattr(bridge, "time", SimpleNamespace(
        time=lambda: clock.now, monotonic=lambda: clock.now - 1700000000.0,
    ))
    sock = Mock()
    monkeypatch.setattr(server.socket, "create_connection", lambda *a, **kw: sock)
    return bridge, sock, clock


@pytest.mark.parametrize("timeout, delay, expired", [
    (120, 150, True),  # UI resumes after the caller has stopped waiting.
    (1, 2, True),      # Even calls shorter than the reply margin must expire.
    (120, 1, False),
])
def test_queue_honors_caller_deadline(wire, monkeypatch, timeout, delay, expired):
    bridge, sock, clock = wire
    handler = Mock(return_value={"result": {"selected": True}})
    monkeypatch.setattr(bridge, "_handle_request", handler)

    # Run the actual queue pump on a simulated UI tick instead of sleeping.
    def tick(wait_seconds):
        clock.now += delay
        bridge._drain_request_queue()
        return event.is_set()

    event = bridge.threading.Event()
    monkeypatch.setattr(event, "wait", tick)
    monkeypatch.setattr(bridge, "threading", SimpleNamespace(Event=lambda: event))

    def reply(_size):
        request = json.loads(sock.sendall.call_args.args[0])
        response = bridge._route_request(request)
        return (json.dumps(response) + "\n").encode()

    sock.recv.side_effect = reply
    params = {"index": 3}
    if expired:
        with pytest.raises(server.BridgeError) as error:
            server.bridge_call("select_subtool", params, timeout=timeout)
        assert error.value.code == -32004
        assert error.value.data["executed"] is False
        handler.assert_not_called()
    else:
        result = server.bridge_call("select_subtool", params, timeout=timeout)
        assert result == {"selected": True}
        handler.assert_called_once()
    payload = json.loads(sock.sendall.call_args.args[0])
    assert payload["params"] == params == {"index": 3}
    assert 1700000000000 < payload["deadline_unix_ms"] < 1700000000000 + timeout * 1000
    assert bridge._ACTIVE_REQUEST is None


def test_lost_reply_does_not_resubmit_a_write(wire):
    _, sock, _ = wire
    sock.recv.side_effect = server.socket.timeout()
    with pytest.raises(server.BridgeError) as error:
        server.bridge_call("select_subtool", {"index": 3})
    assert error.value.code == "ETIMEDOUT"
    sock.sendall.assert_called_once()


def test_ping_bypasses_host_queue(wire):
    bridge, sock, _ = wire
    sock.recv.side_effect = lambda size: (
        json.dumps(bridge._route_request(json.loads(sock.sendall.call_args.args[0]))) + "\n"
    ).encode()
    assert server.bridge_call("ping")["ok"] is True
    assert "deadline_unix_ms" not in json.loads(sock.sendall.call_args.args[0])
