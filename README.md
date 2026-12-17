# Entrelinhas

O **Entrelinhas** é uma plataforma web desenvolvida para auxiliar professores e alunos no processo de ensino e aprendizagem da leitura e interpretação textual.

A ideia do projeto é oferecer um espaço onde os professores possam criar atividades, elaborar questões e disponibilizar artigos para os alunos. Já os estudantes podem acessar esses conteúdos, responder às atividades e acompanhar seu progresso.

## Funcionalidades

### Para professores
- Criar, editar e excluir atividades.
- Adicionar, editar e excluir questões e alternativas.
- Criar, editar e excluir artigos.
- Organizar conteúdos por módulos.
- Publicar artigos ou salvá-los como rascunho.
- Inserir textos e imagens nos conteúdos.
- Acompanhar o desempenho dos alunos.

### Para alunos
- Acessar atividades e artigos publicados.
- Responder às questões propostas.
- Consultar conteúdos organizados por módulos.
- Acompanhar suas atividades e tentativas.

## Tecnologias utilizadas

O projeto foi desenvolvido utilizando:

- **Python:** linguagem utilizada no desenvolvimento do backend.
- **Flask:** framework responsável pela aplicação e suas rotas.
- **SQLAlchemy:** comunicação entre a aplicação e o banco de dados.
- **PostgreSQL:** banco de dados utilizado pelo sistema.
- **Supabase:** plataforma utilizada para hospedar e gerenciar o banco de dados.
- **HTML, CSS e JavaScript:** construção e funcionamento das interfaces.
- **Jinja2:** renderização das páginas dinâmicas.
- **Quill.js:** editor utilizado para criar e formatar artigos e conteúdos.
- **Flask-Login:** gerenciamento de autenticação e sessões.
- **Flask-Migrate e Alembic:** gerenciamento das alterações no banco de dados.

## Organização do projeto

O projeto está organizado da seguinte forma:

```text
Projeto-Integrador/
│
├── app/
│   ├── models/
│   ├── services/
│   ├── static/
│   │   ├── css/
│   │   ├── docs/
│   │   └── img/
│   ├── templates/
│   ├── __init__.py
│   └── routes.py
│
├── migrations/
├── config.py
├── run.py
├── requirements.txt
└── README.md
```

## Como executar o projeto

### 1. Clone o repositório

```bash
git clone URL_DO_REPOSITORIO
```

### 2. Entre na pasta do projeto

```bash
cd Projeto-Integrador
```

### 3. Crie um ambiente virtual

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

Linux/macOS:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Instale as dependências

```bash
pip install -r requirements.txt
```

### 5. Configure as variáveis de ambiente

Crie um arquivo `.env` na raiz do projeto e informe as credenciais necessárias para a conexão com o banco de dados e os serviços utilizados.

Não compartilhe esse arquivo nem publique suas credenciais no GitHub.

### 6. Execute a aplicação

```bash
flask run
```

Depois, acesse o endereço local informado no terminal.

## Banco de dados

O Entrelinhas utiliza PostgreSQL, por meio do Supabase.

Entre as principais tabelas do projeto estão:

- `usuario`
- `atividade`
- `questao`
- `alternativa`
- `tentativa`
- `resposta`
- `artigo`
- `modulo`

## Sobre o projeto

O Entrelinhas faz parte de um projeto acadêmico e surgiu da proposta de utilizar a tecnologia para apoiar o ensino da leitura e interpretação textual.

Mais do que disponibilizar atividades, buscamos construir uma ferramenta que facilite o trabalho dos professores e torne o acesso aos conteúdos mais organizado para os alunos.

## Observações

- Não versione credenciais reais nem o arquivo `.env`.
- Altere `SECRET_KEY` em `config.py` antes de utilizar a aplicação em produção.
Ao criar uma nova página, prefira usar `{% extends "base.html" %}` e carregar apenas o CSS específico de que ela precisa no bloco `{% block estilos %}`.
