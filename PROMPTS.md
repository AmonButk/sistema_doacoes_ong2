# Registro de Uso de Inteligência Artificial — Trabalho C3 (PROMPTS.md)

Este documento registra as interações com ferramentas de Inteligência Artificial realizadas pelos integrantes do grupo durante a migração do projeto **Sistema de Doações para ONG** do banco relacional Oracle (C2) para o banco não relacional **MongoDB** (C3), em conformidade com o edital da disciplina de Banco de Dados.

---

## Integrante: Amon

* **Prompt 1 (Configuração do Repositório C3 e Script de Migração Oracle → MongoDB):**
  > "Nosso grupo reutilizou o tema 'Sistema de Doações para ONG' da C2 (tabelas DOADORES e DOACOES no Oracle) para o trabalho da C3 com MongoDB, seguindo o repositório de exemplo `howardroatti/example_crud_mongo`. Como devemos estruturar o módulo de conexão `mongo_queries.py` (tratando caracteres especiais na senha com `quote_plus`) e o script `createCollectionsAndData.py` para atender ao Item 4 do edital (conectar ao Oracle, ler as tabelas da C2, conectar ao MongoDB, criar as coleções `doadores` e `doacoes` e inserir os documentos)?"
* **O que foi feito com a resposta:**
  Criamos o repositório `sistema_doacoes_ong2` a partir da estrutura do exemplo do professor, removemos os arquivos do tema antigo ("pedidos"), configuramos `src/conexion/mongo_queries.py` e `oracle_queries.py`, e implementamos `src/createCollectionsAndData.py` (com suporte tanto à migração direta das tabelas `DOADORES` e `DOACOES` do Oracle quanto à carga via flag `--sample`).

* **Prompt 2 (Integração do `principal.py` para o fluxo de Documentos no MongoDB):**
  > "Adapte o arquivo `src/principal.py` da C2 para o trabalho da C3 com MongoDB, mantendo os laços contínuos nos menus e submenus, atualização da Splash Screen após inserções e remoções e proteção contra entradas inválidas no console."
* **O que foi feito com a resposta:**
  Implementamos e testamos `src/principal.py` integrando `SplashScreen`, `Relatorio`, `Controller_Doador` e `Controller_Doacao`.

---

## Integrante: Gabriel

* **Prompt 1 (Adaptação do `Controller_Doador` de SQL/Oracle para PyMongo):**
  > "Na C2 tínhamos as classes `Doador` e `Doacao` em `src/model/` e a classe `Controller_Doador` em `src/controller/controller_doador.py` usando SQL no Oracle. Para a C3 precisamos manter a mesma estrutura orientada a objetos (onde `Doacao` armazena uma instância de `Doador`), mas substituir todos os comandos SQL pelos métodos nativos do PyMongo (`insert_one`, `update_one`, `delete_one`, `delete_many`, `find`, `find_one` e `count_documents`) usando `MongoQueries`. Como implementar a verificação de integridade referencial do item 7.c.5.i do edital ao excluir um doador que possui doações na coleção `doacoes`?"
* **O que foi feito com a resposta:**
  Mantivemos as classes `Doador` e `Doacao` com seus getters, setters e `to_string()`, e reescrevemos `controller_doador.py` utilizando PyMongo. Na exclusão (`excluir_doador`), implementamos a verificação com `self.mongo.db["doacoes"].count_documents({"cpf": cpf})`: quando há doações filhas, o sistema informa a quantidade e pergunta se o usuário deseja excluir também as doações vinculadas (`delete_many` na coleção `doacoes` seguido de `delete_one` em `doadores`) ou cancelar.

* **Prompt 2 (Revisão, Validação dos Campos e Formatação nas Classes Model e Controller):**
  > "Agora temos o trabalho da C3 pra fazer, quero que você olhe o repositório `sistema_doacoes_ong2` e revise/complete a minha parte (`model/doadores.py`, `model/doacoes.py` e `controller/controller_doador.py`), garantindo que as validações e a formatação sigam o mesmo padrão da C2 e testando o fluxo completo."
* **O que foi feito com a resposta:**
  Revisamos e aprimoramos `src/model/doadores.py`, `src/model/doacoes.py` (adicionando `_formata_valor()` para exibir valores monetários no padrão brasileiro `R$ 1.234,50`) e `src/controller/controller_doador.py` (normalização de CPF extraindo apenas os 11 dígitos numéricos, validação de tamanho máximo herdado das colunas da C2, exibição do registro atual antes da atualização e substituição de `NaN`/`None` por `"-"` na listagem do DataFrame), validando todas as operações com testes automatizados em memória (`mongomock`).

---

## Integrante: Maria Vitória

* **Prompt 1 (Implementação do `Controller_Doacao` no MongoDB sem Sequence do Oracle):**
  > "Na C2 usávamos a sequence `DOACOES_ID_DOACAO_SEQ.NEXTVAL` em um bloco PL/SQL para gerar o `id_doacao` ao inserir uma nova doação. Como podemos gerar o próximo `id_doacao` sequencial no MongoDB usando PyMongo e validar se o CPF do doador existe na coleção `doadores` antes de inserir ou atualizar uma doação em `controller_doacao.py`?"
* **O que foi feito com a resposta:**
  Implementamos o método `_proximo_id_doacao()` em `src/controller/controller_doacao.py` utilizando um pipeline de agregação com `$group` (`"$max": "$id_doacao"`) e `$project` (`"$add": ["$max_id", 1]`), retornando `1` caso a coleção esteja vazia. Também adaptamos `inserir_doacao`, `atualizar_doacao`, `excluir_doacao` e `listar_doacoes` (usando `$lookup` com `doadores`) com validação de CPF e laços de repetição exigidos no edital.

* **Prompt 2 (Padronização das Validações com os Limites da C2 e Normalização de CPF):**
  > "Revise o arquivo `src/controller/controller_doacao.py` no repositório `sistema_doacoes_ong2` para manter as mesmas restrições de tamanho e valor que tínhamos na tabela `DOACOES` da C2 (`CAMPANHA VARCHAR2(60)` e `VALOR NUMBER(10,2)`), normalizar a leitura do CPF do doador extraindo apenas dígitos e exibir o documento atual antes da atualização."
* **O que foi feito com a resposta:**
  Adicionamos as constantes `TAMANHO_MAX_CAMPANHA = 60` e `VALOR_MAXIMO_DOACAO = 99999999.99` em `src/controller/controller_doacao.py`, criamos o método `_ler_cpf_doador()` para aceitar CPFs digitados com pontuação ou espaços, passamos a exibir o registro atual antes de solicitar os novos dados em `atualizar_doacao()` e adicionamos tratamento para valores ausentes na listagem e na reconstrução do objeto `Doacao`.

---

## Integrante: Pedro Paulo

* **Prompt 1 (Relatórios com Aggregation Pipeline no MongoDB — `$group` e `$lookup`):**
  > "No trabalho da C3 com MongoDB, o item 7.a do edital pede dois relatórios obrigatórios em `src/reports/relatorios.py`: (i) uma consulta realizando sumarização/agrupamento e (ii) uma consulta com junção de coleções. Como converter nossos relatórios da C2 (Arrecadação por Campanha e Doações Detalhadas) de SQL para Aggregation Pipeline do MongoDB no PyMongo?"
* **O que foi feito com a resposta:**
  Implementamos `src/reports/relatorios.py` com três relatórios usando PyMongo e `pandas.DataFrame`:
  1. `get_relatorio_arrecadacao_por_campanha()`: pipeline `aggregate` com `$group` (calculando `qtd_doacoes` via `$sum: 1`, `total_arrecadado` via `$sum: "$valor"` e `media` via `$avg: "$valor"`), `$project` e `$sort` decrescente.
  2. `get_relatorio_doacoes()`: pipeline `aggregate` com `$lookup` unindo `doacoes` e `doadores` pelo campo `cpf`, seguido de `$unwind`, `$project` e `$sort`.
  3. `get_relatorio_doadores()`: consulta `find` ordenada por nome.

* **Prompt 2 (Contagem de Documentos na Splash Screen e Menus em `config.py`):**
  > "Como adaptar a função de contagem da Splash Screen (`config.py` e `splash_screen.py`) para contar o número de documentos existentes nas coleções `doadores` e `doacoes` no MongoDB ao iniciar o programa (item 6.c do edital)?"
* **O que foi feito com a resposta:**
  Implementamos `query_count(collection_name)` em `src/utils/config.py` utilizando `mongo.db[collection_name].count_documents({})` e atualizamos `src/utils/splash_screen.py` para exibir o total de documentos de `doadores` e `doacoes`.

---

## Integrante: Ricardo

* **Prompt 1 (Documentação de Execução e Checklist do Edital C3):**
  > "Analise o edital do Trabalho C3 (MongoDB) do Prof. Howard Roatti e estruture o `README.md` explicando passo a passo como executar o projeto no ambiente Linux da disciplina (incluindo verificação do serviço `mongod`, configuração de credenciais em `authentication.mongo` e `authentication.oracle`, execução do script de migração `createCollectionsAndData.py` e inicialização do `principal.py`), além de um roteiro para o vídeo demonstrativo."
* **O que foi feito com a resposta:**
  Estruturamos o `README.md` completo com instruções para Linux, mantivemos os diagramas relacionais exportados em PDF, PNG e Mermaid na pasta `diagrams/`, organizamos o registro de prompts em `PROMPTS.md` e realizamos os testes de ponta a ponta na VM para gravação do vídeo demonstrativo.
