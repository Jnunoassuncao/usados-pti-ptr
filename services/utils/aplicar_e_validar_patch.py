from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from django import forms
    from django.db.models import Model

from django.core.exceptions import ValidationError as DjangoValidationError


def aplicar_e_validar_patch(
    instance: Model,
    classe_form: type[forms.ModelForm],
    dados_atualizacao: dict[str, Any],
    dict_erros: dict[str, dict[str, dict[str, str]]],
    nome_modelo: str,
) -> bool:
    """Aplica e valida dados parciais (patch) a uma instância de modelo.

    Esta função auxiliar itera sobre os dados fornecidos em `dados_atualizacao`,
    valida cada valor utilizando o método `clean()` do campo correspondente
    no `classe_form` e, se válido, aplica o valor à `instance` do modelo.
    Erros de validação são recolhidos no `dict_erros`.

    Args:
        instance (Model): A instância do modelo a ser atualizada em memória.
        classe_form (type[forms.ModelForm]): A classe ModelForm a ser usada para obter
                    as definições dos campos e realizar a validação básica.
        dados_atualizacao (dict[str, Any]): O dicionário contendo apenas os pares
                    chave-valor dos campos a serem atualizados.
        dict_erros (dict[str, str]): Um dicionário que será
                    modificado para adicionar quaisquer erros de validação encontrados.
        nome_modelo (str): Nome do modelo que vai ser atualizado (necessário para
                    mostrar em que modelo existe um erro)

    Returns:
        bool: Devolve `True` se alguma alteração válida foi aplicada à instância,
              `False` caso contrário (se `dados_atualizacao` estava vazio ou nenhum
              campo foi efetivamente alterado após validação).
    """
    if not dados_atualizacao:
        return False

    temp_form = classe_form(data=dados_atualizacao, instance=instance)
    dados_mudaram = False

    for nome_campo, valor in dados_atualizacao.items():
        try:
            campo = temp_form.fields[nome_campo]
            valor_validado = campo.clean(valor)
            setattr(instance, nome_campo, valor_validado)
            dados_mudaram = True
        except DjangoValidationError as e:
            mensagens_erro = e.messages
            if nome_modelo not in dict_erros:
                dict_erros[nome_modelo] = {}
            for msg in mensagens_erro:
                dict_erros[nome_modelo][nome_campo] = {
                    "message": msg,
                    "code": f"{nome_campo}_invalido",
                }

    return dados_mudaram
