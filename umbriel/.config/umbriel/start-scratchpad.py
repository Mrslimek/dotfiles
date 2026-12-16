#!/usr/bin/env python3
"""Start scratchpad windows in master-layout order after Umbriel starts."""

import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path


def request(payload):
    socket_path = os.environ.get("UMBRIEL_SOCKET") or str(
        Path(os.environ["XDG_RUNTIME_DIR"]) / f"umbriel-{os.environ['WAYLAND_DISPLAY']}.sock"
    )
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
        connection.settimeout(1)
        connection.connect(socket_path)
        connection.sendall((json.dumps(payload) + "\n").encode())
        with connection.makefile("r") as response:
            result = json.loads(response.readline())
    if "err" in result:
        raise RuntimeError(result["err"])
    return result["ok"]


def wait_for_window(app_id, excluded_ids=(), timeout=20):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            for window in request({"cmd": "windows"}):
                if window.get("app_id") == app_id and window.get("id") not in excluded_ids:
                    return window
        except (OSError, ValueError, TypeError, KeyError, RuntimeError):
            pass
        time.sleep(0.2)
    print(f"scratchpad: timed out waiting for {app_id}", file=sys.stderr)
    return None


for command, app_id in (
    (["ghostty", "--class=com.viktor.ScratchpadGhostty"], "com.viktor.ScratchpadGhostty"),
    (["euphonica"], "io.github.htkhiem.Euphonica"),
):
    try:
        subprocess.Popen(command)
    except OSError as error:
        print(f"scratchpad: could not start {command[0]}: {error}", file=sys.stderr)
        continue
    wait_for_window(app_id)

# Luciole shares an app ID across all its windows. Move only the window made
# by this launch, leaving later ordinary file-manager windows on the workspace.
try:
    existing_ids = {window["id"] for window in request({"cmd": "windows"})}
    subprocess.Popen(["luciole", str(Path.home() / "Projects")])
    window = wait_for_window("dev.noctalia.luciole", existing_ids)
    if window:
        request({"cmd": "action", "action": "window-focus", "window": window["id"]})
        if request({"cmd": "focused-window"}).get("id") != window["id"]:
            raise RuntimeError("Luciole lost focus before it could be moved")
        request({"cmd": "action", "action": "window-move-to-scratchpad", "scratchpad": "special"})
except (OSError, ValueError, TypeError, KeyError, RuntimeError) as error:
    print(f"scratchpad: could not place Luciole: {error}", file=sys.stderr)
