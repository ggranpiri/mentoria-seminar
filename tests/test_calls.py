import secrets
import time

import jwt
import pytest

from mentoria_api.calls import issue_token


def test_grants(monkeypatch):
    secret = secrets.token_hex(32)
    monkeypatch.setenv("LIVEKIT_API_KEY", "unit-test")
    monkeypatch.setenv("LIVEKIT_API_SECRET", secret)

    def claims():
        return jwt.decode(issue_token("lesson", "Guest"), secret, algorithms=["HS256"])

    first = claims()
    assert first["sub"] != claims()["sub"]
    assert first["name"] == "Guest"
    assert 0 < first["exp"] - time.time() <= 900
    video = first["video"]
    assert video["room"] == "lesson" and video["roomJoin"]
    assert video["canPublish"] and video["canSubscribe"]
    assert not video.get("roomAdmin") and not video.get("canPublishData")


def test_no_credentials(monkeypatch):
    monkeypatch.delenv("LIVEKIT_API_SECRET", raising=False)
    monkeypatch.setenv("LIVEKIT_API_KEY", "unit-test")
    with pytest.raises(KeyError):
        issue_token("lesson", "Guest")


@pytest.mark.parametrize("room,name", [("", "Guest"), ("lesson", " ")])
def test_empty_fields(room, name):
    with pytest.raises(ValueError):
        issue_token(room, name)
