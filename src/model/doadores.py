###########################################################################
# Sistema de Doações para ONG — Trabalho C3 (MongoDB)
# Responsável: Gabriel Ridolfi
# Classe de domínio da coleção 'doadores' (mesma estrutura da C2:
# atributos cpf, nome, email e telefone com getters, setters e to_string()).
###########################################################################
class Doador:
    """
    Classe de domínio que representa a entidade DOADORES (coleção 'doadores').
    Mantém a mesma estrutura orientada a objetos definida na C2.
    """

    def __init__(
        self,
        cpf: str = None,
        nome: str = None,
        email: str = None,
        telefone: str = None,
    ):
        self.set_cpf(cpf)
        self.set_nome(nome)
        self.set_email(email)
        self.set_telefone(telefone)

    def set_cpf(self, cpf: str):
        self.cpf = cpf

    def set_nome(self, nome: str):
        self.nome = nome

    def set_email(self, email: str):
        self.email = email

    def set_telefone(self, telefone: str):
        self.telefone = telefone

    def get_cpf(self) -> str:
        return self.cpf

    def get_nome(self) -> str:
        return self.nome

    def get_email(self) -> str:
        return self.email

    def get_telefone(self) -> str:
        return self.telefone

    def to_string(self) -> str:
        email_fmt = self.get_email() if self.get_email() else "-"
        tel_fmt = self.get_telefone() if self.get_telefone() else "-"
        return (
            f"CPF: {self.get_cpf()} | "
            f"Nome: {self.get_nome()} | "
            f"Email: {email_fmt} | "
            f"Telefone: {tel_fmt}"
        )
