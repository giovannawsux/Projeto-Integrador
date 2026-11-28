
from app import db

class Tentativa(db.Model):
    
    id = db.Column(db.Integer, primary_key=True)

    aluno_id = db.Column(
        db.Integer,
        db.ForeignKey("usuario.id"),
        nullable=False
    )

    atividade_id = db.Column(
        db.Integer,
        db.ForeignKey("atividade.id"),
        nullable=False
    )

    numero_tentativa = db.Column(
        db.Integer,
        default=1,
        nullable=False
    )

    pontuacao = db.Column(db.Numeric(5, 2))

    iniciada_em = db.Column(
        db.DateTime,
        server_default=db.func.now()
    )

    finalizada_em = db.Column(db.DateTime)
