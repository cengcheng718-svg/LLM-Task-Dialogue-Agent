# -*- coding: utf-8 -*-
"""Small structured tracing helpers for request-level observability."""

import json
import time
import uuid
from contextlib import contextmanager

from utils import logger


def new_trace_id(prefix="trace"):
    return f"{prefix}-{uuid.uuid4().hex[:12]}"


def log_event(event, trace_id=None, **fields):
    payload = {
        "event": event,
        "trace_id": trace_id,
        "ts": round(time.time(), 3),
    }
    payload.update(fields)
    logger.info(json.dumps(payload, ensure_ascii=False, default=str))


@contextmanager
def trace_span(name, trace_id=None, **fields):
    start = time.time()
    log_event(f"{name}.start", trace_id, **fields)
    try:
        yield
    except Exception as exc:
        log_event(
            f"{name}.error",
            trace_id,
            elapsed_ms=round((time.time() - start) * 1000, 2),
            error=str(exc),
            **fields,
        )
        raise
    else:
        log_event(
            f"{name}.end",
            trace_id,
            elapsed_ms=round((time.time() - start) * 1000, 2),
            **fields,
        )
