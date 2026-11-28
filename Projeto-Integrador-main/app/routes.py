from app import app
from app.models import Atividade
from flask import current_app, render_template, redirect, flash, request, url_for, session
from app.services.AuthenticationService import AuthenticationService
from app.services.SuapAuthenticationService import SuapAuthenticationService
from flask_login import login_required, current_user
from secrets import token_urlsafe
from hmac import compare_digest
from urllib.parse import urljoin


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login')
def login():
    return render_template("login.html")

@app.route("/professor")
@login_required
def professor():

    if current_user.tipo != "professor":
        return "Acesso não autorizado", 403

    atividades = Atividade.query.filter.by(professor_id=current_user.id).all()
    
    return render_template("professor.html", atividades=atividades)

@app.route('/aluno')
@login_required
def aluno():
    access_token = session.get('suap_access_token')
    dados = SuapAuthenticationService.eu(access_token)
    nome = dados.get('nome_usual')
    return render_template('aluno.html', nome_aluno=nome)

@app.route('/sNarrativa')
def sNarrativa():
    return render_template('sNarrativa.html')

@app.route('/sDescritiva')
def sDescritiva():
    return render_template('sDescritiva.html')

@app.route('/atividades')
def atividades():
    return render_template('atividades.html')

@app.route('/sobre')
def sobre():
    return render_template('sobre.html')

#rotas relacionadas ao usuario e uso do AP do suap:
@app.route('/logout')
def logout():
    AuthenticationService.logout()
    session.clear()
    return redirect(url_for('index'))

@app.route('/login-suap')
def login_suap():
    state = token_urlsafe(32)
    redirect_uri = request.host_url.rstrip('/') + url_for('suap_callback')
    session['suap_oauth_state'] = state
    session['suap_redirect_uri'] = redirect_uri
    return redirect(SuapAuthenticationService.authorization_url(state, redirect_uri))


@app.route('/suap/callback')
def suap_callback():
    if request.args.get('error'):
        flash('Autenticação no SUAP cancelada.', 'error')
        return redirect(url_for('login'))

    state = session.pop('suap_oauth_state', None)
    if not state or not compare_digest(state, request.args.get('state', '')):
        flash('Callback do SUAP inválido.', 'error')
        return redirect(url_for('login'))

    code = request.args.get('code')
    if not code:
        flash('Código de autorização do SUAP não recebido.', 'error')
        return redirect(url_for('login'))

    redirect_uri = session.pop('suap_redirect_uri', None)
    if not redirect_uri:
        flash('URL de callback do SUAP não encontrada.', 'error')
        return redirect(url_for('login'))

    tokens = SuapAuthenticationService.exchange_code(code, redirect_uri)
    if not tokens:
        flash('Não foi possível obter o token do SUAP.', 'error')
        return redirect(url_for('login'))

    session['suap_access_token'] = tokens['access_token']
    return redirect(url_for('suap_eu'))


@app.route('/suap/eu')
def suap_eu():
    access_token = session.get('suap_access_token')
    if not access_token:
        return redirect(url_for('login_suap'))
    dados = SuapAuthenticationService.eu(access_token)
    if dados is None:
        session.pop('suap_access_token', None)
        flash('Não foi possível consultar os dados do SUAP.', 'error')
        return redirect(url_for('login_suap'))
    AuthenticationService.login_suap(dados)
    foto = dados.get('url_foto_75x100') or dados.get('url_foto') or dados.get('foto')
    foto_url = urljoin(current_app.config['SUAP_URL'] + '/', foto) if foto else None
    #return render_template('suap_eu.html', title='Perfil SUAP', dados=dados, foto_url=foto_url)
    print(dados)

    if dados.get('tipo_vinculo') == 'Aluno':
        return redirect(url_for('aluno'))

    elif "Servidor" in dados.get('tipo_vinculo'):
        if "Portuguesa" in dados.get('vinculo').get('disciplina_ingresso'):
            print('Deu certo')
            return redirect(url_for('professor'))
        else:
            return redirect(url_for('login_suap'))

