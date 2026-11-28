from app import db

class Turma(db.Model):

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(80), nullable=False)
    ano_letivo = db.Column(db.SmallInteger, nullable=False)
    
    aluno_id = db.Column(
        db.Integer,
        db.ForeignKey("usuario.id"),
        nullable=False
    )

    aluno = db.relationship("Usuario")