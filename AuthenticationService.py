from app.models.usuario import Usuario, Tipo
from app import db
from flask_login import login_user, logout_user

class AuthenticationService():
    def login(form):
        print(f"O usuario {form.username.data} fez o login, lembrar={form.remember_me.data}")
        return True

    def logout():
        return logout_user()


    def login_suap(dados):
        username = str(dados.get('username') or dados.get('matricula') or dados.get('email'))
        matricula = str(dados.get('matricula'))
        email = dados.get('email') or f'{username}@suap.local'
        vinculo = str(dados.get('tipo_vinculo') or '').lower()
        tipo = Tipo.PROFESSOR if 'servidor' in vinculo or 'professor' in vinculo else Tipo.ALUNO

        user = Usuario.query.filter(
            (Usuario.username == username) | (Usuario.email == email)
        ).first()

        if not user:
            user = Usuario(
                username=username, 
                email=email, 
                matricula=matricula, 
                tipo=tipo
            )
            db.session.add(user)
            db.session.commit()

        login_user(user)
        return user

    # olhar estrutura json pra ver onde identifica quem é aluno ou servidor
