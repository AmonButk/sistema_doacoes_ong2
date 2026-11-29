# Sistema de Doações para ONG — CRUD em Python com MongoDB (Trabalho C3)

Aplicação em **Python 3 + MongoDB** desenvolvida para a disciplina de **Banco de Dados** (Prof. M.Sc. Howard Roatti — Semestre 2026/2), dando continuidade ao projeto **Sistema de Doações para ONG** construído na C2 (Oracle) e migrando a persistência e os relatórios para o banco de dados não relacional **MongoDB** (utilizando `pymongo` puro, sem ODM/ORM), com base no repositório de exemplo [`howardroatti/example_crud_mongo`](https://github.com/howardroatti/example_crud_mongo).

---

## Integrantes do Grupo

| Nome | Responsabilidade na C3 (MongoDB) |
| :--- | :--- |
| **Amon** | Configuração do repositório, conexões (`mongo_queries.py` / `oracle_queries.py`), script de migração Oracle → MongoDB (`createCollectionsAndData.py`) e integração do `principal.py` |
| **Gabriel** | Classes de domínio (`Doador`, `Doacao`) e controladora `controller_doador.py` no MongoDB (incluindo verificação de FK e exclusão em cascata na coleção `doacoes`) |
| **Maria Vitória** | Controladora `controller_doacao.py` no MongoDB (geração sequencial de `id_doacao` via `$max + 1`, validação de doador e CRUD com PyMongo) |
| **Pedro Paulo** | Relatórios no MongoDB com Aggregation Pipeline (`$group` e `$lookup` em `relatorios.py`), menus (`config.py`) e `splash_screen.py` (`count_documents`) |
| **Ricardo** | Diagrama relacional (`diagrams/`), documentação de execução no Linux (`README.md`), registro de prompts (`PROMPTS.md`), vídeo demonstrativo e testes na VM |

## Vídeo Demonstrativo (YouTube)
- Link do vídeo (C3 — MongoDB): _[Inserir link público ou não listado do YouTube aqui antes da entrega]_
- Link de referência do vídeo anterior (C2 — Oracle): https://youtu.be/y5SLDczoaH4

---

## Modelo Relacional e Coleções no MongoDB

O diagrama lógico/relacional encontra-se no diretório [`diagrams/`](diagrams/):
- [`DIAGRAMA_RELACIONAL_DOACOES.pdf`](diagrams/DIAGRAMA_RELACIONAL_DOACOES.pdf)
- [`DIAGRAMA_RELACIONAL_DOACOES.png`](diagrams/DIAGRAMA_RELACIONAL_DOACOES.png)
- [`DIAGRAMA_RELACIONAL_DOACOES.mmd`](diagrams/DIAGRAMA_RELACIONAL_DOACOES.mmd)

```mermaid
erDiagram
    DOADORES {
        VARCHAR2_11 CPF PK "NOT NULL"
        VARCHAR2_100 NOME "NOT NULL"
        VARCHAR2_100 EMAIL "NULL"
        VARCHAR2_15 TELEFONE "NULL"
    }

    DOACOES {
        NUMBER ID_DOACAO PK "NOT NULL (sequence)"
        VARCHAR2_11 CPF FK "NOT NULL"
        VARCHAR2_60 CAMPANHA "NOT NULL"
        NUMBER_10_2 VALOR "NOT NULL, > 0"
        DATE DATA_DOACAO "NOT NULL"
    }

    DOADORES ||--o{ DOACOES : "realiza"
```

As duas tabelas da C2 foram mapeadas para **2 coleções com relacionamento `1:N`** no banco `labdatabase` do MongoDB:

1. **`doadores`**:
   - `cpf` (`str` — Chave Primária, 11 dígitos, obrigatório)
   - `nome` (`str` — obrigatório)
   - `email` (`str` — opcional)
   - `telefone` (`str` — opcional)
2. **`doacoes`**:
   - `id_doacao` (`int` — Chave Primária gerada via `$max + 1` no MongoDB)
   - `cpf` (`str` — Chave Estrangeira referenciando `doadores.cpf`, obrigatório)
   - `campanha` (`str` — obrigatório)
   - `valor` (`float` — obrigatório, `> 0`)
   - `data_doacao` (`str` — formato `DD/MM/AAAA`, obrigatório)

---

## Estrutura do Projeto

```text
├── diagrams/
│   ├── DIAGRAMA_RELACIONAL_DOACOES.mmd
│   ├── DIAGRAMA_RELACIONAL_DOACOES.pdf
│   └── DIAGRAMA_RELACIONAL_DOACOES.png
├── sql/
│   ├── create_tables_doacoes.sql        # DDL de referência da C2 (Oracle)
│   └── inserting_samples_records.sql    # Carga inicial de referência da C2 (Oracle)
├── src/
│   ├── conexion/
│   │   ├── mongo_queries.py             # Conexão com o MongoDB (localhost:27017 / labdatabase)
│   │   ├── oracle_queries.py            # Conexão com o Oracle (usada na migração C2 -> C3)
│   │   └── passphrase/
│   │       ├── authentication.mongo     # Credenciais do MongoDB (usuario,senha)
│   │       └── authentication.oracle    # Credenciais do Oracle (usuario,senha)
│   ├── model/
│   │   ├── doadores.py                  # Classe Doador (getters, setters, to_string)
│   │   └── doacoes.py                   # Classe Doacao (guarda instância de Doador)
│   ├── controller/
│   │   ├── controller_doador.py         # CRUD MongoDB de doadores + exclusão em cascata opcional
│   │   └── controller_doacao.py         # CRUD MongoDB de doações + validação de FK do doador
│   ├── reports/
│   │   └── relatorios.py                # Relatórios com aggregate ($group e $lookup)
│   ├── utils/
│   │   ├── config.py                    # Menus, contagem (count_documents) e limpeza de tela
│   │   └── splash_screen.py             # Splash Screen com totais das coleções
│   ├── create_tables_and_records_oracle.py # (Opcional) Recria tabelas/dados da C2 no Oracle
│   ├── createCollectionsAndData.py      # Script oficial C3: migra Oracle -> MongoDB (ou --sample)
│   ├── principal.py                     # Ponto de entrada principal (menus interativos)
│   └── requirements.txt                 # Dependências Python
├── LICENSE
├── PROMPTS.md                           # Registro de prompts utilizados pelo grupo
└── README.md
```

---

## Como Executar no Ambiente Linux (VM da Disciplina)

### 1. Pré-requisitos
Certifique-se de que os serviços do **MongoDB** (e do **Oracle XE**, caso vá migrar os registros diretamente das tabelas da C2) estejam ativos no Linux:

```bash
sudo systemctl status mongod
# Caso não esteja iniciado:
sudo systemctl start mongod
```

Verifique as credenciais nos arquivos:
- `src/conexion/passphrase/authentication.mongo` (padrão da VM: `labdatabase,labDatabase2022`)
- `src/conexion/passphrase/authentication.oracle` (padrão da VM: `labdatabase,labDatabase2022`)

> **Observação para VM antiga (container Oracle):** caso o Oracle utilize `service_name='XEPDB1'` em vez de `sid='XE'`, altere em `src/conexion/oracle_queries.py` a chamada `dsn=self.connectionString()` para `dsn=self.connectionString(in_container=True)`.

### 2. Instalar as dependências Python
Entre na pasta `src/` e instale os pacotes listados em `requirements.txt`:

```bash
cd src
pip install -r requirements.txt
```

### 3. Criar as coleções e importar os documentos no MongoDB

#### Opção A — Fluxo Oficial da C3 (Migrando do Oracle da C2 para o MongoDB — Item 4 do Edital)
Caso as tabelas `DOADORES` e `DOACOES` da C2 ainda não estejam criadas no Oracle da VM, crie-as primeiro com:
```bash
python create_tables_and_records_oracle.py
```

Em seguida, execute o script que conecta ao **Oracle**, extrai os registros de `DOADORES` e `DOACOES`, conecta ao **MongoDB**, cria as coleções `doadores` e `doacoes` e insere os documentos:
```bash
python createCollectionsAndData.py
```

#### Opção B — Carga Direta no MongoDB (Sem depender do Oracle ativo)
Caso deseje criar as coleções e popular os documentos de exemplo diretamente no MongoDB:
```bash
python createCollectionsAndData.py --sample
```

### 4. Executar o Sistema Principal
Ainda dentro da pasta `src/`, inicie a aplicação:

```bash
python principal.py
```

---

## Funcionalidades Implementadas

1. **Splash Screen Dinâmica (`splash_screen.py`)**:
   - Exibe nome do sistema, integrantes do grupo, disciplina, semestre (`2026/2`), professor e a contagem em tempo real de documentos nas coleções `doadores` e `doacoes` via `count_documents({})`.
2. **Relatórios (`reports/relatorios.py`)**:
   - **Arrecadação por Campanha (Sumarização)**: `aggregate` com `$group` (`$sum`, `$avg`), `$project` e `$sort` decrescente pelo total arrecadado.
   - **Doações Detalhadas (Junção de Coleções)**: `aggregate` com `$lookup` entre `doacoes` e `doadores`, `$unwind`, `$project` e `$sort`.
   - **Doadores Cadastrados**: `find` ordenado alfabeticamente por `nome`.
3. **Inserir Documentos**:
   - `insert_one` em `doadores` (impedindo CPF duplicado) e em `doacoes` (validando existência prévia do doador no MongoDB e gerando `id_doacao` sequencial via `$max + 1`).
4. **Atualizar Documentos**:
   - Lista os documentos existentes, valida a chave primária, executa `update_one` com `$set`, recarrega o documento e exibe o `to_string()` atualizado.
5. **Remover Documentos com Integridade Referencial**:
   - Pede confirmação antes de excluir.
   - Na exclusão de um **Doador**, verifica com `count_documents({"cpf": cpf})` se existem documentos filhos na coleção `doacoes`. Caso existam, informa a quantidade e pergunta se o usuário deseja remover também as doações vinculadas (`delete_many` nas filhas + `delete_one` no doador) ou cancelar a operação.
