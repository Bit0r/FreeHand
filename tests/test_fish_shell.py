"""The local CLI follows Fish when it is the person's shell."""
from __future__ import annotations

import shutil

from fakes import make_session
from freehand import hooks, inputs, session
from freehand.runtime import agent, osutil


def fish_path() -> str:
    found = shutil.which("fish")
    assert found, "Fish is required for the Fish shell tests"
    return found


def test_find_shell_uses_the_persons_fish_shell(monkeypatch):
    fish = fish_path()
    monkeypatch.setattr(osutil, "WINDOWS", False)
    monkeypatch.setenv("SHELL", fish)
    assert osutil.find_shell() == fish
    assert osutil.shell_argv(fish, "printf fish", {}) == [fish, "-lc", "printf fish"]


def test_agent_shell_tool_runs_fish_syntax(tmp_path, monkeypatch):
    fish = fish_path()
    monkeypatch.setenv("SHELL", fish)
    h = make_session(tmp_path, "http://127.0.0.1:1")
    runtime = agent.Agent(h)
    runtime.start()
    result = runtime.tool_shell({"command": "set value fish; printf 'value=%s\\n' $value"}, 1)
    assert result.startswith("value=fish\n[exit 0")


def test_input_and_hook_commands_use_fish(tmp_path, monkeypatch):
    fish = fish_path()
    monkeypatch.setenv("SHELL", fish)
    rc, output = inputs.run_shell("set value input; printf 'input=%s\\n' $value", tmp_path)
    assert (rc, output.strip()) == (0, "input=input")
    rc, output, error = hooks._run_shell_json(
        "read -l payload; printf 'hook=%s\\n' $payload", {"payload": "hook"}, 5, tmp_path)
    assert (rc, output.strip(), error) == (0, 'hook={"payload": "hook"}', "")


def test_environment_describes_the_selected_shell(tmp_path, monkeypatch):
    fish = fish_path()
    monkeypatch.setenv("SHELL", fish)
    assert "shell: fish (commands run in fish -lc)" in session.environment(tmp_path)
