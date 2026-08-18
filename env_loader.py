# -*- coding: utf-8 -*-
"""Tiny dependency-free .env loader used before config.py is imported."""
import os
import shlex


def load(path=None):
    path = path or os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
    if not os.path.isfile(path):
        return False
    try:
        with open(path, 'r', encoding='utf-8') as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith('#') or '=' not in line:
                    continue
                key, value = line.split('=', 1)
                key = key.strip()
                if key.startswith('export '):
                    key = key[7:].strip()
                if not key or not key.replace('_', '').isalnum():
                    continue
                value = value.strip()
                try:
                    parts = shlex.split(value, comments=True, posix=True)
                    value = parts[0] if parts else ''
                except ValueError:
                    value = value.strip('"\'')
                os.environ.setdefault(key, value)
        return True
    except OSError:
        return False
