"""
Demo Flask tətbiqi (DevSecOps pipeline testi üçün).
DİQQƏT: Bu kodda zəiflikləri QƏSDƏN qoymuşuq ki, SAST/DAST alətləri tapıntı versin.
Heç vaxt real mühitdə istifadə etmə.
"""
import sqlite3
import subprocess

from flask import Flask, request, render_template_string

app = Flask(__name__)

# Yaddaşda sadə verilənlər bazası
db = sqlite3.connect(":memory:", check_same_thread=False)
db.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, role TEXT)")
db.execute("INSERT INTO users (name, role) VALUES ('alice', 'admin'), ('bob', 'user')")
db.commit()


@app.route("/")
def index():
    return (
        "<h1>DevSecOps Demo</h1>"
        "<ul>"
        "<li><a href='/user?name=alice'>/user?name=alice</a></li>"
        "<li><a href='/hello?name=World'>/hello?name=World</a></li>"
        "<li><a href='/ping?host=127.0.0.1'>/ping?host=127.0.0.1</a></li>"
        "</ul>"
    )


# Zəiflik 1: SQL Injection (string birləşdirmə)
@app.route("/user")
def user():
    name = request.args.get("name", "")
    query = "SELECT id, name, role FROM users WHERE name = '" + name + "'"
    rows = db.execute(query).fetchall()
    return {"result": rows}


# Zəiflik 2: Reflected XSS / Template Injection
@app.route("/hello")
def hello():
    name = request.args.get("name", "World")
    return render_template_string("<h2>Hello " + name + "</h2>")


# Zəiflik 3: Command Injection
@app.route("/ping")
def ping():
    host = request.args.get("host", "127.0.0.1")
    out = subprocess.run("ping -c 1 " + host, shell=True, capture_output=True, text=True)
    return "<pre>" + out.stdout + "</pre>"


if __name__ == "__main__":
    # Zəiflik 4: debug=True və bütün interfeyslərdə dinləmə
    app.run(host="0.0.0.0", port=5000, debug=True)
