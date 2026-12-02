from app import db

class Questao(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    atividade_id = db.Column(
        db.Integer,
        db.ForeignKey("atividade.id"),
        nullable=False
    )

    enunciado = db.Column(db.Text, nullable=False)
    ordem = db.Column(db.Integer, nullable=False)

    alternativas = db.relationship(
        "Alternativa",
        backref="questao",
        cascade="all, delete-orphan",
        order_by="Alternativa.ordem"
    )