# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Junbo Zheng

import json

import pytest

from ip_report import webhook
from ip_report.config import Config, SmtpConfig, WebhookConfig


def _cfg(url="https://example.com/hook"):
    return Config(
        smtp=SmtpConfig(
            server="smtp.example.com",
            port=465,
            username="you@example.com",
            password="pw",
            from_addr="you@example.com",
            to=["a@example.com"],
        ),
        webhook=WebhookConfig(url=url),
    )


class _Resp:
    def __init__(self, payload):
        self._payload = payload

    def read(self):
        return json.dumps(self._payload).encode()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def test_send_posts_text_message(monkeypatch):
    seen = {}

    def fake_urlopen(req, timeout):
        seen["url"] = req.full_url
        seen["data"] = json.loads(req.data)
        seen["timeout"] = timeout
        return _Resp({"code": 0})

    monkeypatch.setattr(webhook, "urlopen", fake_urlopen)
    webhook.send_report(_cfg(), "subject", "line1\nline2")
    assert seen["url"] == "https://example.com/hook"
    assert seen["timeout"] == webhook._TIMEOUT
    assert seen["data"] == {
        "msg_type": "text",
        "content": {"text": "subject\nline1\nline2"},
    }


def test_send_raises_on_bot_error(monkeypatch):
    monkeypatch.setattr(
        webhook,
        "urlopen",
        lambda req, timeout: _Resp({"code": 19021, "msg": "sign match fail"}),
    )
    with pytest.raises(OSError, match="19021"):
        webhook.send_report(_cfg(), "subject", "body")
