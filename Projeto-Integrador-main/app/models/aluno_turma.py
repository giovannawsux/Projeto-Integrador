from app import db

class AlunoTurma(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    aluno_id = db.Column(
        db.Integer,
        db.ForeignKey("usuario.id"),
        nullable=False
    )

    turma_id = db.Column(
        db.Integer,
        db.ForeignKey("turma.id"),
        nullable=False
    )

    __table_args__ = (
        db.UniqueConstraint(
            "aluno_id", "turma_id"
        ),
    )
