import logging
import ssl

import pymysql
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import (
    DATABASE_URL,
    DB_MAX_OVERFLOW,
    DB_POOL_SIZE,
    DB_POOL_TIMEOUT,
    MYSQL_DATABASE,
    MYSQL_HOST,
    MYSQL_PASSWORD,
    MYSQL_PORT,
    MYSQL_SSL,
    MYSQL_SSL_CA,
    MYSQL_USER,
)

_logger = logging.getLogger("smartlearn")


def _build_mysql_ssl_context():
    if not MYSQL_SSL:
        return None
    if MYSQL_SSL_CA:
        return ssl.create_default_context(cafile=MYSQL_SSL_CA)
    ctx = ssl.create_default_context()
    # Hỗ trợ các dịch vụ MySQL cloud miễn phí (TiDB Cloud / Aiven) dùng CA công cộng chuẩn
    return ctx


is_sqlite = DATABASE_URL.startswith("sqlite")
connect_args: dict = {"check_same_thread": False} if is_sqlite else {}
if not is_sqlite and DATABASE_URL.startswith("mysql"):
    ssl_ctx = _build_mysql_ssl_context()
    if ssl_ctx is not None:
        connect_args["ssl"] = ssl_ctx

engine_kwargs = {
    "connect_args": connect_args,
    "pool_pre_ping": True,
    "pool_recycle": 3600,
}
if not is_sqlite:
    engine_kwargs.update(
        {
            "pool_size": DB_POOL_SIZE,
            "max_overflow": DB_MAX_OVERFLOW,
            "pool_timeout": DB_POOL_TIMEOUT,
        }
    )

engine = create_engine(DATABASE_URL, **engine_kwargs)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def ensure_mysql_database_exists() -> None:
    """Create the target MySQL database (utf8mb4) if DATABASE_URL uses MySQL."""
    if not DATABASE_URL.startswith("mysql"):
        return
    conn_kwargs: dict = {
        "host": MYSQL_HOST,
        "port": MYSQL_PORT,
        "user": MYSQL_USER,
        "password": MYSQL_PASSWORD,
        "charset": "utf8mb4",
        "connect_timeout": 10,
        "autocommit": True,
    }
    ssl_ctx = _build_mysql_ssl_context()
    if ssl_ctx is not None:
        conn_kwargs["ssl"] = ssl_ctx

    try:
        conn = pymysql.connect(**conn_kwargs)
    except Exception:
        # Trên các gói Cloud MySQL (Aiven/TiDB), database thường đã tạo sẵn và có thể yêu cầu kết nối thẳng vào DB
        _logger.warning("Không thể kết nối mức server để kiểm tra CREATE DATABASE; tiếp tục dùng CSDL sẵn có.")
        return
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{MYSQL_DATABASE}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
            )
    except Exception:
        _logger.warning("Bỏ qua CREATE DATABASE (CSDL cloud có thể đã tồn tại sẵn hoặc giới hạn quyền tạo DB).")
    finally:
        conn.close()


def ensure_schema_columns(target_engine=None) -> None:
    """Bổ sung an toàn các cột mới cho CSDL đã khởi tạo trước đó (idempotent cho cả MySQL & SQLite)."""
    eng = target_engine or engine
    try:
        insp = inspect(eng)
        if not insp.has_table("topics"):
            return
        topic_cols = {col["name"] for col in insp.get_columns("topics")}
        if "is_optional" not in topic_cols:
            with eng.begin() as conn:
                conn.execute(text("ALTER TABLE topics ADD COLUMN is_optional BOOLEAN NOT NULL DEFAULT 0"))
    except Exception as exc:
        _logger.warning("Không thể tự động bổ sung cột schema mới: %s", exc)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
