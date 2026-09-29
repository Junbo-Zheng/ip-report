# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Junbo Zheng

"""Post the report to a Feishu (Lark) group-bot webhook."""

import json
import logging
from urllib.request import Request, urlopen

from ip_report.config import Config

logger = logging.getLogger(__name__)

_TIMEOUT = 15


def send_report(cfg: Config, subject: str, body: str) -> None:
    req = Request(
        cfg.webhook.url,
        data=json.dumps(
            {"msg_type": "text", "content": {"text": f"{subject}\n{body}"}}
        ).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    # Feishu answers HTTP 200 even when it rejects the message, so the
    # status has to come from the response body.
    with urlopen(req, timeout=_TIMEOUT) as resp:
        result = json.loads(resp.read())
    if result.get("code") != 0:
        raise OSError(
            f"webhook rejected the report: {result.get('code')} {result.get('msg')}"
        )
    logger.info("report posted to webhook")
