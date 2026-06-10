# -*- coding: utf-8 -*-
"""Centralized environment-variable access for deployable services."""

import os


class MissingConfigError(RuntimeError):
    """Raised when a required runtime setting is absent."""


def get_env(name, default=None, required=False):
    value = os.getenv(name, default)
    if required and not value:
        raise MissingConfigError(f"Missing required environment variable: {name}")
    return value


def get_int_env(name, default):
    value = get_env(name, str(default))
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise MissingConfigError(f"{name} must be an integer, got {value!r}") from exc


def get_float_env(name, default):
    value = get_env(name, str(default))
    try:
        return float(value)
    except (TypeError, ValueError) as exc:
        raise MissingConfigError(f"{name} must be a number, got {value!r}") from exc
