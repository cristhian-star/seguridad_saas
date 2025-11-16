from flask import Flask, render_template

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/vigiladores")
def vista_vigiladores():
    return render_template("vigiladores.html")

@app.route("/servicios")
def vista_servicios():
    return render_template("servicios.html")

@app.route("/pagos")
def vista_pagos():
    return render_template("pagos.html")

if __name__ == "__main__":
    app.run(debug=True)
