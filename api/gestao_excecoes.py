from django.core.exceptions import ObjectDoesNotExist
from django.http import HttpRequest, JsonResponse

from api import api
from api.schemas.respostas_schema import ErroRespostaSchema, ErroValidacaoRespostaSchema
from core.excecoes import ValidacaoError


@api.exception_handler(ValidacaoError)
def resposta_erro_validacao(request: HttpRequest, exc: ValidacaoError):
    """Manipula erros de validação (`ValidacaoError`) da camada de serviço.

    Esta função é um manipulador de exceções registado com a instância da API Ninja.
    Quando uma `ValidacaoError` é lançada (tipicamente por uma função de serviço
    após falha na validação de um formulário Django), esta função é invocada.

    Args:
        request (_type_): O objeto da requisição Django.
        exc (ValidacaoError): A instância da exceção `ValidacaoError` capturada,
            contendo `exc.errors_dict` com os detalhes dos erros.

    Returns:
        JsonResponse: Uma resposta JSON com status HTTP 400 (Bad Request) e um corpo
            contendo o campo "erros" com o dicionário de erros simplificado.
            Exemplo: `{"erros": {"email": "Email inválido.", "nif": "NIF obrigatório."}}`
    """
    resposta_esquema = ErroValidacaoRespostaSchema(erros=exc.errors_dict)
    resposta_dados = resposta_esquema.model_dump()
    return JsonResponse(resposta_dados, status=400)


@api.exception_handler(ObjectDoesNotExist)
def resposta_erro_nao_encontrado(request: HttpRequest, exc: ObjectDoesNotExist):
    """Manipula exceções `ObjectDoesNotExist` do Django.

    Esta função é ativado quando uma consulta ao ORM (ex: `Model.objects.get()`)
    não encontra o registo solicitado.

    Args:
        request (HttpRequest): O objeto da requisição Django.
        exc (ObjectDoesNotExist): A instância da exceção capturada.

    Returns:
        JsonResponse: Uma resposta JSON com status HTTP 404 e um corpo contendo
            o campo "erro" com a mensagem da exceção.
            Exemplo: `{"erro": "EmpregadoModel matching query does not exist."}`
    """
    mensagem = str(exc)
    resposta_esquema = ErroRespostaSchema(erro=mensagem)
    resposta_dados = resposta_esquema.model_dump()
    return JsonResponse(resposta_dados, status=404)


@api.exception_handler(Exception)
def resposta_erro_generico(request: HttpRequest, exc: Exception):
    """Manipula exceções genéricas e inesperadas como erros internos do servidor.

    Este é uma função "catch-all" para quaisquer exceções que não foram
    capturadas por funções mais específicas definidas anteriormente.
    É crucial para evitar expor detalhes internos ou tracebacks ao cliente.

    Args:
        request (HttpRequest): O objeto da requisição Django.
        exc (Exception): A instância da exceção inesperada capturada.

    Returns:
        JsonResponse: Uma resposta JSON com status HTTP 500 e um corpo contendo
            o campo "erro" com uma mensagem genérica.
            Exemplo: `{"erro": "Ocorreu um erro inesperado no servidor."}`
    """
    mensagem = str(exc)
    resposta_esquema = ErroRespostaSchema(erro=mensagem)
    resposta_dados = resposta_esquema.model_dump()
    return JsonResponse(resposta_dados, status=500)
