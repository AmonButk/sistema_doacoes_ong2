import json
import logging
import sys
import pandas as pd
from conexion.mongo_queries import MongoQueries

LIST_OF_COLLECTIONS = ["doadores", "doacoes"]

logger = logging.getLogger(name="Sistema_Doacoes_ONG_MongoDB")
logger.setLevel(level=logging.WARNING)
mongo = MongoQueries()

# Dados de exemplo equivalentes aos registros da C2 (usados caso execute com --sample)
SAMPLE_DOADORES = [
    {"cpf": "11122233344", "nome": "Ana Beatriz Silva", "email": "ana.silva@email.com", "telefone": "27999112233"},
    {"cpf": "22233344455", "nome": "Bruno Costa Mendes", "email": "bruno.mendes@email.com", "telefone": "27998223344"},
    {"cpf": "33344455566", "nome": "Carla Ferreira Lima", "email": "carla.lima@email.com", "telefone": "27997334455"},
    {"cpf": "44455566677", "nome": "Diego Oliveira Rocha", "email": "diego.rocha@email.com", "telefone": "27996445566"},
    {"cpf": "55566677788", "nome": "Eduarda Martins Souza", "email": "eduarda.souza@email.com", "telefone": "27995556677"},
    {"cpf": "66677788899", "nome": "Fernando Almeida Paz", "email": "fernando.paz@email.com", "telefone": "27994667788"},
]

SAMPLE_DOACOES = [
    {"id_doacao": 1, "cpf": "11122233344", "campanha": "Natal Solidário", "valor": 150.00, "data_doacao": "05/10/2026"},
    {"id_doacao": 2, "cpf": "11122233344", "campanha": "Agasalho 2026", "valor": 80.50, "data_doacao": "12/10/2026"},
    {"id_doacao": 3, "cpf": "11122233344", "campanha": "Alimento para Todos", "valor": 200.00, "data_doacao": "18/10/2026"},
    {"id_doacao": 4, "cpf": "11122233344", "campanha": "Natal Solidário", "valor": 120.00, "data_doacao": "25/10/2026"},
    {"id_doacao": 5, "cpf": "22233344455", "campanha": "Natal Solidário", "valor": 300.00, "data_doacao": "06/10/2026"},
    {"id_doacao": 6, "cpf": "22233344455", "campanha": "Alimento para Todos", "valor": 95.00, "data_doacao": "14/10/2026"},
    {"id_doacao": 7, "cpf": "22233344455", "campanha": "Agasalho 2026", "valor": 60.00, "data_doacao": "21/10/2026"},
    {"id_doacao": 8, "cpf": "33344455566", "campanha": "Alimento para Todos", "valor": 250.00, "data_doacao": "08/10/2026"},
    {"id_doacao": 9, "cpf": "33344455566", "campanha": "Natal Solidário", "valor": 180.00, "data_doacao": "16/10/2026"},
    {"id_doacao": 10, "cpf": "33344455566", "campanha": "Agasalho 2026", "valor": 110.00, "data_doacao": "22/10/2026"},
    {"id_doacao": 11, "cpf": "44455566677", "campanha": "Agasalho 2026", "valor": 75.00, "data_doacao": "09/10/2026"},
    {"id_doacao": 12, "cpf": "44455566677", "campanha": "Alimento para Todos", "valor": 140.00, "data_doacao": "17/10/2026"},
    {"id_doacao": 13, "cpf": "44455566677", "campanha": "Natal Solidário", "valor": 500.00, "data_doacao": "24/10/2026"},
    {"id_doacao": 14, "cpf": "55566677788", "campanha": "Alimento para Todos", "valor": 130.00, "data_doacao": "10/10/2026"},
    {"id_doacao": 15, "cpf": "55566677788", "campanha": "Agasalho 2026", "valor": 90.00, "data_doacao": "19/10/2026"},
    {"id_doacao": 16, "cpf": "55566677788", "campanha": "Natal Solidário", "valor": 220.00, "data_doacao": "26/10/2026"},
]


def createCollections(drop_if_exists: bool = False):
    """
    Conecta ao MongoDB, verifica as coleções existentes e cria as coleções
    'doadores' e 'doacoes' (mesmos nomes das tabelas do projeto da C2).
    """
    mongo.connect()
    try:
        existing_collections = mongo.db.list_collection_names()
        for collection in LIST_OF_COLLECTIONS:
            if collection in existing_collections:
                if drop_if_exists:
                    mongo.db.drop_collection(collection)
                    logger.warning(f"Collection '{collection}' dropped!")
                    mongo.db.create_collection(collection)
                    logger.warning(f"Collection '{collection}' created!")
            else:
                mongo.db.create_collection(collection)
                logger.warning(f"Collection '{collection}' created!")
    finally:
        mongo.close()


def insert_many(data: list, collection: str):
    """
    Insere múltiplos documentos em uma coleção do MongoDB.
    """
    if not data:
        logger.warning(f"No records to insert into '{collection}'.")
        return
    mongo.connect()
    try:
        mongo.db[collection].insert_many(data)
    finally:
        mongo.close()


def extract_and_insert():
    """
    Atende ao Item 4 do Edital da C3:
      I.   Conecta ao banco de dados relacional Oracle
      II.  Consulta cada tabela existente referente ao projeto da C2 (DOADORES e DOACOES)
      III. Conecta ao banco de dados não relacional MongoDB
      IV.  Utiliza as coleções com o mesmo nome das tabelas da C2
      V.   Cria os documentos nas referidas coleções a partir dos registros pré-cadastrados
    """
    from conexion.oracle_queries import OracleQueries

    oracle = OracleQueries()
    oracle.connect()
    try:
        sql = "select * from {table}"
        for collection in LIST_OF_COLLECTIONS:
            df = oracle.sqlToDataFrame(sql.format(table=collection))
            logger.warning(f"Data extracted from Oracle table '{collection}' ({len(df)} rows)")

            if df.empty:
                continue

            if collection == "doadores":
                df["cpf"] = df["cpf"].astype(str)

            if collection == "doacoes":
                df["id_doacao"] = df["id_doacao"].astype(int)
                df["cpf"] = df["cpf"].astype(str)
                df["valor"] = df["valor"].astype(float)
                df["data_doacao"] = pd.to_datetime(df["data_doacao"]).dt.strftime("%d/%m/%Y")

            records = list(json.loads(df.T.to_json()).values())
            logger.warning(f"Data converted to JSON documents for '{collection}'")
            insert_many(data=records, collection=collection)
            logger.warning(f"Documents generated at '{collection}' collection")
    finally:
        oracle.close()


def insert_sample_data():
    """
    Popula diretamente as coleções do MongoDB com os registros de exemplo da C2
    (útil quando executado com a flag --sample em ambiente sem o banco Oracle ativo).
    """
    insert_many(data=[dict(d) for d in SAMPLE_DOADORES], collection="doadores")
    logger.warning(f"Inserted {len(SAMPLE_DOADORES)} sample documents into 'doadores'")
    insert_many(data=[dict(d) for d in SAMPLE_DOACOES], collection="doacoes")
    logger.warning(f"Inserted {len(SAMPLE_DOACOES)} sample documents into 'doacoes'")


if __name__ == "__main__":
    logging.warning("Starting MongoDB collection creation and data migration...")
    createCollections(drop_if_exists=True)

    if "--sample" in sys.argv:
        logging.warning("Mode '--sample' selected: inserting C2 sample documents directly into MongoDB...")
        insert_sample_data()
    else:
        extract_and_insert()

    logging.warning("End")
