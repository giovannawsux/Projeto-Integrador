# Implementação da área do professor

## O que foi alterado
- Interface do professor reorganizada com identidade visual alinhada à área do aluno.
- Menu sem ícones laterais, recepção com saudação por turno, nome e foto do SUAP quando disponível.
- Logout encaminha para a página inicial (rota `/logout` já existente).
- Criação e edição de atividades integradas ao banco, com múltiplas questões e quatro alternativas.
- Editor Quill (licença BSD-3-Clause) para enunciados e artigos, com suporte a imagens inseridas no conteúdo.
- Desempenho selecionado por atividade, calculado a partir das tabelas `Tentativa` e `Resposta` (não há números fictícios).
- Criação de artigos e módulos, exigindo módulo para publicação.
- Área do aluno lista atividades e artigos publicados, com autoria.

## Pontos que ainda exigem integração/teste no ambiente real
- O projeto original não tinha fluxo completo de tentativa de atividade do aluno; portanto, a gravação de respostas e a tela de histórico/refazer precisam ser concluídas antes de considerar o ciclo aluno-professor fechado.
- A autenticação SUAP depende das credenciais OAuth configuradas no `.env`; a foto aparece se o SUAP retornar um dos campos de foto esperados.
- O banco SQLite existente ou o banco MySQL de produção precisa receber as novas tabelas (`artigo`, `modulo`). Para produção, use uma migração Alembic em vez de depender apenas de `create_all()`.
- Configure `SECRET_KEY`, variáveis do SUAP e banco de dados no ambiente. Não distribua o `.env`.

## Editor
Quill 1.3.7 foi escolhido por ser gratuito, open-source e permitir formatação, links e imagens. A integração carrega a biblioteca via CDN; para produção com disponibilidade controlada, hospede os arquivos estáticos localmente.

## Como validar localmente
1. Ative o ambiente virtual e instale `requirements.txt`.
2. Configure `SECRET_KEY`, `SUAP_CLIENT_ID` e `SUAP_CLIENT_SECRET` no ambiente.
3. Inicie com `flask --app run run --debug` (ou o comando usado no projeto).
4. Entre pelo fluxo SUAP como professor, crie uma atividade com ao menos uma questão e publique.
5. Entre com uma conta de aluno, acesse **Atividades e desafios**, responda e envie. Depois, confira a atividade no menu **Desempenho por questões** do professor.

A execução automatizada nesta sessão ficou limitada porque o ambiente de trabalho não possui Flask instalado; a compilação sintática dos módulos Python e a verificação sintática dos scripts JavaScript foram realizadas.


## Acesso de demonstração à área do professor (somente local)
1. No `.env` local, defina `ENABLE_DEV_PROFESSOR_PREVIEW=1`.
2. Inicie o Flask em modo debug: `flask --app run run --debug`.
3. Faça login normalmente como aluno e abra `/teste-professor`.
4. O sistema cria/usa um usuário demonstrativo separado (`preview-professor-<id do aluno>`). Atividades e artigos criados no modo de teste ficam vinculados a essa conta demonstrativa.
5. Use **Voltar à minha conta de aluno** no aviso amarelo para restaurar sua sessão original.

**Segurança:** a rota exige simultaneamente `app.debug=True` e `ENABLE_DEV_PROFESSOR_PREVIEW=1`. Não habilite essa opção em produção, não use `--debug` em produção e não publique o servidor de desenvolvimento na internet. O botão normal de Professor agora inicia o login SUAP; o modo de demonstração é separado.
