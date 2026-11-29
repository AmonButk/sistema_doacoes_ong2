###########################################################################
# Sistema de Doações para ONG — Trabalho C3 (MongoDB)
# Responsável: Gabriel Ridolfi
#
# Controladora da coleção 'doadores'. Na C2 este arquivo usava SQL no Oracle;
# na C3 todos os comandos foram trocados pelos métodos nativos do PyMongo
# (insert_one, update_one, delete_one, delete_many, find, find_one e
# count_documents), sem ODM/ORM, como pede o edital.
#
# Os métodos listar_doadores, verifica_existencia_doador e get_doador_from_cpf
# também são usados pelo Controller_Doacao (parâmetro external=True), por isso
# seus nomes e parâmetros não podem ser alterados.
###########################################################################
import pandas as pd
from pymongo import ASCENDING
from model.doadores import Doador
from conexion.mongo_queries import MongoQueries

# Tamanhos máximos herdados das colunas da C2 (DOADORES no Oracle), mantidos
# para que os dados migrados e os novos documentos sigam o mesmo padrão.
TAMANHO_MAX_NOME = 100      # VARCHAR2(100)
TAMANHO_MAX_EMAIL = 100     # VARCHAR2(100)
TAMANHO_MAX_TELEFONE = 15   # VARCHAR2(15)


class Controller_Doador:
    """
    Controladora responsável pelas operações CRUD da coleção 'doadores' no MongoDB.
    Utiliza exclusivamente comandos nativos do PyMongo via MongoQueries (sem ODM/ORM).
    """

    def __init__(self):
        self.mongo = MongoQueries()

    def _ler_sim_nao(self, mensagem: str) -> bool:
        while True:
            resposta = input(mensagem).strip().lower()
            if resposta in ("s", "sim"):
                return True
            if resposta in ("n", "nao", "não"):
                return False
            print("Opção inválida. Digite S para Sim ou N para Não.")

    def _ler_cpf(self, mensagem: str) -> str:
        # Mantém só os dígitos: aceita "111.222.333-44", "111 222 333 44" etc.
        # e grava sempre no mesmo formato (11 dígitos), igual ao CPF da C2.
        while True:
            cpf = "".join(c for c in input(mensagem) if c.isdigit())
            if len(cpf) == 11:
                return cpf
            print("CPF inválido. Informe exatamente os 11 dígitos numéricos (ex.: 11122233344).")

    def _ler_texto_obrigatorio(self, mensagem: str, tamanho_max: int = TAMANHO_MAX_NOME) -> str:
        # Campo obrigatório (equivalente ao NOT NULL da C2) com limite de tamanho.
        while True:
            valor = input(mensagem).strip()
            if not valor:
                print("Este campo é obrigatório e não pode ficar em branco.")
            elif len(valor) > tamanho_max:
                print(f"Máximo de {tamanho_max} caracteres.")
            else:
                return valor

    def _ler_texto_opcional(self, mensagem: str, tamanho_max: int) -> str:
        # Campo opcional: Enter em branco grava None (null no MongoDB),
        # assim o to_string() do Doador exibe "-" no lugar do valor.
        while True:
            valor = input(mensagem).strip()
            if len(valor) > tamanho_max:
                print(f"Máximo de {tamanho_max} caracteres.")
            else:
                return valor or None

    def inserir_doador(self) -> Doador:
        """
        Insere um ou mais documentos na coleção 'doadores'.
        Verifica se o CPF já existe antes de inserir e pergunta ao final se deseja continuar.
        """
        self.mongo.connect()
        ultimo_doador = None
        try:
            while True:
                print("\n--- Cadastro de Novo Doador ---")
                cpf = self._ler_cpf("CPF do Doador (11 dígitos): ")

                if self.verifica_existencia_doador(cpf):
                    print(f"Atenção: O CPF {cpf} já está cadastrado na coleção 'doadores'.")
                else:
                    nome = self._ler_texto_obrigatorio("Nome completo: ")
                    email = self._ler_texto_opcional("E-mail (opcional): ", TAMANHO_MAX_EMAIL)
                    telefone = self._ler_texto_opcional("Telefone (opcional): ", TAMANHO_MAX_TELEFONE)

                    # Comando nativo MongoDB para inserção do documento
                    self.mongo.db["doadores"].insert_one(
                        {
                            "cpf": cpf,
                            "nome": nome,
                            "email": email,
                            "telefone": telefone,
                        }
                    )

                    # Recupera o documento recém-criado do MongoDB e instancia o objeto Doador
                    ultimo_doador = self.get_doador_from_cpf(cpf)
                    print("\nDoador inserido com sucesso!")
                    print(ultimo_doador.to_string())

                if not self._ler_sim_nao("\nDeseja inserir mais algum doador? (S/N): "):
                    return ultimo_doador
        finally:
            self.mongo.close()

    def atualizar_doador(self) -> Doador:
        """
        Lista os doadores cadastrados, solicita o CPF e atualiza os demais atributos
        na coleção 'doadores', exibindo o documento atualizado ao final.
        """
        self.mongo.connect()
        doador_atualizado = None
        try:
            while True:
                if self.mongo.db["doadores"].count_documents({}) == 0:
                    print("\nNão há doadores cadastrados para atualizar.")
                    return None

                print("\n--- Atualização de Doador ---")
                self.listar_doadores()
                cpf = self._ler_cpf("\nDigite o CPF do doador que deseja atualizar: ")

                if not self.verifica_existencia_doador(cpf):
                    print(f"Atenção: O CPF {cpf} não existe na coleção 'doadores'.")
                else:
                    # Mostra o documento atual antes de pedir os novos valores
                    print(f"\nRegistro atual -> {self.get_doador_from_cpf(cpf).to_string()}")

                    # Pede todos os atributos, exceto a chave (CPF) — item 7.d do edital
                    nome = self._ler_texto_obrigatorio("Novo Nome completo: ")
                    email = self._ler_texto_opcional("Novo E-mail (opcional): ", TAMANHO_MAX_EMAIL)
                    telefone = self._ler_texto_opcional("Novo Telefone (opcional): ", TAMANHO_MAX_TELEFONE)

                    # Comando nativo MongoDB para atualização do documento
                    self.mongo.db["doadores"].update_one(
                        {"cpf": cpf},
                        {
                            "$set": {
                                "nome": nome,
                                "email": email,
                                "telefone": telefone,
                            }
                        },
                    )

                    # Recarrega do MongoDB para confirmar e exibir o registro atualizado (item 7.d.7)
                    doador_atualizado = self.get_doador_from_cpf(cpf)
                    print("\nDoador atualizado com sucesso!")
                    print(doador_atualizado.to_string())

                if not self._ler_sim_nao("\nDeseja atualizar mais algum doador? (S/N): "):
                    return doador_atualizado
        finally:
            self.mongo.close()

    def excluir_doador(self) -> None:
        """
        Lista os doadores, pede o CPF, confirma a exclusão e verifica integridade referencial
        na coleção filha 'doacoes' (item 7.c.5.i do edital).
        Caso possua doações vinculadas, pergunta se deseja excluir também os documentos filhos.
        """
        self.mongo.connect()
        try:
            while True:
                if self.mongo.db["doadores"].count_documents({}) == 0:
                    print("\nNão há doadores cadastrados para remover.")
                    return

                print("\n--- Exclusão de Doador ---")
                self.listar_doadores()
                cpf = self._ler_cpf("\nDigite o CPF do doador que deseja excluir: ")

                if not self.verifica_existencia_doador(cpf):
                    print(f"Atenção: O CPF {cpf} não existe na coleção 'doadores'.")
                else:
                    doador_excluir = self.get_doador_from_cpf(cpf)
                    print(f"\nSelecionado -> {doador_excluir.to_string()}")

                    # Item 7.c.5: Caso responda Não na confirmação, volta ao menu principal
                    if not self._ler_sim_nao("Confirma a exclusão deste doador? (S/N): "):
                        print("Exclusão cancelada. Retornando ao menu principal.")
                        return

                    # Item 7.c.5.i: Verifica se há documentos referenciados na coleção filha 'doacoes'
                    qtd_doacoes = self.mongo.db["doacoes"].count_documents({"cpf": cpf})

                    if qtd_doacoes > 0:
                        print(
                            f"\nAtenção: Este doador possui {qtd_doacoes} doação(ões) "
                            f"referenciada(s) na coleção 'doacoes'."
                        )
                        excluir_filhas = self._ler_sim_nao(
                            f"Deseja excluir também as {qtd_doacoes} doação(ões) deste doador? (S/N): "
                        )
                        if excluir_filhas:
                            self.mongo.db["doacoes"].delete_many({"cpf": cpf})
                            print(f"{qtd_doacoes} doação(ões) vinculada(s) removida(s) com sucesso!")
                            self.mongo.db["doadores"].delete_one({"cpf": cpf})
                            print("Doador removido com sucesso!")
                            print(doador_excluir.to_string())
                        else:
                            print(
                                "Operação cancelada: o doador não pôde ser removido "
                                "pois mantém doações associadas."
                            )
                    else:
                        self.mongo.db["doadores"].delete_one({"cpf": cpf})
                        print("Doador removido com sucesso!")
                        print(doador_excluir.to_string())

                if not self._ler_sim_nao("\nDeseja excluir mais algum doador? (S/N): "):
                    return
        finally:
            self.mongo.close()

    def listar_doadores(self, external: bool = False) -> None:
        """
        Lista os documentos da coleção 'doadores' exibindo CPF, nome, email e telefone,
        ordenados alfabeticamente pelo nome.
        """
        if external:
            self.mongo.connect()
        try:
            cursor = self.mongo.db["doadores"].find(
                {},
                {"cpf": 1, "nome": 1, "email": 1, "telefone": 1, "_id": 0},
            ).sort("nome", ASCENDING)
            df_doadores = pd.DataFrame(list(cursor))
            if df_doadores.empty:
                print("Nenhum doador cadastrado.")
            else:
                colunas = [c for c in ["cpf", "nome", "email", "telefone"] if c in df_doadores.columns]
                # Campos opcionais vazios aparecem como "-" (e não NaN/None), igual ao to_string()
                print(df_doadores[colunas].fillna("-").to_string(index=False))
        finally:
            if external:
                self.mongo.close()

    def verifica_existencia_doador(self, cpf: str = None, external: bool = False) -> bool:
        """
        Retorna True caso o documento com o CPF informado EXISTA na coleção 'doadores',
        e False caso contrário.
        """
        if external:
            self.mongo.connect()
        try:
            documento = self.mongo.db["doadores"].find_one({"cpf": f"{cpf}"}, {"cpf": 1, "_id": 0})
            return documento is not None
        finally:
            if external:
                self.mongo.close()

    def get_doador_from_cpf(self, cpf: str = None, external: bool = False) -> Doador:
        """
        Busca um doador pelo CPF na coleção 'doadores' e retorna um objeto Doador.
        """
        if external:
            self.mongo.connect()
        try:
            doc = self.mongo.db["doadores"].find_one(
                {"cpf": f"{cpf}"},
                {"cpf": 1, "nome": 1, "email": 1, "telefone": 1, "_id": 0},
            )
            if doc is None:
                return None
            return Doador(
                cpf=doc.get("cpf"),
                nome=doc.get("nome"),
                email=doc.get("email"),
                telefone=doc.get("telefone"),
            )
        finally:
            if external:
                self.mongo.close()
