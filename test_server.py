# /// script
# requires-python = ">=3.10"
# dependencies = ["mcp>=2,<3", "pytest>=8"]
# ///
"""Checks the arguments server.py builds (no notification is posted). Run: uv run --script test_server.py"""
import sys

import pytest

import server


def test_minimal_uses_defaults():
    args = server.build_args("Build finished")
    assert args[:4] == ["-message", "Build finished", "-title", server.DEFAULT_TITLE]
    assert "-sound" in args


def test_all_options():
    args = server.build_args("Pick one", title="Review", subtitle="Project X", sound="Glass",
                             open_url="https://example.com/x", activate="com.apple.Terminal", group="ask-1",
                             ignore_dnd=True, sender="com.apple.Terminal")
    for flag, value in [("-subtitle", "Project X"), ("-sound", "Glass"), ("-open", "https://example.com/x"),
                        ("-activate", "com.apple.Terminal"), ("-group", "ask-1"), ("-sender", "com.apple.Terminal")]:
        assert args[args.index(flag) + 1] == value
    assert args[-1] == "-ignoreDnD"


def test_silent():
    assert "-sound" not in server.build_args("quiet", sound="none")


@pytest.mark.parametrize("url", ["file:///etc/passwd", "javascript:alert(1)", "/tmp/x"])
def test_open_url_must_be_web(url):
    with pytest.raises(ValueError):
        server.build_args("x", open_url=url)


def test_empty_message_refused():
    with pytest.raises(ValueError):
        server.build_args("   ")


def test_leading_option_characters_kept_literal():
    assert server.build_args("-v is a flag")[1] == " -v is a flag"
    assert server.build_args("[draft] ready")[1] == "\\[draft] ready"


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
