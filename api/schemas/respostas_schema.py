from typing import Any

from ninja import Schema


class ErroRespostaSchema(Schema):
    """Esquema genérico para respostas contendo uma mensagem simples de 'erro' (ex: 404, 500)."""

    erro: str = "Ocorreu um erro"


class UnauthorizedRespostaSchema(Schema):
    """Esquema para erros de autorização 401."""

    detail: str = "Unauthorized"


class ErroValidacaoRespostaSchema(Schema):
    """Esquema para erros de validação 422. Mapeia nomes de campos para mensagens de erro."""

    erros: dict[str, dict[str, dict[str, str]]] = {  # noqa: RUF012
        "modelo_1": {
            "campo_1": {"message": "Ocorreu um erro", "code": "codigo_erro"},
            "campo_2": {"message": "Ocorreu um erro", "code": "codigo_erro"},
        },
        "modelo_2": {
            "campo_3": {"message": "Ocorreu um erro", "code": "codigo_erro"},
        },
    }


class SucessoRespostaSchema(Schema):
    """Esquema para respostas de sucesso que contém uma mensagem informativa."""

    mensagem: str = "Pedido feito com sucesso"


class CriarContaRespostaSchema(Schema):
    """Esquema para a resposta de criação de conta, contendo a URL de redirecionamento."""

    criar_conta_url: str = "https://example.com/signup"


class AuthCallbackRespostaSchema(Schema):
    """Esquema para a resposta de callback de autenticação, contendo o token JWT."""

    objeto_criado: dict[str, Any]
    dados_token: dict[str, Any]


class ErroAutenticacaoRespostaSchema(Schema):
    """Esquema para erros de autenticação, contendo uma mensagem de erro."""

    erro: str = "Autenticação falhou"
    detalhes: str = "Detalhes adicionais sobre o erro de autenticação."
