class ServiceError(Exception):
    """Exceção base para erros em serviços."""

    def __init__(self, message="Ocorreu um erro no serviço") -> None:
        """Inicializa a exceção base do serviço.

        Args:
            message (str, optional): Mensagem de erro explicativa. Por padrão é "Ocorreu um erro".
            errors (dict, optional): Dicionário com erros detalhados. Por padrão é None.
        """
        self.message = message
        super().__init__(self.message)


class DataValidationError(ServiceError):
    """Exceção levantada para erros de validação de dados.

    Esta exceção é levantada quando os dados de entrada falham na validação,
    como formatos inválidos, campos obrigatórios ausentes ou
    valores que não atendem às regras de negócio.
    """

    def __init__(
        self,
        mensagem: str,
        campo: str,
    ) -> None:
        """Inicializa uma exceção de erro de validação de dados.

        Args:
            mensagem (str): Descrição detalhada do erro de validação.
            campo (str): Campo onde ocorreu o erro.
        """
        self.campo = campo
        self.mensagem = mensagem
        super().__init__(self.mensagem)

    def as_dict(self) -> dict[str, str]:
        """Devolve o erro como um dicionário para respostas da API.

        Returns:
            dict[str, str]: Um dicionário contendo a mensagem de erro, formatado
                para uso em respostas de API.
        """
        if self.campo:
            return {self.campo: self.mensagem}
        return {"erro": self.mensagem}


class DatabaseOperationError(ServiceError):
    """Exceção levantada para erros de operação de base de dados.

    Esta exceção é levantada quando operações de base de dados falham,
    como violações de restrição, problemas de conexão ou
    outros erros relacionados à base de dados.
    """

    def __init__(self, message: str, operation: str | None = None) -> None:
        """Inicializa uma exceção de erro de operação de base de dados.

        Args:
            message (str): Descrição detalhada do erro de base de dados.
            operation (str | None, optional): Nome da operação que falhou. Por padrão é None.
        """
        self.operation = operation
        if operation:
            self.message = f"Operação de base de dados '{operation}' falhou: {message}"
        else:
            self.message = f"Operação de base de dados falhou: {message}"
        super().__init__(self.message)

    def as_dict(self) -> dict[str, str]:
        """Devolve o erro como um dicionário para respostas da API.

        Returns:
            dict[str, str]: Um dicionário contendo a mensagem de erro, formatado
                 para uso em respostas de API.
        """
        return {"erro_base_dados": self.message}


class ResourceNotFoundError(ServiceError):
    """Exceção levantada quando um recurso solicitado não é encontrado.

    Esta exceção é levantada ao tentar recuperar, atualizar
    ou excluir um recurso que não existe na base de dados.
    """

    def __init__(self, tipo_recurso: str, id_recurso: int | str | None = None) -> None:
        """Inicializa uma exceção de recurso não encontrado.

        Args:
            tipo_recurso (str): Tipo de recurso que não foi encontrado
            id_recurso (int | str | None, optional): Identificador do recurso não encontrado.
                                                    Por padrão é None.
        """
        self.tipo_recurso = tipo_recurso
        self.id_recurso = id_recurso

        if id_recurso:
            self.message = f"{tipo_recurso} com id {id_recurso} não encontrado"
        else:
            self.message = f"{tipo_recurso} não encontrado"

        super().__init__(self.message)

    def as_dict(self) -> dict[str, str]:
        """Devolve o erro como um dicionário para respostas da API.

        Returns:
            dict[str, str]: Um dicionário contendo a mensagem de erro, formatado
                 para uso em respostas de API.
        """
        return {"nao_encontrado": self.message}


class AuthorizationError(ServiceError):
    """Exceção levantada para erros relacionados à autorização.

    Esta exceção é levantada quando um utilizador tenta uma operação
    que não está autorizado a executar.
    """

    def __init__(self, action: str | None = None) -> None:
        """Inicializa uma exceção de erro de autorização.

        Args:
            action (str | None, optional): Ação que o utilizador tentou executar sem autorização.
                                            Por definição é None.
        """
        self.action = action

        if action:
            self.message = f"Não autorizado a realizar a ação: {action}"
        else:
            self.message = "Não autorizado"

        super().__init__(self.message)

    def as_dict(self) -> dict[str, str]:
        """Devolve o erro como um dicionário para respostas da API.

        Returns:
            dict[str, str]: Um dicionário contendo a mensagem de erro, formatado
                 para uso em respostas de API.
        """
        return {"erro_autorizacao": self.message}


class ValidacaoError(Exception):
    """Exceção customizada lançada pelas funções de serviço quando a validação falha.

    Esta exceção é utilizada para sinalizar que um ou mais dados fornecidos
    a uma função de serviço não passaram nas regras de validação (tipicamente
    implementadas através de um formulário Django).
    """

    def __init__(self, errors_dict: dict[str, dict[str, dict[str, str]]]) -> None:
        """Inicializa a exceção ValidacaoError.

        Args:
            errors_dict (dict[str, dict[str, dict[str, str]]]): O dicionário contendo os
                        detalhes dos erros de validação.
        """
        self.errors_dict = errors_dict
        super().__init__()
