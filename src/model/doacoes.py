###########################################################################
# Sistema de Doações para ONG — Trabalho C3 (MongoDB)
# Responsável: Gabriel Ridolfi
# Classe de domínio da coleção 'doacoes'. A estrutura OO da C2 foi mantida:
# a Doacao guarda o OBJETO Doador (relacionamento 1:N), não só o CPF.
###########################################################################
from datetime import date
from typing import Union
from model.doadores import Doador


class Doacao:
    """
    Classe de domínio que representa a entidade DOACOES (coleção 'doacoes').
    Atende à Etapa 2 do edital: armazena uma instância de Doador (associação OO),
    e não apenas o CPF.
    """

    def __init__(
        self,
        id_doacao: int = None,
        doador: Doador = None,
        campanha: str = None,
        valor: float = None,
        data_doacao: Union[date, str] = None,
    ):
        self.set_id_doacao(id_doacao)
        self.set_doador(doador)
        self.set_campanha(campanha)
        self.set_valor(valor)
        self.set_data_doacao(data_doacao)

    def set_id_doacao(self, id_doacao: int):
        self.id_doacao = id_doacao

    def set_doador(self, doador: Doador):
        self.doador = doador

    def set_campanha(self, campanha: str):
        self.campanha = campanha

    def set_valor(self, valor: float):
        self.valor = valor

    def set_data_doacao(self, data_doacao: Union[date, str]):
        self.data_doacao = data_doacao

    def get_id_doacao(self) -> int:
        return self.id_doacao

    def get_doador(self) -> Doador:
        return self.doador

    def get_campanha(self) -> str:
        return self.campanha

    def get_valor(self) -> float:
        return self.valor

    def get_data_doacao(self) -> Union[date, str]:
        return self.data_doacao

    def _formata_valor(self) -> str:
        # Exibe o valor no padrão brasileiro, igual à C2: 1234.5 -> "1.234,50"
        if self.get_valor() is None:
            return "0,00"
        texto = f"{float(self.get_valor()):,.2f}"  # "1,234.50"
        return texto.replace(",", "X").replace(".", ",").replace("X", ".")

    def to_string(self) -> str:
        nome_doador = (
            self.get_doador().get_nome()
            if self.get_doador() is not None
            else "Não informado"
        )
        cpf_doador = (
            self.get_doador().get_cpf()
            if self.get_doador() is not None
            else "-"
        )
        data_fmt = self.get_data_doacao()
        if isinstance(data_fmt, date):
            data_fmt = data_fmt.strftime("%d/%m/%Y")
        valor_fmt = self._formata_valor()
        return (
            f"Doação: {self.get_id_doacao()} | "
            f"Doador: {nome_doador} (CPF: {cpf_doador}) | "
            f"Campanha: {self.get_campanha()} | "
            f"Valor: R$ {valor_fmt} | "
            f"Data: {data_fmt}"
        )
