from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

import mysql.connector
from mysql.connector.connection import MySQLConnection

from app.core.config import load_chatbi_database_settings, settings


CHATBI_QUERY_TIMEOUT_MS = 5000


@contextmanager
def mysql_connection() -> Iterator[MySQLConnection]:
    connection = mysql.connector.connect(
        host=settings.mysql_host,
        port=settings.mysql_port,
        database=settings.mysql_database,
        user=settings.mysql_user,
        password=settings.mysql_password,
        connection_timeout=5,
        autocommit=True,
    )
    try:
        yield connection
    finally:
        connection.close()


def check_database_connection() -> bool:
    with mysql_connection() as connection:
        cursor = connection.cursor()
        try:
            cursor.execute("SELECT 1")
            row = cursor.fetchone()
            return row == (1,)
        finally:
            cursor.close()


@contextmanager
def chatbi_mysql_connection() -> Iterator[MySQLConnection]:
    chatbi_settings = load_chatbi_database_settings()
    connection = mysql.connector.connect(
        host=chatbi_settings.host,
        port=chatbi_settings.port,
        database=chatbi_settings.database,
        user=chatbi_settings.user,
        password=chatbi_settings.password,
        connection_timeout=5,
        autocommit=True,
    )
    try:
        cursor = connection.cursor()
        try:
            cursor.execute(
                "SET SESSION MAX_EXECUTION_TIME = %s",
                (CHATBI_QUERY_TIMEOUT_MS,),
            )
        finally:
            cursor.close()
        yield connection
    finally:
        connection.close()
