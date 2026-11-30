###########################################################################
# Sistema de Doações para ONG — Trabalho C3 (MongoDB)
# Responsável: Pedro Paulo
#
# Módulo de relatórios utilizando consultas nativas e Aggregation Pipeline
# ($group, $lookup, $unwind, $project e $sort) no MongoDB via PyMongo.
###########################################################################
import pandas as pd
from pymongo import ASCENDING, DESCENDING
from conexion.mongo_queries import MongoQueries


class Relatorio:
    """
    Classe responsável pela geração dos relatórios utilizando consultas nativas
    e Aggregation Pipeline ($group, $lookup, $unwind, $project, $sort) no MongoDB.
    """

    def __init__(self):
        pass

    def get_relatorio_arrecadacao_por_campanha(self):
        """
        Relatório 1 - Sumarização/Agrupamento (Requisito 7.a.1.i do edital - vale 1,0 ponto):
        Agrupa as doações por campanha, exibindo quantidade de doações, valor total arrecadado
        e média por doação, ordenado do maior total arrecadado para o menor.
        """
        mongo = MongoQueries()
        mongo.connect()
        try:
            pipeline = [
                {
                    "$group": {
                        "_id": "$campanha",
                        "qtd_doacoes": {"$sum": 1},
                        "total_arrecadado": {"$sum": "$valor"},
                        "media": {"$avg": "$valor"},
                    }
                },
                {
                    "$project": {
                        "campanha": "$_id",
                        "qtd_doacoes": 1,
                        "total_arrecadado": 1,
                        "media": 1,
                        "_id": 0,
                    }
                },
                {
                    "$sort": {"total_arrecadado": DESCENDING, "campanha": ASCENDING}
                },
            ]
            resultado = list(mongo.db["doacoes"].aggregate(pipeline))
            df = pd.DataFrame(resultado)
        finally:
            mongo.close()

        print("\n=== RELATÓRIO: ARRECADAÇÃO POR CAMPANHA ===")
        if df.empty:
            print("Nenhuma doação encontrada na coleção 'doacoes'.")
        else:
            df["total_arrecadado"] = df["total_arrecadado"].fillna(0.0).astype(float).round(2)
            df["media"] = df["media"].fillna(0.0).astype(float).round(2)
            print(df[["campanha", "qtd_doacoes", "total_arrecadado", "media"]].to_string(index=False))

        input("\nPressione Enter para sair do relatório...")

    def get_relatorio_doacoes(self):
        """
        Relatório 2 - Junção de Coleções (Requisito 7.a.1.ii do edital - vale 0,5 ponto):
        Realiza junção ($lookup + $unwind) entre 'doacoes' e 'doadores' pelo campo 'cpf',
        exibindo id_doacao, data_doacao, nome do doador, cpf, campanha e valor.
        """
        mongo = MongoQueries()
        mongo.connect()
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
                {
                    "$sort": {"id_doacao": ASCENDING}
                },
            ]
            resultado = list(mongo.db["doacoes"].aggregate(pipeline))
            df = pd.DataFrame(resultado)
        finally:
            mongo.close()

        print("\n=== RELATÓRIO: DOAÇÕES DETALHADAS ===")
        if df.empty:
            print("Nenhuma doação encontrada.")
        else:
            colunas = ["id_doacao", "data_doacao", "nome_doador", "cpf", "campanha", "valor"]
            for col in colunas:
                if col not in df.columns:
                    df[col] = None
            df["valor"] = df["valor"].fillna(0.0).astype(float).round(2)
            print(df[colunas].fillna("-").to_string(index=False))

        input("\nPressione Enter para sair do relatório...")

    def get_relatorio_doadores(self):
        """
        Relatório 3 - Listagem de Doadores (auxiliar):
        Lista todos os documentos da coleção 'doadores' ordenados por nome.
        """
        mongo = MongoQueries()
        mongo.connect()
        try:
            cursor = mongo.db["doadores"].find(
                {},
                {"cpf": 1, "nome": 1, "email": 1, "telefone": 1, "_id": 0},
            ).sort("nome", ASCENDING)
            df = pd.DataFrame(list(cursor))
        finally:
            mongo.close()

        print("\n=== RELATÓRIO: DOADORES CADASTRADOS ===")
        if df.empty:
            print("Nenhum doador encontrado na coleção 'doadores'.")
        else:
            colunas = [c for c in ["cpf", "nome", "email", "telefone"] if c in df.columns]
            print(df[colunas].fillna("-").to_string(index=False))

        input("\nPressione Enter para sair do relatório...")
