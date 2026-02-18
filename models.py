from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Saldo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    wartosc = db.Column(db.Float, nullable=False, default=0.0)
    data = db.Column(db.DateTime, default=datetime.utcnow)

class Produkt(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nazwa = db.Column(db.String(100), unique=True, nullable=False)
    cena = db.Column(db.Float, nullable=False)
    ilosc = db.Column(db.Integer, default=0)

class Operacja(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    typ = db.Column(db.String(50), nullable=False)
    opis = db.Column(db.Text, nullable=False)
    data = db.Column(db.DateTime, default=datetime.utcnow)