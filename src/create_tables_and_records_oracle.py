from conexion.oracle_queries import OracleQueries


def create_tables(query: str):
    list_of_commands = query.split(";")
    oracle = OracleQueries(can_write=True)
    oracle.connect()
    try:
        for command in list_of_commands:
            cmd = command.strip()
            if len(cmd) > 0:
                try:
                    oracle.executeDDL(cmd)
                    print(f"Executado DDL: {cmd[:60]}...")
                except Exception as e:
                    print(f"Aviso DDL ({cmd[:40]}...): {e}")
    finally:
        oracle.close()


def generate_records(query: str):
    list_of_commands = query.split(";")
    oracle = OracleQueries(can_write=True)
    oracle.connect()
    try:
        for command in list_of_commands:
            cmd = command.strip()
            # Remove linhas de comentario iniciais antes do comando SQL
            lines = [ln for ln in cmd.splitlines() if not ln.strip().startswith("--")]
            clean_cmd = "\n".join(lines).strip()
            if len(clean_cmd) > 0 and clean_cmd.upper() != "COMMIT":
                oracle.write(clean_cmd)
                print(f"Inserido registro: {clean_cmd[:60]}...")
    finally:
        oracle.close()


def run():
    with open("../sql/create_tables_doacoes.sql", "r", encoding="utf-8") as f:
        query_create = f.read()
    print("Criando tabelas da C2 no Oracle...")
    create_tables(query=query_create)

    with open("../sql/inserting_samples_records.sql", "r", encoding="utf-8") as f:
        query_records = f.read()
    print("Inserindo registros de exemplo da C2 no Oracle...")
    generate_records(query=query_records)
    print("Tabelas e registros da C2 criados com sucesso no Oracle!")


if __name__ == "__main__":
    run()
