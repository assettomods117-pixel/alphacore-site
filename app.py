from flask import Flask, request, jsonify, render_template
import sqlite3
import time
import random
import string

app = Flask(__name__)
DB = "codes.db"
COOLDOWN = 7 * 24 * 60 * 60  # 7 dias

def db():
    return sqlite3.connect(DB)

def init_db():
    con = db()
    cur = con.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS codes (
        player TEXT PRIMARY KEY,
        code TEXT,
        last_time INTEGER
    )
    """)
    con.commit()
    con.close()

def gen_code():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/roll")
def roll():
    player = request.args.get("player")
    if not player:
        return "NO_PLAYER"

    con = db()
    cur = con.cursor()
    cur.execute("SELECT last_time FROM codes WHERE player=?", (player,))
    row = cur.fetchone()

    now = int(time.time())
    if row and now - row[0] < COOLDOWN:
        return "COOLDOWN"

    code = gen_code()
    cur.execute("REPLACE INTO codes VALUES (?,?,?)", (player, code, now))
    con.commit()
    con.close()
    return code

@app.route("/redeem")
def redeem():
    player = request.args.get("player")
    code = request.args.get("code")
    token = request.args.get("token")

    if token != "CHANGE_ME":
        return "INVALID"

    con = db()
    cur = con.cursor()
    cur.execute("SELECT code FROM codes WHERE player=?", (player,))
    row = cur.fetchone()

    if not row or row[0] != code:
        return "INVALID"

    cur.execute("DELETE FROM codes WHERE player=?", (player,))
    con.commit()
    con.close()
    return "OK"

if __name__ == "__main__":
    init_db()
    app.run()
