import os
import time
import re

from flask import Flask, jsonify, request
import pymysql
from pymysql.cursors import DictCursor

app = Flask(__name__)

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "database"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "monoline"),
    "password": os.getenv("DB_PASSWORD", "monoline_dev_password"),
    "database": os.getenv("DB_NAME", "monoline"),
    "cursorclass": DictCursor,
    "connect_timeout": 5,
    "read_timeout": 5,
    "write_timeout": 5,
    "charset": "utf8mb4",
    "autocommit": True,
}


def get_connection():
    last_error = None

    for _ in range(10):
        try:
            return pymysql.connect(**DB_CONFIG)
        except pymysql.MySQLError as exc:
            last_error = exc
            time.sleep(2)

    raise last_error


def init_db():
    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS contact_messages (
                    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    email VARCHAR(254) NOT NULL,
                    subject VARCHAR(150) NOT NULL,
                    message TEXT NOT NULL,
                    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS subscribers (
                    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
                    email VARCHAR(254) NOT NULL UNIQUE,
                    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)

    finally:
        connection.close()


def clean_text(value, field, max_length):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} is required.")

    value = value.strip()

    if len(value) > max_length:
        raise ValueError(
            f"{field} must be {max_length} characters or fewer."
        )

    return value


def valid_email(value):
    value = clean_text(value, "Email", 254)

    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value):
        raise ValueError("Please enter a valid email address.")

    return value.lower()


@app.get("/api/health")
def health():
    try:
        connection = get_connection()
        connection.close()

        return jsonify(
            status="ok",
            database="connected"
        ), 200

    except Exception:
        return jsonify(
            status="error",
            database="unavailable"
        ), 503


@app.post("/api/contact")
def create_contact():
    data = request.get_json(silent=True) or {}

    try:
        name = clean_text(data.get("name"), "Name", 100)
        email = valid_email(data.get("email"))
        subject = clean_text(data.get("subject"), "Subject", 150)
        message = clean_text(data.get("message"), "Message", 5000)

        connection = get_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO contact_messages
                    (name, email, subject, message)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (name, email, subject, message)
                )

                message_id = cursor.lastrowid

        finally:
            connection.close()

        return jsonify(
            message="Message saved successfully.",
            id=message_id
        ), 201

    except ValueError as exc:
        return jsonify(error=str(exc)), 400

    except Exception:
        app.logger.exception("Could not save contact message")

        return jsonify(
            error="Server could not save your message."
        ), 500


@app.post("/api/subscribe")
def subscribe():
    data = request.get_json(silent=True) or {}

    try:
        email = valid_email(data.get("email"))

        connection = get_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO subscribers (email)
                    VALUES (%s)
                    ON DUPLICATE KEY UPDATE email = VALUES(email)
                    """,
                    (email,)
                )

        finally:
            connection.close()

        return jsonify(
            message="Subscription saved successfully."
        ), 201

    except ValueError as exc:
        return jsonify(error=str(exc)), 400

    except Exception:
        app.logger.exception("Could not save subscription")

        return jsonify(
            error="Server could not save your subscription."
        ), 500


                                                
init_db()