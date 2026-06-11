from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

User = get_user_model()


class Command(BaseCommand):
    """Cria um administrador de forma não interativa a partir de variáveis de ambiente."""

    help = "Cria um administrador de forma não interativa a partir de variáveis de ambiente."

    def handle(self, *args, **options):
        """Cria um administrador com base nas variáveis de ambiente."""
        nome_utilizador = settings.DJANGO_SUPERUSER_NOME_UTILIZADOR
        email = settings.DJANGO_SUPERUSER_EMAIL
        password = settings.DJANGO_SUPERUSER_PASSWORD

        if not all([nome_utilizador, email, password]):
            self.stdout.write(
                self.style.ERROR(
                    "Faltam variáveis de ambiente obrigatórias: DJANGO_SUPERUSER_NOME_UTILIZADOR, "
                    "DJANGO_SUPERUSER_EMAIL, DJANGO_SUPERUSER_PASSWORD"
                )
            )
            return

        if User.objects.filter(username=nome_utilizador).exists():
            self.stdout.write(
                self.style.WARNING(f'Administrador "{nome_utilizador}" já existe.')
            )
        else:
            User.objects.create_superuser(
                username=nome_utilizador, email=email, password=password
            )
            self.stdout.write(
                self.style.SUCCESS(
                    f'Administrador "{nome_utilizador}" criado com sucesso.'
                )
            )
