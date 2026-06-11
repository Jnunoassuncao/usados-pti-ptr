from django.db.models.signals import post_save
from django.dispatch import receiver

from core.models.carrinho_model import CarrinhoModel
from core.models.cliente_model import ClienteModel


@receiver(post_save, sender=ClienteModel)
def criar_carrinho_para_cliente(sender, instance, created, **kwargs):
    if created:
        CarrinhoModel.objects.create(utilizador=instance.user)
