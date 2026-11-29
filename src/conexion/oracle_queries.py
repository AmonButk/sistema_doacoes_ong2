###########################################################################
# Author: Howard Roatti
# Created: 02/09/2022
# Last Update: 03/09/2022
#
# Essa classe auxilia na conexão com o Banco de Dados Oracle
# Utilizada na C3 pelo script createCollectionsAndData.py para extrair os
# registros das tabelas da C2 (DOADORES e DOACOES) e migrá-los ao MongoDB.
###########################################################################
import json
import cx_Oracle
from pandas import DataFrame


class OracleQueries:

    def __init__(self, can_write: bool = False):
        self.can_write = can_write
        self.host = "localhost"
        self.port = 1521
        self.service_name = "XEPDB1"
        self.sid = "XE"

        with open("conexion/passphrase/authentication.oracle", "r") as f:
            self.user, self.passwd = f.read().strip().split(",")

    def __del__(self):
        if hasattr(self, "cur") and self.cur:
            self.close()

    def connectionString(self, in_container: bool = False):
        if not in_container:
            string_connection = cx_Oracle.makedsn(
                host=self.host, port=self.port, sid=self.sid
            )
        else:
            string_connection = cx_Oracle.makedsn(
                host=self.host, port=self.port, service_name=self.service_name
            )
        return string_connection

    def connect(self):
        self.conn = cx_Oracle.connect(
            user=self.user,
            password=self.passwd,
            dsn=self.connectionString(),
        )
        self.cur = self.conn.cursor()
        return self.cur

    def sqlToDataFrame(self, query: str) -> DataFrame:
        self.cur.execute(query)
        rows = self.cur.fetchall()
        return DataFrame(
            rows, columns=[col[0].lower() for col in self.cur.description]
        )

    def sqlToMatrix(self, query: str) -> tuple:
        self.cur.execute(query)
        rows = self.cur.fetchall()
        matrix = [list(row) for row in rows]
        columns = [col[0].lower() for col in self.cur.description]
        return matrix, columns

    def sqlToJson(self, query: str):
        self.cur.execute(query)
        columns = [col[0].lower() for col in self.cur.description]
        self.cur.rowfactory = lambda *args: dict(zip(columns, args))
        rows = self.cur.fetchall()
        return json.dumps(rows, default=str)

    def write(self, query: str):
        if not self.can_write:
            raise Exception("Can't write using this connection")
        self.cur.execute(query)
        self.conn.commit()

    def close(self):
        if hasattr(self, "cur") and self.cur:
            self.cur.close()
            self.cur = None

    def executeDDL(self, query: str):
        self.cur.execute(query)
