###########################################################################
# Sistema de Doações para ONG — Trabalho C3 (MongoDB)
# Responsável: Pedro Paulo
#
# Menus interativos da aplicação, contagem de documentos nas coleções do
# MongoDB (count_documents) e limpeza de console multiplataforma.
###########################################################################
MENU_PRINCIPAL = """Menu Principal
1 - Relatórios
2 - Inserir Documentos
3 - Atualizar Documentos
4 - Remover Documentos
5 - Sair
"""

MENU_RELATORIOS = """Relatórios
1 - Arrecadação por Campanha
2 - Doações Detalhadas
3 - Doadores
0 - Voltar
"""

MENU_ENTIDADES = """Entidades (Coleções)
1 - DOADORES
2 - DOAÇÕES
0 - Voltar
"""


def query_count(collection_name: str):
    """
    Realiza a contagem de documentos existentes em uma coleção do MongoDB
    e retorna um DataFrame com a coluna total_<collection_name>.
    """
    from conexion.mongo_queries import MongoQueries
    import pandas as pd

    mongo = MongoQueries()
    mongo.connect()
    try:
        my_collection = mongo.db[collection_name]
        total_documentos = my_collection.count_documents({})
    finally:
        mongo.close()

    df = pd.DataFrame({f"total_{collection_name}": [total_documentos]})
    return df


def clear_console(wait_time: int = 3):
    """
    Limpa o console após aguardar wait_time segundos.
    Compatível tanto com Linux ('clear') quanto com Windows ('cls').
    """
    import os
    from time import sleep

    sleep(wait_time)
    os.system("cls" if os.name == "nt" else "clear")
