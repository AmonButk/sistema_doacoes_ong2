###########################################################################
# Sistema de Doações para ONG — Trabalho C3 (MongoDB)
# Responsável: Maria Vitória
#
# Controladora da coleção 'doacoes'. Substitui os comandos SQL e a sequence
# DOACOES_ID_DOACAO_SEQ da C2 pelos métodos nativos do PyMongo (insert_one,
# update_one, delete_one, find_one, count_documents e aggregate), mantendo
# a validação de chave estrangeira via Controller_Doador.
###########################################################################
from datetime import datetime
import pandas as pd
from pymongo import ASCENDING
from model.doacoes import Doacao
from model.doadores import Doador
from controller.controller_doador import Controller_Doador
from conexion.mongo_queries import MongoQueries

# Limites herdados das colunas da C2 (DOACOES no Oracle), mantidos para que os
# documentos novos sigam o mesmo padrão dos dados migrados.
TAMANHO_MAX_CAMPANHA = 60          # VARCHAR2(60)
VALOR_MAXIMO_DOACAO = 99999999.99  # NUMBER(10,2)


class Controller_Doacao:
    """
    Controladora responsável pelas operações CRUD da coleção 'doacoes' no MongoDB.
    Mantém integridade referencial validando a existência do Doador via Controller_Doador
    e instanciando o objeto Doador dentro de Doacao.
    """

    def __init__(self):
        self.ctrl_doador = Controller_Doador()
        self.mongo = MongoQueries()

    def _ler_sim_nao(self, mensagem: str) -> bool:
        while True:
            resposta = input(mensagem).strip().lower()
            if resposta in ("s", "sim"):
                return True
            if resposta in ("n", "nao", "não"):
                return False
            print("Opção inválida. Digite S para Sim ou N para Não.")

    def _ler_inteiro(self, mensagem: str) -> int:
        while True:
            valor_str = input(mensagem).strip()
            try:
                return int(valor_str)
            except ValueError:
                print("Valor inválido. Informe um número inteiro.")

    def _ler_valor_positivo(self, mensagem: str) -> float:
        while True:
            valor_str = input(mensagem).strip().replace(",", ".")
            try:
                valor = round(float(valor_str), 2)
                if valor <= 0:
                    print("O valor da doação deve ser maior que zero.")
                elif valor > VALOR_MAXIMO_DOACAO:
                    print("Valor muito alto. O máximo é 99.999.999,99.")
                else:
                    return valor
            except ValueError:
                print("Valor inválido. Informe um número positivo (ex.: 150.00 ou 150,50).")

    def _ler_data(self, mensagem: str) -> str:
        while True:
            data_str = input(mensagem).strip()
            try:
                dt = datetime.strptime(data_str, "%d/%m/%Y")
                return dt.strftime("%d/%m/%Y")
            except ValueError:
                print("Data inválida. Utilize o formato DD/MM/AAAA (ex.: 25/10/2026).")

    def _ler_texto_obrigatorio(self, mensagem: str, tamanho_max: int = TAMANHO_MAX_CAMPANHA) -> str:
        while True:
            texto = input(mensagem).strip()
            if not texto:
                print("Este campo é obrigatório e não pode ficar em branco.")
            elif len(texto) > tamanho_max:
                print(f"Máximo de {tamanho_max} caracteres.")
            else:
                return texto

    def _ler_cpf_doador(self, mensagem: str) -> str:
        # Mantém só os dígitos para comparar no mesmo formato gravado em 'doadores'
        # (aceita "111.222.333-44", "111 222 333 44" etc.).
        return "".join(c for c in input(mensagem) if c.isdigit())

    def _proximo_id_doacao(self) -> int:
        """
        Gera o próximo identificador sequencial (id_doacao) utilizando aggregate ($max + 1)
        no MongoDB, equivalente à sequence utilizada no Oracle na C2.
        """
        resultado = list(
            self.mongo.db["doacoes"].aggregate(
                [
                    {
                        "$group": {
                            "_id": None,
                            "max_id": {"$max": "$id_doacao"},
                        }
                    },
                    {
                        "$project": {
                            "proximo_id": {"$add": ["$max_id", 1]},
                            "_id": 0,
                        }
                    },
                ]
            )
        )
        if not resultado or resultado[0].get("proximo_id") is None:
            return 1
        return int(resultado[0]["proximo_id"])

    def inserir_doacao(self) -> Doacao:
        """
        Lista os doadores disponíveis, valida o CPF informado e insere uma nova doação
        na coleção 'doacoes'.
        """
        self.mongo.connect()
        ultima_doacao = None
        try:
            while True:
                if self.mongo.db["doadores"].count_documents({}) == 0:
                    print("\nNão há doadores cadastrados. Cadastre um doador antes de inserir doações.")
                    return None

                print("\n--- Cadastro de Nova Doação ---")
                print("Doadores cadastrados:")
                self.ctrl_doador.listar_doadores(external=True)

                cpf = self._ler_cpf_doador("\nCPF do Doador (11 dígitos): ")
                doador = self.ctrl_doador.get_doador_from_cpf(cpf=cpf, external=True)

                if doador is None:
                    print(f"Atenção: O CPF {cpf} informado não existe na coleção 'doadores'.")
                else:
                    campanha = self._ler_texto_obrigatorio("Nome da Campanha: ")
                    valor = self._ler_valor_positivo("Valor da Doação (R$): ")
                    data_doacao = self._ler_data("Data da Doação (DD/MM/AAAA): ")

                    proximo_id = self._proximo_id_doacao()

                    # Insere o novo documento na coleção 'doacoes'
                    self.mongo.db["doacoes"].insert_one(
                        {
                            "id_doacao": proximo_id,
                            "cpf": doador.get_cpf(),
                            "campanha": campanha,
                            "valor": valor,
                            "data_doacao": data_doacao,
                        }
                    )

                    # Recupera do MongoDB montando o objeto Doacao com o Doador associado
                    ultima_doacao = self.get_doacao_from_id(proximo_id)
                    print("\nDoação inserida com sucesso!")
                    print(ultima_doacao.to_string())

                if not self._ler_sim_nao("\nDeseja inserir mais alguma doação? (S/N): "):
                    return ultima_doacao
        finally:
            self.mongo.close()

    def atualizar_doacao(self) -> Doacao:
        """
        Lista as doações existentes, solicita o ID da doação, valida o novo CPF do doador
        e atualiza campanha, valor e data na coleção 'doacoes'.
        """
        self.mongo.connect()
        doacao_atualizada = None
        try:
            while True:
                if self.mongo.db["doacoes"].count_documents({}) == 0:
                    print("\nNão há doações cadastradas para atualizar.")
                    return None

                print("\n--- Atualização de Doação ---")
                self.listar_doacoes()
                id_doacao = self._ler_inteiro("\nDigite o ID da doação que deseja atualizar: ")

                if not self.verifica_existencia_doacao(id_doacao):
                    print(f"Atenção: A doação de ID {id_doacao} não existe na coleção 'doacoes'.")
                else:
                    print(f"\nRegistro atual -> {self.get_doacao_from_id(id_doacao).to_string()}")
                    print("\nDoadores disponíveis:")
                    self.ctrl_doador.listar_doadores(external=True)
                    cpf = self._ler_cpf_doador("\nNovo CPF do Doador (11 dígitos): ")
                    doador = self.ctrl_doador.get_doador_from_cpf(cpf=cpf, external=True)

                    if doador is None:
                        print(f"Atenção: O CPF {cpf} informado não existe na coleção 'doadores'.")
                    else:
                        campanha = self._ler_texto_obrigatorio("Nova Campanha: ")
                        valor = self._ler_valor_positivo("Novo Valor da Doação (R$): ")
                        data_doacao = self._ler_data("Nova Data da Doação (DD/MM/AAAA): ")

                        # Atualiza o documento na coleção 'doacoes'
                        self.mongo.db["doacoes"].update_one(
                            {"id_doacao": id_doacao},
                            {
                                "$set": {
                                    "cpf": doador.get_cpf(),
                                    "campanha": campanha,
                                    "valor": valor,
                                    "data_doacao": data_doacao,
                                }
                            },
                        )

                        # Recarrega e exibe o documento atualizado (item 7.d.7)
                        doacao_atualizada = self.get_doacao_from_id(id_doacao)
                        print("\nDoação atualizada com sucesso!")
                        print(doacao_atualizada.to_string())

                if not self._ler_sim_nao("\nDeseja atualizar mais alguma doação? (S/N): "):
                    return doacao_atualizada
        finally:
            self.mongo.close()

    def excluir_doacao(self) -> None:
        """
        Lista as doações existentes, solicita o ID da doação, pede confirmação (S/N)
        e remove o documento da coleção 'doacoes'.
        """
        self.mongo.connect()
        try:
            while True:
                if self.mongo.db["doacoes"].count_documents({}) == 0:
                    print("\nNão há doações cadastradas para remover.")
                    return

                print("\n--- Exclusão de Doação ---")
                self.listar_doacoes()
                id_doacao = self._ler_inteiro("\nDigite o ID da doação que deseja excluir: ")

                if not self.verifica_existencia_doacao(id_doacao):
                    print(f"Atenção: A doação de ID {id_doacao} não existe na coleção 'doacoes'.")
                else:
                    doacao_excluir = self.get_doacao_from_id(id_doacao)
                    print(f"\nSelecionada -> {doacao_excluir.to_string()}")

                    # Item 7.c.5: Se responder Não, retorna imediatamente ao menu principal
                    if not self._ler_sim_nao(f"Confirma a exclusão da doação ID {id_doacao}? (S/N): "):
                        print("Exclusão cancelada. Retornando ao menu principal.")
                        return

                    self.mongo.db["doacoes"].delete_one({"id_doacao": id_doacao})
                    print("Doação removida com sucesso!")
                    print(doacao_excluir.to_string())

                if not self._ler_sim_nao("\nDeseja excluir mais alguma doação? (S/N): "):
                    return
        finally:
            self.mongo.close()

    def listar_doacoes(self, external: bool = False) -> None:
        """
        Lista as doações realizando junção ($lookup) com 'doadores' para exibir
        id_doacao, data_doacao, nome do doador, cpf, campanha e valor.
        """
        if external:
            self.mongo.connect()
        try:
            pipeline = [
                {
                    "$lookup": {
                        "from": "doadores",
                        "localField": "cpf",
                        "foreignField": "cpf",
                        "as": "doador",
                    }
                },
                {
                    "$unwind": {
                        "path": "$doador",
                        "preserveNullAndEmptyArrays": True,
                    }
                },
                {
                    "$project": {
                        "id_doacao": 1,
                        "data_doacao": 1,
                        "nome_doador": "$doador.nome",
                        "cpf": 1,
                        "campanha": 1,
                        "valor": 1,
                        "_id": 0,
                    }
                },
                {"$sort": {"id_doacao": ASCENDING}},
            ]
            df_doacoes = pd.DataFrame(list(self.mongo.db["doacoes"].aggregate(pipeline)))
            if df_doacoes.empty:
                print("Nenhuma doação cadastrada.")
            else:
                colunas = ["id_doacao", "data_doacao", "nome_doador", "cpf", "campanha", "valor"]
                print(df_doacoes[colunas].fillna("-").to_string(index=False))
        finally:
            if external:
                self.mongo.close()

    def verifica_existencia_doacao(self, id_doacao: int = None, external: bool = False) -> bool:
        """
        Retorna True caso exista documento com o id_doacao informado na coleção 'doacoes'.
        """
        if external:
            self.mongo.connect()
        try:
            doc = self.mongo.db["doacoes"].find_one({"id_doacao": int(id_doacao)}, {"id_doacao": 1, "_id": 0})
            return doc is not None
        finally:
            if external:
                self.mongo.close()

    def get_doacao_from_id(self, id_doacao: int = None, external: bool = False) -> Doacao:
        """
        Recupera uma doação pelo id_doacao e constrói o objeto Doacao contendo o objeto Doador.
        """
        if external:
            self.mongo.connect()
        try:
            doc = self.mongo.db["doacoes"].find_one(
                {"id_doacao": int(id_doacao)},
                {
                    "id_doacao": 1,
                    "cpf": 1,
                    "campanha": 1,
                    "valor": 1,
                    "data_doacao": 1,
                    "_id": 0,
                },
            )
            if doc is None:
                return None

            doador = self.ctrl_doador.get_doador_from_cpf(cpf=doc["cpf"], external=True)
            if doador is None:
                doador = Doador(cpf=str(doc["cpf"]), nome="(doador não encontrado)")
            return Doacao(
                id_doacao=int(doc["id_doacao"]),
                doador=doador,
                campanha=doc["campanha"],
                valor=float(doc["valor"]),
                data_doacao=doc["data_doacao"],
            )
        finally:
            if external:
                self.mongo.close()
