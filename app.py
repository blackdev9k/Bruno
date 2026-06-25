from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import date
import unicodedata

app = Flask(__name__)
app.secret_key = "segredo123"

DB = "clientes.db"


# ================= BANCO =================
def conn():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c


def norm(t):
    t = t.lower().strip()
    return ''.join(
        c for c in unicodedata.normalize("NFD", t)
        if unicodedata.category(c) != "Mn"
    )


def criar():
    c = conn()
    cur = c.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS servicos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cliente TEXT,
        servico TEXT,
        valor REAL,
        data TEXT
    )
    """)

    c.commit()
    c.close()

criar()


# ================= LOGIN =================
@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        user = request.form["user"]
        senha = request.form["senha"]

        if user == "admin" and senha == "123":
            session["logado"] = True
            return redirect("/dashboard")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ================= DASHBOARD =================
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():

    if not session.get("logado"):
        return redirect("/")

    c = conn()
    cur = c.cursor()

    alerta = None

    # SALVAR
    if request.method == "POST":

        cliente = request.form["cliente"]
        servico = request.form["servico"]
        valor = float(request.form["valor"].replace(",", "."))

        cur.execute("SELECT COUNT(*) FROM servicos WHERE servico=?", (servico,))
        existe = cur.fetchone()[0]

        if existe > 0:
            alerta = "⚠ Serviço já cadastrado!"
        else:
            cur.execute("""
                INSERT INTO servicos(cliente, servico, valor, data)
                VALUES (?,?,?,?)
            """, (cliente, servico, valor, date.today().strftime("%Y-%m-%d")))

            c.commit()

    # ================= BUSCA =================
    busca = request.args.get("busca", "")

    if busca:
        cur.execute("""
            SELECT * FROM servicos
            WHERE cliente LIKE ?
            OR servico LIKE ?
            ORDER BY id DESC
        """, (f"%{busca}%", f"%{busca}%"))
    else:
        cur.execute("SELECT * FROM servicos ORDER BY id DESC")

    dados = cur.fetchall()\

    total = sum([d["valor"] for d in dados]) if dados else 0

    c.close()

    return render_template(
        "dashboard.html",
        dados=dados,
        total=total,
        alerta=alerta
    )

    # LISTA
    cur.execute("SELECT * FROM servicos ORDER BY id DESC")
    dados = cur.fetchall()

    total = sum([d["valor"] for d in dados]) if dados else 0

    c.close()

    return render_template(
        "dashboard.html",
        dados=dados,
        total=total,
        alerta=alerta
    )



@app.route("/delete/<int:id>")
def delete(id):

    if not session.get("logado"):
        return redirect("/")

    c = conn()
    cur = c.cursor()

    cur.execute("DELETE FROM servicos WHERE id=?", (id,))
    c.commit()
    c.close()

    return redirect("/dashboard")


if __name__ == "__main__":
    app.run(debug=True)