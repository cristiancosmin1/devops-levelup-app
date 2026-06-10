from flask import Flask, render_template, request, redirect
import os
import time
import psycopg2

app = Flask(__name__)


def get_connection():
    retries = 30

    while retries > 0:
        try:
            return psycopg2.connect(
                host=os.environ["DB_HOST"],
                port=os.environ["DB_PORT"],
                database=os.environ["DB_NAME"],
                user=os.environ["DB_USER"],
                password=os.environ["DB_PASSWORD"]
            )
        except psycopg2.OperationalError:
            print("Waiting for PostgreSQL...")
            retries -= 1
            time.sleep(2)

    raise Exception("Could not connect to PostgreSQL")

def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id SERIAL PRIMARY KEY,
            name VARCHAR(255) NOT NULL
        );
    """)

    conn.commit()
    cur.close()
    conn.close()


@app.route("/")
def index():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT id, name FROM items ORDER BY id DESC")
    items = cur.fetchall()

    cur.close()
    conn.close()

    return render_template("index.html", items=items)


@app.route("/add", methods=["POST"])
def add_item():
    item = request.form["name"]

    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO items (name) VALUES (%s)",
        (item,)
    )

    conn.commit()

    cur.close()
    conn.close()

    return redirect("/")


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
