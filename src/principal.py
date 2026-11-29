from utils import config
from utils.splash_screen import SplashScreen
from reports.relatorios import Relatorio
from controller.controller_doador import Controller_Doador
from controller.controller_doacao import Controller_Doacao

tela_inicial = SplashScreen()
relatorio = Relatorio()
ctrl_doador = Controller_Doador()
ctrl_doacao = Controller_Doacao()


def ler_opcao(mensagem: str) -> int:
    """
    Lê uma opção numérica do menu protegendo contra entradas não numéricas (ValueError).
    Retorna -1 caso o valor digitado não seja um inteiro válido.
    """
    try:
        return int(input(mensagem).strip())
    except ValueError:
        return -1


def menu_relatorios():
    """
    Exibe o submenu de relatórios continuamente até que o usuário escolha '0 - Voltar'
    (Requisitos 6.f e 7.a do edital).
    """
    while True:
        print(config.MENU_RELATORIOS)
        opcao_relatorio = ler_opcao("Escolha uma opção [0-3]: ")
        config.clear_console(1)

        if opcao_relatorio == 0:
            return
        elif opcao_relatorio == 1:
            relatorio.get_relatorio_arrecadacao_por_campanha()
            config.clear_console(1)
        elif opcao_relatorio == 2:
            relatorio.get_relatorio_doacoes()
            config.clear_console(1)
        elif opcao_relatorio == 3:
            relatorio.get_relatorio_doadores()
            config.clear_console(1)
        else:
            print("Opção de relatório inválida! Escolha um número entre 0 e 3.")
            config.clear_console(1)


def menu_inserir():
    """
    Exibe o submenu de entidades para inserção de documentos (Requisito 7.b).
    """
    while True:
        print(config.MENU_ENTIDADES)
        opcao_inserir = ler_opcao("Escolha uma opção [0-2]: ")
        config.clear_console(1)

        if opcao_inserir == 0:
            return False
        elif opcao_inserir == 1:
            ctrl_doador.inserir_doador()
            return True
        elif opcao_inserir == 2:
            ctrl_doacao.inserir_doacao()
            return True
        else:
            print("Entidade inválida! Escolha 1 (DOADORES), 2 (DOAÇÕES) ou 0 (Voltar).")
            config.clear_console(1)


def menu_atualizar():
    """
    Exibe o submenu de entidades para atualização de documentos (Requisito 7.d).
    """
    while True:
        print(config.MENU_ENTIDADES)
        opcao_atualizar = ler_opcao("Escolha uma opção [0-2]: ")
        config.clear_console(1)

        if opcao_atualizar == 0:
            return
        elif opcao_atualizar == 1:
            ctrl_doador.atualizar_doador()
            return
        elif opcao_atualizar == 2:
            ctrl_doacao.atualizar_doacao()
            return
        else:
            print("Entidade inválida! Escolha 1 (DOADORES), 2 (DOAÇÕES) ou 0 (Voltar).")
            config.clear_console(1)


def menu_excluir():
    """
    Exibe o submenu de entidades para exclusão de documentos (Requisito 7.c).
    """
    while True:
        print(config.MENU_ENTIDADES)
        opcao_excluir = ler_opcao("Escolha uma opção [0-2]: ")
        config.clear_console(1)

        if opcao_excluir == 0:
            return False
        elif opcao_excluir == 1:
            ctrl_doador.excluir_doador()
            return True
        elif opcao_excluir == 2:
            ctrl_doacao.excluir_doacao()
            return True
        else:
            print("Entidade inválida! Escolha 1 (DOADORES), 2 (DOAÇÕES) ou 0 (Voltar).")
            config.clear_console(1)


def run():
    print(tela_inicial.get_updated_screen())
    config.clear_console()

    while True:
        print(config.MENU_PRINCIPAL)
        opcao = ler_opcao("Escolha uma opção [1-5]: ")
        config.clear_console(1)

        if opcao == 1:  # Relatórios
            menu_relatorios()

        elif opcao == 2:  # Inserir Documentos
            alterou = menu_inserir()
            config.clear_console(1)
            if alterou:
                print(tela_inicial.get_updated_screen())
                config.clear_console()

        elif opcao == 3:  # Atualizar Documentos
            menu_atualizar()
            config.clear_console(1)

        elif opcao == 4:  # Remover Documentos
            alterou = menu_excluir()
            config.clear_console(1)
            if alterou:
                print(tela_inicial.get_updated_screen())
                config.clear_console()

        elif opcao == 5:  # Sair
            print(tela_inicial.get_updated_screen())
            config.clear_console(2)
            print("Obrigado por utilizar o Sistema de Doações para ONG!")
            break

        else:
            print("Opção incorreta! Digite um número entre 1 e 5.")
            config.clear_console(1)


if __name__ == "__main__":
    run()
