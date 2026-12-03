from app import db
from flask_login import UserMixin
from enum import Enum

class Tipo(Enum):
    ALUNO = "aluno"
    PROFESSOR = "professor"


class Usuario(db.Model, UserMixin):

    id = db.Column(db.Integer, primary_key=True)
    matricula = db.Column(db.String(120), nullable=False)
    username = db.Column(db.String(64), index=True, unique=True, nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    tipo = db.Column(db.Enum(Tipo), nullable=False)
    password_hash = db.Column(db.String(256), nullable=True)
    