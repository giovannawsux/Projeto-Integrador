from app import db

class Modulo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False, unique=True)

class Artigo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(180), nullable=False)
    conteudo = db.Column(db.Text, nullable=False)
    status = db.Column(db.Enum('rascunho', 'publicado'), nullable=False, default='rascunho')
    professor_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    modulo_id = db.Column(db.Integer, db.ForeignKey('modulo.id'), nullable=True)
    professor = db.relationship('Usuario')
    modulo = db.relationship('Modulo')
