from flask import Flask, render_template, request, redirect, url_for
from flask_migrate import Migrate
from models import db, Saldo, Produkt, Operacja
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///magazyn.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JSON_AS_ASCII'] = False

db.init_app(app)
migrate = Migrate(app, db)

def get_saldo():
    s = Saldo.query.order_by(Saldo.id.desc()).first()
    return s.wartosc if s else 0.0

@app.route("/")
def index():
    saldo = get_saldo()
    produkty = Produkt.query.all()
    return render_template("index.html", saldo=saldo, magazyn=produkty)

@app.route("/zakup", methods=["POST"])
def zakup():
    nazwa = request.form["nazwa"].strip()
    try:
        cena = float(request.form["cena"])
        ilosc = int(request.form["ilosc"])
    except:
        return redirect(url_for("index"))

    with db.session.begin():
        saldo = get_saldo()
        koszt = cena * ilosc
        if saldo < koszt:
            return redirect(url_for("index"))

        prod = Produkt.query.filter_by(nazwa=nazwa).first()
        if prod:
            prod.ilosc += ilosc
        else:
            prod = Produkt(nazwa=nazwa, cena=cena, ilosc=ilosc)
            db.session.add(prod)

        db.session.add(Saldo(wartosc=saldo - koszt))
        db.session.add(Operacja(typ="zakup", opis=f"Zakup: {ilosc} x {nazwa} po {cena:.2f} zł"))

    return redirect(url_for("index"))

@app.route("/sprzedaz", methods=["POST"])
def sprzedaz():
    nazwa = request.form["nazwa"].strip()
    try:
        ilosc = int(request.form["ilosc"])
    except:
        return redirect(url_for("index"))

    with db.session.begin():
        prod = Produkt.query.filter_by(nazwa=nazwa).first()
        if not prod or prod.ilosc < ilosc:
            return redirect(url_for("index"))

        cena = prod.cena
        przychod = cena * ilosc
        prod.ilosc -= ilosc
        if prod.ilosc == 0:
            db.session.delete(prod)

        db.session.add(Saldo(wartosc=get_saldo() + przychod))
        db.session.add(Operacja(typ="sprzedaz", opis=f"Sprzedaż: {ilosc} x {nazwa} po {cena:.2f} zł"))

    return redirect(url_for("index"))

@app.route("/saldo", methods=["POST"])
def zmiana_salda():
    try:
        wartosc = float(request.form["wartosc"])
    except:
        return redirect(url_for("index"))

    with db.session.begin():
        nowe_saldo = get_saldo() + wartosc
        if nowe_saldo < 0:
            return redirect(url_for("index"))

        db.session.add(Saldo(wartosc=nowe_saldo))
        db.session.add(Operacja(typ="saldo", opis=f"Zmiana salda o {wartosc:+.2f} zł"))

    return redirect(url_for("index"))

@app.route("/historia/")
@app.route("/historia/<int:start>/<int:end>")
def historia(start=None, end=None):
    operacje = Operacja.query.order_by(Operacja.id).all()
    historia = [f"{op.data.strftime('%Y-%m-%d %H:%M:%S')} – {op.opis}" for op in operacje]

    if start is None and end is None:
        return render_template("historia.html", historia=historia, start=0, end=len(historia))

    if start < 0 or end > len(historia) or start > end:
        return render_template("historia.html", historia=historia, start=0, end=len(historia), blad=True)

    return render_template("historia.html", historia=historia[start:end], start=start, end=end)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)