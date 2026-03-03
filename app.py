from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
import json
import os
import uuid

app = Flask(__name__)
app.secret_key = "chave-super-secreta"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ARQUIVO_JSON = os.path.join(BASE_DIR, "usuarios.json")



def carregar_usuarios():
    if not os.path.exists(ARQUIVO_JSON):
        return []

    try:
        with open(ARQUIVO_JSON, "r", encoding="utf-8") as arquivo:
            return json.load(arquivo)
    except:
        return []


def salvar_usuarios(usuarios):
    try:
        with open(ARQUIVO_JSON, "w", encoding="utf-8") as arquivo:
            json.dump(usuarios, arquivo, indent=4)
        return True
    except:
        return False



@app.route("/")
def index():
    return render_template("homen.html")


@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":

        nome = request.form.get("nome")
        cpf = request.form.get("cpf")
        email = request.form.get("email")
        idade = request.form.get("idade")
        senha = request.form.get("senha")

        if not idade or int(idade) < 18:
            flash("Usuário deve ser maior de idade.", "erro")
            return redirect(url_for("cadastro"))

        usuarios = carregar_usuarios()

        if any(u.get("cpf") == cpf for u in usuarios):
            flash("CPF já cadastrado no sistema.", "erro")
            return redirect(url_for("cadastro"))

        novo_usuario = {
            "id": str(uuid.uuid4()),
            "nome": nome,
            "cpf": cpf,
            "email": email,
            "idade": idade,
            "senha": generate_password_hash(senha)
        }

        usuarios.append(novo_usuario)

        if salvar_usuarios(usuarios):
            flash("Usuário cadastrado com sucesso.", "sucesso")
            return redirect(url_for("login"))
        else:
            flash("Erro ao salvar usuário.", "erro")
            return redirect(url_for("cadastro"))

    return render_template("cadastro-usuario.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":

        cpf = request.form.get("cpf")
        senha_digitada = request.form.get("senha")

        usuarios = carregar_usuarios()

        for usuario in usuarios:
            if usuario["cpf"] == cpf and check_password_hash(usuario["senha"], senha_digitada):
                session["usuario"] = usuario["nome"]
                session["usuario_id"] = usuario["id"]
                flash("Login realizado com sucesso.", "sucesso")
                return redirect(url_for("usuario"))

        flash("CPF ou senha incorretos.", "erro")
        return redirect(url_for("login"))

    return render_template("login.html")



@app.route("/usuario")
def usuario():
    if "usuario" not in session:
        flash("Faça login primeiro.", "erro")
        return redirect(url_for("login"))

    usuarios = carregar_usuarios()
    total_usuarios = len(usuarios)

    return render_template(
        "usuario.html",
        usuarios=usuarios,
        total_usuarios=total_usuarios,
        nome_logado=session["usuario"]
    )



@app.route("/excluir/<id>")
def excluir_usuario(id):
    if "usuario" not in session:
        return redirect(url_for("login"))

    usuarios = carregar_usuarios()
    usuarios = [u for u in usuarios if u["id"] != id]
    salvar_usuarios(usuarios)

    flash("Usuário excluído com sucesso.", "sucesso")
    return redirect(url_for("usuario"))


@app.route("/usuario/json")
def usuarios_json():
    return jsonify(carregar_usuarios())


@app.route("/logout")
def logout():
    session.clear()
    flash("Logout realizado com sucesso.", "sucesso")
    return redirect(url_for("login"))




if __name__ == "__main__":
    app.run(debug=True)