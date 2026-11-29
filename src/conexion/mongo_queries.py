import pymongo
from urllib.parse import quote_plus


class MongoQueries:
    """
    Classe auxiliar para conexão com o Banco de Dados Não Relacional MongoDB.
    Baseada no repositório de referência: howardroatti/example_crud_mongo
    """

    def __init__(self):
        self.host = "localhost"
        self.port = 27017
        self.service_name = "labdatabase"

        with open("conexion/passphrase/authentication.mongo", "r") as f:
            self.user, self.passwd = f.read().strip().split(",")

    def __del__(self):
        if hasattr(self, "mongo_client"):
            self.close()

    def connect(self):
        self.mongo_client = pymongo.MongoClient(
            f"mongodb://{self.user}:{quote_plus(self.passwd)}@{self.host}:{self.port}/"
        )
        self.db = self.mongo_client[self.service_name]

    def close(self):
        if hasattr(self, "mongo_client"):
            self.mongo_client.close()
