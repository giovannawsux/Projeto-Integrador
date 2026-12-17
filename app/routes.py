from app import app
from app import db, csrf
from app.models import Atividade, Questao, Alternativa, Tentativa, Resposta, Artigo, Modulo, Usuario
from app.models.atividade import StatusAtividade
from app.models.artigo import Status
from app.models.usuario import Usuario, Tipo
from flask import current_app, render_template, redirect, flash, request, url_for, session, abort
from app.services.AuthenticationService import AuthenticationService
from app.services.SuapAuthenticationService import SuapAuthenticationService
from flask_login import login_required, current_user, login_user
from secrets import token_urlsafe
from hmac import compare_digest
from urllib.parse import urljoin



@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login')
def login():
    return render_template("login.html")

@app.route('/teste-professor')
@login_required
def teste_professor():
    """Acesso temporário de demonstração, disponível somente em desenvolvimento."""
    if not current_app.debug or not current_app.config.get('ENABLE_DEV_PROFESSOR_PREVIEW', False):
        return "Modo de teste indisponível. Ative-o somente no ambiente local de desenvolvimento.", 403
    if current_user.tipo == Tipo.PROFESSOR:
        return redirect(url_for('professor'))

    session['dev_preview_original_user_id'] = current_user.id
    session['dev_preview_active'] = True
    username = f"preview-professor-{current_user.id}"
    email = f"{username}@entrelinhas.local"
    demo = Usuario.query.filter_by(username=username).first()
    if not demo:
        demo = Usuario(username=username, email=email,
                       matricula=f"PREVIEW-{current_user.id}", tipo=Tipo.PROFESSOR)
        db.session.add(demo)
        db.session.commit()
    login_user(demo)
    return redirect(url_for('professor'))


@app.route('/encerrar-teste-professor')
@login_required
def encerrar_teste_professor():
    if not session.get('dev_preview_active'):
        return redirect(url_for('aluno'))
    original_id = session.pop('dev_preview_original_user_id', None)
    session.pop('dev_preview_active', None)
    aluno_original = db.session.get(Usuario, original_id) if original_id else None
    if aluno_original:
        login_user(aluno_original)
        return redirect(url_for('aluno'))
    AuthenticationService.logout()
    session.clear()
    return redirect(url_for('login'))


@app.route("/professor")
@login_required
def professor():
    if current_user.tipo != Tipo.PROFESSOR:
        return redirect(url_for('aluno'))
    from datetime import datetime
    atividades = Atividade.query.filter(Atividade.professor_id == current_user.id, Atividade.titulo != 'Questões sobre descrição e narração').order_by(Atividade.id.desc()).all()
    artigos = Artigo.query.filter_by(professor_id=current_user.id).order_by(Artigo.id.desc()).all()
    modulos = Modulo.query.order_by(Modulo.nome).all()
    dados = session.get('suap_dados', {})
    modo_teste = session.get('dev_preview_active', False)
    nome = 'Professor de teste' if modo_teste else (dados.get('nome_usual') or dados.get('nome') or current_user.username)
    foto = None if modo_teste else (dados.get('url_foto_75x100') or dados.get('url_foto') or dados.get('foto'))
    foto_url = urljoin(current_app.config['SUAP_URL'] + '/', foto) if foto else None
    return render_template('professor.html', atividades=atividades, artigos=artigos,
                           modulos=modulos, nome_professor=nome, foto_url=foto_url,
                           hora=datetime.now().hour, modo_teste=modo_teste)

@app.route('/aluno')
@login_required
def aluno():
    if current_user.tipo != Tipo.ALUNO:
        return abort(403, description="Acesso restrito a alunos.")
    access_token = session.get('suap_access_token')
    dados = SuapAuthenticationService.eu(access_token) if access_token else (session.get('suap_dados') or {})
    nome = dados.get('nome_usual') or current_user.username
    foto = dados.get('url_foto_75x100') or dados.get('url_foto') or dados.get('foto')
    foto_url = urljoin(current_app.config['SUAP_URL'] + '/', foto) if foto else None
    return render_template('aluno.html', nome_aluno=nome, foto_url=foto_url)

@app.route('/sequencias')
@login_required
def sequencias():
    if current_user.tipo != Tipo.ALUNO:
        return abort(403, description="Acesso restrito a alunos.")
    return render_template('sequencias.html', titulo='O que são sequências textuais?', modulo='01')

@app.route('/analise-producoes')
@login_required
def analise_producoes():
    if current_user.tipo != Tipo.ALUNO:
        return abort(403, description="Acesso restrito a alunos.")
    return render_template('analise_producoes.html', titulo='Análise das produções dos alunos', modulo='04')

@app.route('/artigos')
@login_required
def artigos():
    if current_user.tipo != Tipo.ALUNO:
        return abort(403, description="Acesso restrito a alunos.")
    publicados = Artigo.query.filter_by(status=Status.PUBLICADO).order_by(Artigo.id.desc()).all()
    return render_template('artigos.html', artigos=publicados, titulo='Artigos', modulo='06')

@app.route('/sNarrativa')
@login_required
def sNarrativa():
    if current_user.tipo != Tipo.ALUNO:
        return abort(403, description="Acesso restrito a alunos.")
    return render_template('sNarrativa.html')

@app.route('/sDescritiva')
@login_required
def sDescritiva():
    if current_user.tipo != Tipo.ALUNO:
        return abort(403, description="Acesso restrito a alunos.")
    return render_template('sDescritiva.html')

@app.route('/atividades')
@login_required
def atividades():
    if current_user.tipo != Tipo.ALUNO:
        return abort(403, description="Acesso restrito a alunos.")
    publicadas = Atividade.query.filter_by(status=StatusAtividade.PUBLICADA).order_by(Atividade.id.desc()).all()
    historico = {a.id: Tentativa.query.filter_by(atividade_id=a.id, aluno_id=current_user.id).order_by(Tentativa.id.desc()).all() for a in publicadas}
    return render_template('atividades.html', atividades_publicadas=publicadas, historico=historico)

@app.route('/artigo/<int:artigo_id>')
@login_required
def visualizar_artigo(artigo_id):
    if current_user.tipo != Tipo.ALUNO:
        return abort(403, description="Acesso restrito a alunos.")
    artigo = Artigo.query.filter_by(id=artigo_id, status=Status.PUBLICADO).first_or_404()
    return render_template('artigo.html', artigo=artigo)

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
    session['suap_dados'] = dados
    AuthenticationService.login_suap(dados)
    foto = dados.get('url_foto_75x100') or dados.get('url_foto') or dados.get('foto')
    foto_url = urljoin(current_app.config['SUAP_URL'] + '/', foto) if foto else None
    #return render_template('suap_eu.html', title='Perfil SUAP', dados=dados, foto_url=foto_url)
    print(dados)

    if dados.get('tipo_vinculo') == 'Aluno':
        return redirect(url_for('aluno'))

    elif "Servidor" in (dados.get('tipo_vinculo') or ''):
        vinculo = dados.get('vinculo') or {}
        if "Portuguesa" in (vinculo.get('disciplina_ingresso') or ''):
            print('Deu certo')
            return redirect(url_for('professor'))
        else:
            return redirect(url_for('login_suap'))



# APIs da área do professor
from flask import jsonify

def _professor_required():
    return current_user.is_authenticated and current_user.tipo == Tipo.PROFESSOR

@app.route('/api/professor/atividades', methods=['POST'])
@login_required
@csrf.exempt
def salvar_atividade():
    if not _professor_required():
        return jsonify(error='Acesso não autorizado.'), 403

    data = request.get_json(silent=True) or {}
    titulo = (data.get('titulo') or '').strip()
    questoes = data.get('questoes') or []

    if not titulo or not questoes:
        return jsonify(error='Informe o título e ao menos uma questão.'), 400

    if data.get('status') == 'publicada' and any(
        not q.get('enunciado') or
        sum(1 for a in q.get('alternativas', []) if a.get('correta')) != 1
        for q in questoes
    ):
        return jsonify(error='Cada questão precisa de enunciado e exatamente uma alternativa correta.'), 400

    atividade = (
        Atividade.query.filter_by(id=data.get('id'), professor_id=current_user.id).first()
        if data.get('id') else None
    )
    if data.get('id') and not atividade:
        return jsonify(error='Atividade não encontrada.'), 404

    if not atividade:
        atividade = Atividade(titulo=titulo, professor_id=current_user.id)
        db.session.add(atividade)
        db.session.flush()

    atividade.titulo = titulo
    atividade.descricao = data.get('descricao', '')
    atividade.status = (
        StatusAtividade.PUBLICADA
        if data.get('status') == 'publicada'
        else StatusAtividade.RASCUNHO
    )

    existentes = {q.id: q for q in atividade.questoes}
    ids_recebidos = {
        int(q['id']) for q in questoes
        if q.get('id') and str(q.get('id')).isdigit()
    }
    if any(qid not in existentes for qid in ids_recebidos):
        db.session.rollback()
        return jsonify(error='Uma das questões informadas não pertence a esta atividade.'), 400

    # Remove questões que foram retiradas do formulário, preservando a integridade
    # referencial ao apagar primeiro as respostas registradas para elas.
    for qid, questao_existente in list(existentes.items()):
        if qid not in ids_recebidos:
            Resposta.query.filter_by(questao_id=qid).delete(synchronize_session=False)
            db.session.delete(questao_existente)

    for i, qdata in enumerate(questoes, 1):
        qid = int(qdata['id']) if qdata.get('id') and str(qdata.get('id')).isdigit() else None
        questao = existentes.get(qid) if qid else None
        if questao is None:
            questao = Questao(enunciado=qdata.get('enunciado', ''), ordem=i)
            atividade.questoes.append(questao)
            db.session.flush()
        else:
            questao.enunciado = qdata.get('enunciado', '')
            questao.ordem = i

        alternativas_existentes = {a.id: a for a in questao.alternativas}
        alternativas_recebidas = [
            a for a in (qdata.get('alternativas') or [])
            if (a.get('texto') or '').strip()
        ]
        ids_alternativas = {
            int(a['id']) for a in alternativas_recebidas
            if a.get('id') and str(a.get('id')).isdigit()
        }
        if any(aid not in alternativas_existentes for aid in ids_alternativas):
            db.session.rollback()
            return jsonify(error='Uma das alternativas informadas não pertence à questão.'), 400

        for aid, alternativa_existente in list(alternativas_existentes.items()):
            if aid not in ids_alternativas:
                Resposta.query.filter_by(alternativa_id=aid).delete(synchronize_session=False)
                db.session.delete(alternativa_existente)

        for j, adata in enumerate(alternativas_recebidas, 1):
            aid = int(adata['id']) if adata.get('id') and str(adata.get('id')).isdigit() else None
            alternativa = alternativas_existentes.get(aid) if aid else None
            if alternativa is None:
                alternativa = Alternativa(
                    texto=adata['texto'].strip(),
                    correta=bool(adata.get('correta')),
                    ordem=j
                )
                questao.alternativas.append(alternativa)
            else:
                alternativa.texto = adata['texto'].strip()
                alternativa.correta = bool(adata.get('correta'))
                alternativa.ordem = j

    db.session.commit()
    return jsonify(ok=True, id=atividade.id)


@app.route('/api/professor/atividades/<int:atividade_id>', methods=['GET', 'DELETE'])
@login_required
@csrf.exempt
def obter_atividade(atividade_id):
    if not _professor_required():
        return jsonify(error='Acesso não autorizado.'), 403

    a = Atividade.query.filter_by(
        id=atividade_id, professor_id=current_user.id
    ).first_or_404()

    if request.method == 'DELETE':
        # Com NO ACTION nas FKs do Supabase, remover primeiro todas as
        # respostas ligadas às tentativas e às questões desta atividade.
        tentativa_ids = [
            t.id for t in Tentativa.query.filter_by(atividade_id=a.id).all()
        ]
        questao_ids = [q.id for q in a.questoes]

        if tentativa_ids:
            Resposta.query.filter(
                Resposta.tentativa_id.in_(tentativa_ids)
            ).delete(synchronize_session=False)

        if questao_ids:
            Resposta.query.filter(
                Resposta.questao_id.in_(questao_ids)
            ).delete(synchronize_session=False)

        if tentativa_ids:
            Tentativa.query.filter(
                Tentativa.id.in_(tentativa_ids)
            ).delete(synchronize_session=False)

        # O relacionamento Atividade.questoes possui cascade ORM para
        # remover questões e alternativas após as respostas.
        db.session.delete(a)
        db.session.commit()
        return jsonify(ok=True)

    return jsonify(
        id=a.id,
        titulo=a.titulo,
        descricao=a.descricao,
        status=a.status.value,
        questoes=[
            {
                'id': q.id,
                'enunciado': q.enunciado,
                'alternativas': [
                    {
                        'id': x.id,
                        'texto': x.texto,
                        'correta': x.correta,
                        'ordem': x.ordem
                    }
                    for x in q.alternativas
                ]
            }
            for q in a.questoes
        ]
    )


@app.route('/api/professor/questoes/<int:questao_id>', methods=['DELETE'])
@login_required
@csrf.exempt
def excluir_questao(questao_id):
    if not _professor_required():
        return jsonify(error='Acesso não autorizado.'), 403

    questao = (
        Questao.query.join(Atividade)
        .filter(
            Questao.id == questao_id,
            Atividade.professor_id == current_user.id
        )
        .first_or_404()
    )
    atividade = questao.atividade

    # As respostas ligadas à questão deixam de compor o histórico após a exclusão.
    Resposta.query.filter_by(questao_id=questao.id).delete(synchronize_session=False)
    db.session.delete(questao)
    db.session.flush()

    for ordem, restante in enumerate(atividade.questoes, 1):
        restante.ordem = ordem

    db.session.commit()
    return jsonify(ok=True)


@app.route('/api/professor/desempenho/<int:atividade_id>')
@login_required
def desempenho_atividade(atividade_id):
    if not _professor_required(): return jsonify(error='Acesso não autorizado.'), 403
    a = Atividade.query.filter_by(id=atividade_id, professor_id=current_user.id).first_or_404()
    tentativas = Tentativa.query.filter_by(atividade_id=a.id).all()
    respostas = Resposta.query.join(Tentativa, Resposta.tentativa_id == Tentativa.id).filter(Tentativa.atividade_id==a.id).all()
    total=len(respostas); certos=sum(1 for r in respostas if r.correta)
    questoes=[]
    for q in a.questoes:
        rs=[r for r in respostas if r.questao_id==q.id]
        ac=sum(1 for r in rs if r.correta)
        questoes.append({'ordem':q.ordem,'respondidas':len(rs),'alunos_acertaram':len({r.tentativa_id for r in rs if r.correta}),'acerto':round(ac*100/len(rs)) if rs else 0,'erro':round((len(rs)-ac)*100/len(rs)) if rs else 0})
    return jsonify(titulo=a.titulo,alunos=len({t.aluno_id for t in tentativas}),respostas=total,acerto=round(certos*100/total) if total else 0,questoes=questoes)

@app.route('/api/professor/modulos', methods=['POST'])
@login_required
@csrf.exempt
def criar_modulo():
    if not _professor_required(): return jsonify(error='Acesso não autorizado.'),403
    nome=(request.get_json(silent=True) or {}).get('nome','').strip()
    if not nome: return jsonify(error='Informe o nome do módulo.'),400
    modulo=Modulo.query.filter_by(nome=nome).first()
    if not modulo: modulo=Modulo(nome=nome);db.session.add(modulo);db.session.commit()
    return jsonify(id=modulo.id,nome=modulo.nome)

@app.route('/api/professor/artigos', methods=['POST'])
@login_required
@csrf.exempt
def salvar_artigo():
    if not _professor_required(): return jsonify(error='Acesso não autorizado.'),403
    data=request.get_json(silent=True) or {}
    titulo=(data.get('titulo') or '').strip(); conteudo=data.get('conteudo') or ''
    status=data.get('status','rascunho'); modulo_id=data.get('modulo_id')
    if not titulo or not conteudo.strip(): return jsonify(error='Preencha o título e o conteúdo.'),400
    if status=='publicado' and not modulo_id: return jsonify(error='Selecione um módulo para publicar o artigo.'),400
    modulo=Modulo.query.get(int(modulo_id)) if modulo_id else None
    if status=='publicado' and not modulo: return jsonify(error='Módulo inválido.'),400
    artigo=Artigo(titulo=titulo,conteudo=conteudo,status=Status.PUBLICADO if status == 'publicado' else Status.RASCUNHO,professor_id=current_user.id,modulo=modulo)
    db.session.add(artigo);db.session.commit()
    return jsonify(ok=True,id=artigo.id)

@app.route('/api/professor/artigos/<int:artigo_id>', methods=['GET', 'PUT', 'DELETE'])
@login_required
@csrf.exempt
def excluir_artigo(artigo_id):
    if not _professor_required():
        return jsonify(error='Acesso não autorizado.'), 403

    artigo = Artigo.query.filter_by(
        id=artigo_id,
        professor_id=current_user.id
    ).first_or_404()

    if request.method == 'GET':
        return jsonify(
            id=artigo.id,
            titulo=artigo.titulo,
            conteudo=artigo.conteudo,
            status=artigo.status.value,
            modulo_id=artigo.modulo_id
        )

    if request.method == 'PUT':
        data = request.get_json(silent=True) or {}
        titulo = (data.get('titulo') or '').strip()
        conteudo = data.get('conteudo') or ''
        status = data.get('status', 'rascunho')
        modulo_id = data.get('modulo_id')

        if not titulo or not conteudo.strip():
            return jsonify(error='Preencha o título e o conteúdo.'), 400
        if status == 'publicado' and not modulo_id:
            return jsonify(error='Selecione um módulo para publicar o artigo.'), 400

        modulo = Modulo.query.get(int(modulo_id)) if modulo_id else None
        if status == 'publicado' and not modulo:
            return jsonify(error='Módulo inválido.'), 400

        artigo.titulo = titulo
        artigo.conteudo = conteudo
        artigo.status = Status.PUBLICADO if status == 'publicado' else Status.RASCUNHO
        artigo.modulo = modulo
        db.session.commit()
        return jsonify(ok=True, id=artigo.id)

    # Artigos não possuem registros de respostas/tentativas dependentes.
    # A exclusão não remove o módulo nem outros artigos do mesmo módulo.
    db.session.delete(artigo)
    db.session.commit()
    return jsonify(ok=True)


@app.route('/api/aluno/atividades/<int:atividade_id>/responder', methods=['POST'])
@login_required
@csrf.exempt
def responder_atividade(atividade_id):
    if current_user.tipo != Tipo.ALUNO: return jsonify(error='Apenas alunos podem responder.'),403
    atividade=Atividade.query.filter_by(id=atividade_id,status=StatusAtividade.PUBLICADA).first_or_404()
    data=request.get_json(silent=True) or {}; respostas=data.get('respostas') or {}
    questoes={str(q.id):q for q in atividade.questoes}
    if not questoes or any(k not in questoes for k in respostas): return jsonify(error='Respostas inválidas.'),400
    tentativa_num=Tentativa.query.filter_by(atividade_id=atividade.id,aluno_id=current_user.id).count()+1
    tentativa=Tentativa(aluno_id=current_user.id,atividade_id=atividade.id,numero_tentativa=tentativa_num)
    db.session.add(tentativa);db.session.flush(); acertos=0; detalhes=[]
    for qid,q in questoes.items():
        aid=respostas.get(qid)
        alt=Alternativa.query.filter_by(id=aid,questao_id=q.id).first() if aid else None
        if not alt: continue
        correta=bool(alt.correta); acertos+=int(correta)
        db.session.add(Resposta(tentativa_id=tentativa.id,questao_id=q.id,alternativa_id=alt.id,correta=correta))
        correta_alt=next((a for a in q.alternativas if a.correta),None)
        detalhes.append({'questao_id':q.id,'correta':correta,'resposta_correta':correta_alt.texto if correta_alt else ''})
    total=len(detalhes); tentativa.pontuacao=(acertos*100/total) if total else 0
    from datetime import datetime
    tentativa.finalizada_em=datetime.utcnow();db.session.commit()
    return jsonify(tentativa=tentativa.numero_tentativa,acertos=acertos,total=total,percentual=round(acertos*100/total) if total else 0,detalhes=detalhes)
