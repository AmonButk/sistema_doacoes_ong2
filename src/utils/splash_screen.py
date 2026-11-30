###########################################################################
# Sistema de Doações para ONG — Trabalho C3 (MongoDB)
# Responsável: Pedro Paulo
#
# Tela de abertura (Splash Screen) exibindo os dados da disciplina, do
# grupo e a contagem em tempo real de documentos no MongoDB.
###########################################################################
from utils import config


class SplashScreen:
    """
    Tela de abertura do sistema exibindo o título da aplicação, a contagem
    de documentos nas coleções do MongoDB e os dados do grupo e da disciplina.
    """

    def __init__(self):
        # Nomes dos integrantes do grupo (mesma equipe da C2)
        self.created_by = [
            "Amon",
            "Gabriel",
            "Maria Vitória",
            "Pedro Paulo",
            "Ricardo",
        ]
        self.professor = "Prof. M.Sc. Howard Roatti"
        self.disciplina = "Banco de Dados"
        self.semestre = "2026/2"

    def get_documents_count(self, collection_name: str) -> int:
        df = config.query_count(collection_name=collection_name)
        return int(df[f"total_{collection_name}"].values[0])

    def get_total_doadores(self) -> int:
        return self.get_documents_count(collection_name="doadores")

    def get_total_doacoes(self) -> int:
        return self.get_documents_count(collection_name="doacoes")

    def get_updated_screen(self) -> str:
        largura_interna = 54
        borda = "#" * (largura_interna + 2)

        def linha(conteudo: str = "") -> str:
            return f"        #{conteudo.ljust(largura_interna)}#"

        linhas = [
            "",
            f"        {borda}",
            linha("SISTEMA DE DOAÇÕES PARA ONG".center(largura_interna)),
            linha(),
            linha("  TOTAL DE DOCUMENTOS EXISTENTES:"),
            linha(f"      1 - DOADORES:         {str(self.get_total_doadores()).rjust(5)}"),
            linha(f"      2 - DOAÇÕES:          {str(self.get_total_doacoes()).rjust(5)}"),
            linha(),
        ]

        for i, nome in enumerate(self.created_by):
            prefixo = "  CRIADO POR: " if i == 0 else "              "
            linhas.append(linha(f"{prefixo}{nome}"))

        linhas.extend(
            [
                linha(),
                linha(f"  PROFESSOR:  {self.professor}"),
                linha(),
                linha(f"  DISCIPLINA: {self.disciplina}"),
                linha(f"              {self.semestre}"),
                f"        {borda}",
            ]
        )
        return "\n".join(linhas)
