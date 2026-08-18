# -*- coding: utf-8 -*-
"""AutoVless v4 | Shared SQLite pool (thread-local, WAL).

چرا این فایل اضافه شد:
  قبلا هر ماژول (db / ipcache / proxyip) در *هر کوئری* یک sqlite3.connect
  تازه می‌زد، دو تا PRAGMA اجرا می‌کرد و اتصال را هم نمی‌بست (چون
  `with sqlite3.connect(...)` فقط commit می‌کند، close نمی‌کند). در یک دور
  اسکن این یعنی صدها اتصال باز و صدها تراکنش جداگانه روی یک فایل واحد؛
  نتیجه‌اش قفل شدن دیتابیس و کند شدن پاسخ ربات بود.

  اینجا برای هر ترد فقط یک اتصال پایدارِ تیون‌شده ساخته می‌شود و نوشتن‌ها
  به صورت دسته‌ای داخل یک تراکنش انجام می‌شوند.
"""
import contextlib
import os
import sqlite3
import threading

from config import DB_PATH

_local = threading.local()
_write_lock = threading.RLock()

_PRAGMAS = (
    'PRAGMA journal_mode=WAL',
    'PRAGMA synchronous=NORMAL',
    'PRAGMA temp_store=MEMORY',
    'PRAGMA cache_size=-16000',      # ~16MB page cache
    'PRAGMA mmap_size=268435456',    # 256MB mmap read
    'PRAGMA busy_timeout=15000',
)


def conn():
    """اتصال پایدار همین ترد (lazy)."""
    c = getattr(_local, 'c', None)
    if c is not None:
        return c
    folder = os.path.dirname(os.path.abspath(DB_PATH))
    if folder and not os.path.isdir(folder):
        try:
            os.makedirs(folder, exist_ok=True)
        except Exception:
            pass
    c = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False,
                        isolation_level=None)
    c.row_factory = sqlite3.Row
    cur = c.cursor()
    for p in _PRAGMAS:
        try:
            cur.execute(p)
        except Exception:
            pass
    cur.close()
    _local.c = c
    return c


@contextlib.contextmanager
def write():
    """یک تراکنش نوشتن؛ همه‌ی نوشتن‌های یک دسته را داخل همین بلوک بگذار.
    تو در تو صدا زدنش امن است (تراکنش بیرونی حفظ می‌شود)."""
    c = conn()
    if getattr(_local, 'depth', 0):
        yield c
        return
    with _write_lock:
        _local.depth = 1
        try:
            c.execute('BEGIN IMMEDIATE')
        except sqlite3.OperationalError:
            pass
        try:
            yield c
        except BaseException:
            try:
                c.execute('ROLLBACK')
            except Exception:
                pass
            raise
        else:
            try:
                c.execute('COMMIT')
            except Exception:
                pass
        finally:
            _local.depth = 0


def rows(sql, args=()):
    return conn().execute(sql, args).fetchall()


def one(sql, args=()):
    return conn().execute(sql, args).fetchone()


def scalar(sql, args=(), default=None):
    r = one(sql, args)
    if not r or r[0] is None:
        return default
    return r[0]
