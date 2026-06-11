import datetime

from ninja import Schema


class NotificacaoOut(Schema):
    """Esquema para representar uma notificação.

    Este esquema serializa todos os dados de uma notificação para uso em respostas da API.

    Args:
        Schema: Classe base para esquemas.

    Returns:
        Um objeto serializado contendo os dados completos da notificação.
    """

    id: int = 1
    tipo_destinatario: str = "cliente"  # "cliente" ou "empregado"
    destinatario_id: int | None = 1  # Pode ser null se for para todos os empregados
    titulo: str = "Título da Notificação"
    mensagem: str = "Mensagem da Notificação"
    lida: bool = False
    data_criada: datetime.datetime = datetime.datetime.now(tz=datetime.UTC)
    tipo: str = "tipo_notificacao"


class NotificacaoIn(Schema):
    """Esquema para criar uma nova notificação.

    Define os campos necessários para criar uma notificação no sistema.

    Args:
        Schema: Classe base para esquemas.
    """

    tipo_destinatario: str = "cliente"  # "cliente" ou "empregado"
    destinatario_id: int | None = (
        1  # Se não for especificado, aplica-se a todos os do tipo
    )
    titulo: str = "Título da Notificação"
    mensagem: str = "Mensagem da Notificação"
    tipo: str = "tipo_notificacao"


class NotificacaoInPatch(Schema):
    """Esquema para atualização parcial de uma notificação.

    Permite modificar um ou mais atributos de uma notificação existente,
    tornando todos os campos opcionais para suportar atualizações parciais.

    Args:
        Schema: Classe base para esquemas.
    """

    titulo: str | None = None
    mensagem: str | None = None
    lida: bool | None = None
    tipo: str | None = None
