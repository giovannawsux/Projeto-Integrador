
from app import db

class Resposta(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    tentativa_id = db.Column(
        db.Integer,
        db.ForeignKey("tentativa.id"),
        nullable=False
    )

    questao_id = db.Column(
        db.Integer,
        db.ForeignKey("questao.id"),
        nullable=False
    )

    alternativa_id = db.Column(
        db.Integer,
        db.ForeignKey("alternativa.id"),
        nullable=False
    )

    correta = db.Column(
        db.Boolean,
        nullable=False
    )

    respondida_em = db.Column(
        db.DateTime,
        server_default=db.func.now()
    )

    __table_args__ = (
        db.UniqueConstraint(
            "tentativa_id", "questao_id"
        ),
    )
