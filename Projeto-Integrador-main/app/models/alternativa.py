from app import db

class Alternativa(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    questao_id = db.Column(
        db.Integer,
        db.ForeignKey("questao.id"),
        nullable=False
    )

    texto = db.Column(db.Text, nullable=False)
    correta = db.Column(db.Boolean, default=False)
    ordem = db.Column(db.Integer, nullable=False)