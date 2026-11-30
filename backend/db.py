"""PostgreSQL connection pool + schema management (replaces the old MongoDB/motor layer)."""
import asyncio
import os
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import asyncpg

_pool: asyncpg.Pool | None = None
_pool_loop: asyncio.AbstractEventLoop | None = None

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS users (
    email TEXT PRIMARY KEY,
    password_hash TEXT NOT NULL,
    name TEXT NOT NULL,
    role TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS login_attempts (
    identifier TEXT PRIMARY KEY,
    count INTEGER NOT NULL DEFAULT 0,
    first_at DOUBLE PRECISION,
    locked_until DOUBLE PRECISION
);

CREATE TABLE IF NOT EXISTS projects (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    cat TEXT NOT NULL,
    description TEXT NOT NULL,
    hi TEXT NOT NULL DEFAULT '',
    tech TEXT NOT NULL DEFAULT '[]',
    featured BOOLEAN NOT NULL DEFAULT FALSE,
    sort_order INTEGER NOT NULL DEFAULT 0,
    img TEXT NOT NULL DEFAULT '',
    features TEXT NOT NULL DEFAULT '[]',
    outcome TEXT NOT NULL DEFAULT '',
    gh TEXT NOT NULL DEFAULT '',
    live TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS skills (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    items TEXT NOT NULL DEFAULT '[]',
    sort_order INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS testimonials (
    id TEXT PRIMARY KEY,
    body TEXT NOT NULL,
    name TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT '',
    sort_order INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS enquiries (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    message TEXT NOT NULL,
    created_at TEXT NOT NULL,
    replied_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_enquiries_created_at ON enquiries (created_at DESC);

CREATE TABLE IF NOT EXISTS pageviews (
    id TEXT PRIMARY KEY,
    path TEXT NOT NULL,
    sid TEXT NOT NULL,
    ref TEXT NOT NULL DEFAULT '',
    ua TEXT NOT NULL DEFAULT '',
    at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_pageviews_at ON pageviews (at);

CREATE TABLE IF NOT EXISTS rate_hits (
    id BIGSERIAL PRIMARY KEY,
    ip TEXT NOT NULL,
    at DOUBLE PRECISION NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_rate_hits_ip_at ON rate_hits (ip, at);

CREATE TABLE IF NOT EXISTS files (
    id TEXT PRIMARY KEY,
    filename TEXT,
    content_type TEXT NOT NULL,
    data BYTEA NOT NULL,
    created_at TEXT NOT NULL
);

-- One row per one-time content seed (e.g. a showcase project), so it is applied once
-- per database and an admin can still edit/delete the result without it coming back.
CREATE TABLE IF NOT EXISTS seed_markers (
    key TEXT PRIMARY KEY,
    applied_at TEXT NOT NULL
);

-- Safe to re-run: adds columns introduced after a table already existed.
ALTER TABLE pageviews ADD COLUMN IF NOT EXISTS ua TEXT NOT NULL DEFAULT '';
ALTER TABLE rate_hits ADD COLUMN IF NOT EXISTS kind TEXT NOT NULL DEFAULT 'contact';
CREATE INDEX IF NOT EXISTS idx_rate_hits_kind_ip_at ON rate_hits (kind, ip, at);
"""


ON_SERVERLESS = bool(os.environ.get("VERCEL"))

# libpq-only URL options that asyncpg would otherwise forward to the server as settings
# (and the server rejects). Neon's connection strings include channel_binding.
_LIBPQ_ONLY_PARAMS = {"channel_binding", "gssencmode", "target_session_attrs", "connect_timeout"}


def _database_url() -> str | None:
    """A single connection URL, as hosted Postgres providers (Neon, Supabase, Vercel's
    Postgres integrations) hand out. Takes precedence over the POSTGRES_* variables."""
    url = os.environ.get("DATABASE_URL") or os.environ.get("POSTGRES_URL")
    if not url:
        return None
    parts = urlsplit(url)
    query = [(k, v) for k, v in parse_qsl(parts.query) if k not in _LIBPQ_ONLY_PARAMS]
    return urlunsplit(parts._replace(query=urlencode(query)))


def _connect_kwargs() -> dict:
    url = _database_url()
    if url:
        kwargs = {"dsn": url}
        # PgBouncer in transaction mode (Neon "-pooler" hosts, Supabase port 6543) can't
        # keep asyncpg's named prepared statements, so turn its statement cache off.
        host = urlsplit(url).hostname or ""
        if "pooler" in host or urlsplit(url).port == 6543:
            kwargs["statement_cache_size"] = 0
        return kwargs
    return dict(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        database=os.environ["POSTGRES_DB"],
    )


async def init_pool() -> asyncpg.Pool:
    global _pool, _pool_loop
    # Serverless instances are many and short-lived: keep each one's share of DB
    # connections small so a traffic spike doesn't exhaust the database's limit.
    default_max = "3" if ON_SERVERLESS else "10"
    _pool = await asyncpg.create_pool(
        **_connect_kwargs(),
        min_size=0 if ON_SERVERLESS else 1,
        max_size=int(os.environ.get("POSTGRES_POOL_MAX", default_max)),
    )
    _pool_loop = asyncio.get_running_loop()
    return _pool


async def ensure_pool() -> asyncpg.Pool:
    """Return a pool usable from the running event loop, creating it if needed.

    An asyncpg pool is tied to the loop it was created on; a serverless runtime may
    serve a later request on a fresh loop, so a stale pool is dropped and rebuilt."""
    global _pool
    if _pool is not None and _pool_loop is asyncio.get_running_loop():
        return _pool
    if _pool is not None:
        try:
            _pool.terminate()
        except Exception:
            # Its loop may already be closed; the sockets died with it, so just drop it.
            pass
        _pool = None
    return await init_pool()


async def init_schema() -> None:
    assert _pool is not None
    await _pool.execute(SCHEMA_SQL)


async def close_pool() -> None:
    global _pool, _pool_loop
    if _pool is not None:
        await _pool.close()
        _pool = None
        _pool_loop = None


def get_pool() -> asyncpg.Pool:
    if _pool is None:
        raise RuntimeError("DB pool not initialized — did startup run?")
    return _pool
