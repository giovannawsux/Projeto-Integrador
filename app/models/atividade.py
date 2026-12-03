from app import db
from enum import Enum

class StatusAtividade(Enum):
    RASCUNHO = "rascunho"
    PUBLICADA = "publicada"
    ENCERRADA = "encerrada"

class Atividade(db.Model):

    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(150), nullable=False)
    descricao = db.Column(db.Text)

    status = db.Column(
        db.Enum(StatusAtividade),
        default=StatusAtividade.RASCUNHO,
        nullable=False
    )

    professor_id = db.Column(
        db.Integer,
        db.ForeignKey("usuario.id"),
        nullable=False
    )

    turma_id = db.Column(
        db.Integer,
        db.ForeignKey("turma.id"),
        nullable=False
    )

    professor = db.relationship("Usuario")
    turma = db.relationship("Turma")

    questoes = db.relationship(
        "Questao",
        backref="atividade",
        cascade="all, delete-orphan",
        order_by="Questao.ordem"
    )