
from app import db
from app.models import Atividade, Questao, Alternativa


class AtividadeService:

    @staticmethod
    def criar(dados, professor_id):

        try:
            atividade = Atividade(
                titulo=dados["titulo"],
                descricao=dados.get("descricao"),
                turma_id=dados["turma_id"],
                professor_id=professor_id,
                status="rascunho"
            )

            db.session.add(atividade)
            db.session.flush()

            for indice, questao_dados in enumerate(
                dados["questoes"], start=1
            ):
                questao = Questao(
                    atividade_id=atividade.id,
                    enunciado=questao_dados["enunciado"],
                    ordem=indice
                )

                db.session.add(questao)
                db.session.flush()

                for ordem, alternativa_dados in enumerate(
                    questao_dados["alternativas"], start=1
                ):
                    alternativa = Alternativa(
                        questao_id=questao.id,
                        texto=alternativa_dados["texto"],
                        correta=alternativa_dados["correta"],
                        ordem=ordem
                    )

                    db.session.add(alternativa)

            db.session.commit()
            return atividade

        except Exception:
            db.session.rollback()
            raise

    @staticmethod
    def listar_por_professor(professor_id):
        return Atividade.query.filter_by(
            professor_id=professor_id
        ).all()
