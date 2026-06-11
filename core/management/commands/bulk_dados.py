from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from argparse import ArgumentParser

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db import transaction
from faker import Faker

from core.management.commands._utils import _gerar_coordenadas, _helper_criar_endereco
from core.models.carrinho_model import CarrinhoModel
from core.models.cliente_model import ClienteModel
from core.models.doador_model import DoadorModel
from core.models.empregado_model import EmpregadoModel
from core.models.endereco_model import EnderecoModel
from core.models.equipamento_model import EquipamentoModel
from core.models.ficha_equipamento_model import FichaEquipamentoModel
from core.models.interesse_model import InteresseModel
from core.models.item_carrinho_model import ItemCarrinhoModel
from core.models.loja_model import LojaModel
from core.models.organizador_model import OrganizadorModel
from core.models.transacao_model import TransacaoModel

fake = Faker("pt_PT")


class Command(BaseCommand):
    """Carrega a base de dados com dados fictícios usando a biblioteca Faker."""

    help = "Carrega a base de dados com dados fictícios."

    def add_arguments(self, parser: ArgumentParser):
        """Adiciona argumentos de linha de comando para o comando.

        Args:
            parser (ArgumentParser): O parser de argumentos ao qual adicionar
                                     os argumentos.
        """
        parser.add_argument(
            "--limpar",
            action="store_true",
            help="Limpa os dados existentes dos modelos antes de popular.",
        )
        parser.add_argument(
            "--lojas", type=int, default=0, help="Número de lojas para criar."
        )
        parser.add_argument(
            "--enderecos", type=int, default=0, help="Número de endereços para criar."
        )
        parser.add_argument(
            "--fichas-equipamento",
            type=int,
            default=0,
            help="Número de fichas de equipamento para criar.",
        )
        parser.add_argument(
            "--equipamentos",
            type=int,
            default=0,
            help="Número de equipamentos para criar.",
        )
        parser.add_argument(
            "--clientes",
            type=int,
            default=0,
            help="Número de clientes para criar.",
        )
        parser.add_argument(
            "--doadores",
            type=int,
            default=0,
            help="Número de doadores para criar.",
        )
        parser.add_argument(
            "--empregados",
            type=int,
            default=0,
            help="Número de empregados para criar.",
        )
        parser.add_argument(
            "--organizadores",
            type=int,
            default=0,
            help="Número de organizadores para criar.",
        )
        parser.add_argument(
            "--carrinhos",
            type=int,
            default=0,
            help="Número de carrinhos para criar.",
        )
        parser.add_argument(
            "--itens-carrinho",
            type=int,
            default=0,
            help="Número de itens de carrinho para criar.",
        )
        parser.add_argument(
            "--interesses",
            type=int,
            default=0,
            help="Número de interesses para criar.",
        )
        parser.add_argument(
            "--transacoes",
            type=int,
            default=0,
            help="Número de transações para criar.",
        )

    @transaction.atomic
    def handle(self, **options):
        """Executa a lógica do comando de população de dados.

        Orquestra a criação de dados para todos os modelos.

        Args:
            *args: Argumentos posicionais.
            **options (dict): Argumentos nomeados passados pela linha de comando.
        """
        if options["limpar"]:
            self._limpar_dados()
            return

        self._criar_lojas(options["lojas"]) if options["lojas"] > 0 else None
        self._criar_enderecos(options["enderecos"]) if options[
            "enderecos"
        ] > 0 else None
        self._criar_fichas_equipamento(options["fichas_equipamento"]) if options[
            "fichas_equipamento"
        ] > 0 else None
        self._criar_equipamentos(options["equipamentos"]) if options[
            "equipamentos"
        ] > 0 else None
        self._criar_clientes(options["clientes"]) if options["clientes"] > 0 else None
        self._criar_doadores(options["doadores"]) if options["doadores"] > 0 else None
        self._criar_empregados(options["empregados"]) if options[
            "empregados"
        ] > 0 else None
        self._criar_organizadores(options["organizadores"]) if options[
            "organizadores"
        ] > 0 else None
        self._criar_carrinhos(options["carrinhos"]) if options[
            "carrinhos"
        ] > 0 else None
        self._criar_itens_carrinho(options["itens_carrinho"]) if options[
            "itens_carrinho"
        ] > 0 else None
        self._criar_interesses(options["interesses"]) if options[
            "interesses"
        ] > 0 else None
        self._criar_transacoes(options["transacoes"]) if options[
            "transacoes"
        ] > 0 else None

    def _limpar_dados(self) -> None:
        """Limpa os dados dos modelos."""
        self.stdout.write(self.style.WARNING("LIMPANDO dados existentes..."))
        EnderecoModel.objects.all().delete()
        LojaModel.objects.all().delete()
        FichaEquipamentoModel.objects.all().delete()
        EquipamentoModel.objects.all().delete()
        ClienteModel.objects.all().delete()
        DoadorModel.objects.all().delete()
        EmpregadoModel.objects.all().delete()
        OrganizadorModel.objects.all().delete()
        CarrinhoModel.objects.all().delete()
        ItemCarrinhoModel.objects.all().delete()
        InteresseModel.objects.all().delete()
        TransacaoModel.objects.all().delete()
        self.stdout.write(self.style.SUCCESS("Dados existentes limpos."))

    def _criar_lojas(self, num_lojas: int) -> None:
        """Cria lojas fictícios.

        Args:
            num_lojas (int): Número de lojas a criar.
        """
        if num_lojas == 0:
            self.stdout.write(self.style.NOTICE("Nenhuma loja para criar."))

        enderecos_para_criar = []
        lojas_dados_com_referencia_endereco = []

        for i in range(num_lojas):
            coordenadas = _gerar_coordenadas()
            endereco_para_criar_obj = _helper_criar_endereco(fake)
            enderecos_para_criar.append(endereco_para_criar_obj)

            loja_dados_especificos = {
                "nipc": fake.unique.numerify(text="#########"),
                "nome": fake.unique.lexify(text="Loja ?????"),
                "contacto": fake.unique.numerify(text="9########"),
                "email": fake.unique.email(),
                "latitude": coordenadas[0],
                "longitude": coordenadas[1],
                "endereco_index": i,
            }
            lojas_dados_com_referencia_endereco.append(loja_dados_especificos)

        EnderecoModel.objects.bulk_create(enderecos_para_criar)

        lojas_para_criar = []
        for loja_data in lojas_dados_com_referencia_endereco:
            endereco_salvo = enderecos_para_criar[loja_data["endereco_index"]]

            loja_para_criar = LojaModel(
                nipc=loja_data["nipc"],
                nome=loja_data["nome"],
                contacto=loja_data["contacto"],
                email=loja_data["email"],
                endereco=endereco_salvo,
                latitude=loja_data["latitude"],
                longitude=loja_data["longitude"],
            )
            lojas_para_criar.append(loja_para_criar)

        LojaModel.objects.bulk_create(lojas_para_criar)
        self.stdout.write(self.style.SUCCESS(f"{len(lojas_para_criar)} lojas criadas."))

    def _criar_enderecos(self, num_enderecos: int) -> None:
        """Cria endereços fictícios.

        Args:
            num_enderecos (int): Número de endereços a criar.
        """
        if num_enderecos == 0:
            self.stdout.write(self.style.NOTICE("Nenhum endereço para criar."))
            return

        enderecos_para_criar = []
        for _ in range(num_enderecos):
            endereco_para_criar_obj = _helper_criar_endereco(fake)
            enderecos_para_criar.append(endereco_para_criar_obj)

        EnderecoModel.objects.bulk_create(enderecos_para_criar)
        self.stdout.write(
            self.style.SUCCESS(f"{len(enderecos_para_criar)} endereços criados.")
        )

    def _criar_fichas_equipamento(self, num_fichas: int) -> None:
        """Cria fichas de equipamento fictícias.

        Args:
            num_fichas (int): Número de fichas de equipamento a criar.
        """
        if num_fichas == 0:
            self.stdout.write(
                self.style.NOTICE("Nenhuma ficha de equipamento para criar.")
            )
            return

        fichas_para_criar = []
        for _ in range(num_fichas):
            ficha = FichaEquipamentoModel(
                codigo_barras=fake.unique.numerify(text="#############"),
                marca=fake.company(),
                modelo=fake.bothify(text="Modelo-####"),
                tipo=fake.random_element(
                    elements=[
                        "Smartphone",
                        "Tablet",
                        "Laptop",
                        "Desktop",
                        "Monitor",
                        "Impressora",
                    ]
                ),
                preco_base=round(
                    fake.pydecimal(left_digits=4, right_digits=2, positive=True), 2
                ),
                equipamento_imagem="equipamentos/default.jpg",
                ano_lancamento=fake.year(),
            )
            fichas_para_criar.append(ficha)

        FichaEquipamentoModel.objects.bulk_create(fichas_para_criar)
        self.stdout.write(
            self.style.SUCCESS(
                f"{len(fichas_para_criar)} fichas de equipamento criadas."
            )
        )

    def _criar_equipamentos(self, num_equipamentos: int) -> None:
        """Cria equipamentos fictícios.

        Args:
            num_equipamentos (int): Número de equipamentos a criar.
        """
        if num_equipamentos == 0:
            self.stdout.write(self.style.NOTICE("Nenhum equipamento para criar."))
            return

        fichas = list(FichaEquipamentoModel.objects.all())
        if not fichas:
            self.stdout.write(
                self.style.WARNING("Nenhuma ficha de equipamento encontrada.")
            )
            return

        estados = [
            choice[0] for choice in EquipamentoModel.EstadoConservacaoChoices.choices
        ]
        equipamentos_para_criar = []
        for _ in range(num_equipamentos):
            ficha = fake.random_element(elements=fichas)
            estado = fake.random_element(elements=estados)
            preco_final = round(
                fake.pydecimal(left_digits=4, right_digits=2, positive=True), 2
            )
            equipamento = EquipamentoModel(
                numero_exemplar=fake.unique.bothify(text="EQP-#####"),
                estado_conservacao=estado,
                preco_final=preco_final,
                ficha_equipamento=ficha,
            )
            equipamentos_para_criar.append(equipamento)

        EquipamentoModel.objects.bulk_create(equipamentos_para_criar)
        self.stdout.write(
            self.style.SUCCESS(f"{len(equipamentos_para_criar)} equipamentos criados.")
        )

    def _criar_clientes(self, num_clientes: int) -> None:
        """Cria clientes fictícios.

        Args:
            num_clientes (int): Número de clientes a criar.
        """
        if num_clientes == 0:
            self.stdout.write(self.style.NOTICE("Nenhum cliente para criar."))
            return

        enderecos_para_criar = []
        clientes_dados = []
        users = []
        for _ in range(num_clientes):
            user = User.objects.create_user(  # nosec: B106
                username=fake.unique.user_name(),
                email=fake.unique.email(),
                password="password",  # noqa: S106
            )
            users.append(user)
            endereco_envio = _helper_criar_endereco(fake)
            endereco_faturacao = _helper_criar_endereco(fake)
            enderecos_para_criar.append(endereco_envio)
            enderecos_para_criar.append(endereco_faturacao)
            clientes_dados.append(
                {
                    "email": user.email,
                    "nif": fake.unique.numerify(text="#########"),
                    "nome_completo": fake.name(),
                    "nickname": fake.first_name(),
                    "contacto": fake.unique.numerify(text="9########"),
                    "endereco_envio_index": len(enderecos_para_criar) - 2,
                    "endereco_faturacao_index": len(enderecos_para_criar) - 1,
                    "auth0_id": fake.unique.uuid4(),
                }
            )

        EnderecoModel.objects.bulk_create(enderecos_para_criar)
        clientes_para_criar = []
        for c in clientes_dados:
            cliente = ClienteModel(
                auth0_id=c["auth0_id"],
                email=c["email"],
                nif=c["nif"],
                nome_completo=c["nome_completo"],
                nickname=c["nickname"],
                contacto=c["contacto"],
                endereco_envio=enderecos_para_criar[c["endereco_envio_index"]],
                endereco_faturacao=enderecos_para_criar[c["endereco_faturacao_index"]],
            )
            clientes_para_criar.append(cliente)
        ClienteModel.objects.bulk_create(clientes_para_criar)
        self.stdout.write(
            self.style.SUCCESS(f"{len(clientes_para_criar)} clientes criados.")
        )

    def _criar_doadores(self, num_doadores: int) -> None:
        """Cria doadores fictícios.

        Args:
            num_doadores (int): Número de doadores a criar.
        """
        if num_doadores == 0:
            self.stdout.write(self.style.NOTICE("Nenhum doador para criar."))
            return

        enderecos_para_criar = []
        doadores_dados = []
        for _ in range(num_doadores):
            endereco = _helper_criar_endereco(fake)
            enderecos_para_criar.append(endereco)
            doadores_dados.append(
                {
                    "auth0_id": fake.unique.uuid4(),
                    "email": fake.unique.email(),
                    "nome_completo": fake.name(),
                    "nickname": fake.first_name(),
                    "contacto": fake.unique.numerify(text="9########"),
                    "endereco_index": len(enderecos_para_criar) - 1,
                }
            )

        EnderecoModel.objects.bulk_create(enderecos_para_criar)
        doadores_para_criar = []
        for d in doadores_dados:
            doador = DoadorModel(
                auth0_id=d["auth0_id"],
                email=d["email"],
                nome_completo=d["nome_completo"],
                nickname=d["nickname"],
                contacto=d["contacto"],
                endereco=enderecos_para_criar[d["endereco_index"]],
            )
            doadores_para_criar.append(doador)
        DoadorModel.objects.bulk_create(doadores_para_criar)
        self.stdout.write(
            self.style.SUCCESS(f"{len(doadores_para_criar)} doadores criados.")
        )

    def _criar_empregados(self, num_empregados: int) -> None:
        """Cria empregados fictícios.

        Args:
            num_empregados (int): Número de empregados a criar.
        """
        if num_empregados == 0:
            self.stdout.write(self.style.NOTICE("Nenhum empregado para criar."))
            return

        lojas = list(LojaModel.objects.all())
        if not lojas:
            self.stdout.write(
                self.style.WARNING("Nenhuma loja encontrada para empregados.")
            )
            return

        enderecos_para_criar = []
        empregados_dados = []
        users = []
        for i in range(num_empregados):
            user = User.objects.create_user(  # nosec: B106
                username=fake.unique.user_name(),
                email=fake.unique.email(),
                password="password",  # noqa: S106
            )
            users.append(user)
            endereco = _helper_criar_endereco(fake)
            enderecos_para_criar.append(endereco)
            loja = fake.random_element(elements=lojas)
            empregados_dados.append(
                {
                    "auth0_id": fake.unique.uuid4(),
                    "email": user.email,
                    "cartao_cidadao": fake.unique.numerify(text="###########"),
                    "nif": fake.unique.numerify(text="#########"),
                    "nome_completo": fake.name(),
                    "genero": fake.random_element(
                        elements=[g[0] for g in EmpregadoModel.GeneroOpcoes.choices]
                    ),
                    "contacto": fake.unique.numerify(text="9########"),
                    "data_nascimento": fake.date_of_birth(
                        minimum_age=18, maximum_age=65
                    ),
                    "endereco_index": len(enderecos_para_criar) - 1,
                    "numero_interno": 1000 + i,
                    "loja_index": loja.id,
                }
            )

        EnderecoModel.objects.bulk_create(enderecos_para_criar)
        empregados_para_criar = []
        for e in empregados_dados:
            empregado = EmpregadoModel(
                auth0_id=e["auth0_id"],
                email=e["email"],
                cartao_cidadao=e["cartao_cidadao"],
                nif=e["nif"],
                nome_completo=e["nome_completo"],
                genero=e["genero"],
                contacto=e["contacto"],
                data_nascimento=e["data_nascimento"],
                endereco=enderecos_para_criar[e["endereco_index"]],
                numero_interno=e["numero_interno"],
                loja=lojas[e["loja_index"]],
            )
            empregados_para_criar.append(empregado)
        EmpregadoModel.objects.bulk_create(empregados_para_criar)
        self.stdout.write(
            self.style.SUCCESS(f"{len(empregados_para_criar)} empregados criados.")
        )

    def _criar_organizadores(self, num_organizadores: int) -> None:
        """Cria organizadores fictícios.

        Args:
            num_organizadores (int): Número de organizadores a criar.
        """
        if num_organizadores == 0:
            self.stdout.write(self.style.NOTICE("Nenhum organizador para criar."))
            return

        enderecos_para_criar = []
        organizadores_dados = []
        for _ in range(num_organizadores):
            sede = _helper_criar_endereco(fake)
            enderecos_para_criar.append(sede)
            organizadores_dados.append(
                {
                    "auth0_id": fake.unique.uuid4(),
                    "email": fake.unique.email(),
                    "nome": fake.company(),
                    "contacto": fake.unique.numerify(text="9########"),
                    "sede_index": len(enderecos_para_criar) - 1,
                }
            )

        EnderecoModel.objects.bulk_create(enderecos_para_criar)
        organizadores_para_criar = []
        for o in organizadores_dados:
            organizador = OrganizadorModel(
                auth0_id=o["auth0_id"],
                email=o["email"],
                nome=o["nome"],
                contacto=o["contacto"],
                sede=enderecos_para_criar[o["sede_index"]],
            )
            organizadores_para_criar.append(organizador)
        OrganizadorModel.objects.bulk_create(organizadores_para_criar)
        self.stdout.write(
            self.style.SUCCESS(
                f"{len(organizadores_para_criar)} organizadores criados."
            )
        )

    def _criar_carrinhos(self, num_carrinhos: int) -> None:
        """Cria carrinhos fictícios.

        Args:
            num_carrinhos (int): Número de carrinhos a criar.
        """
        if num_carrinhos == 0:
            self.stdout.write(self.style.NOTICE("Nenhum carrinho para criar."))
            return

        users = list(ClienteModel.objects.all())
        if not users:
            self.stdout.write(
                self.style.WARNING("Nenhum utilizador encontrado para carrinhos.")
            )
            return

        carrinhos_para_criar = []
        for _ in range(num_carrinhos):
            user = fake.random_element(elements=users)
            carrinho = CarrinhoModel(utilizador=user)
            carrinhos_para_criar.append(carrinho)
        CarrinhoModel.objects.bulk_create(carrinhos_para_criar)
        self.stdout.write(
            self.style.SUCCESS(f"{len(carrinhos_para_criar)} carrinhos criados.")
        )

    def _criar_itens_carrinho(self, num_itens: int) -> None:
        """Cria itens de carrinho fictícios.

        Args:
            num_itens (int): Número de itens de carrinho a criar.
        """
        if num_itens == 0:
            self.stdout.write(self.style.NOTICE("Nenhum item de carrinho para criar."))
            return

        carrinhos = list(CarrinhoModel.objects.all())
        equipamentos = list(EquipamentoModel.objects.all())
        if not carrinhos or not equipamentos:
            self.stdout.write(
                self.style.WARNING(
                    "Carrinhos ou equipamentos insuficientes para itens de carrinho."
                )
            )
            return

        itens_para_criar = []
        for _ in range(num_itens):
            carrinho = fake.random_element(elements=carrinhos)
            equipamento = fake.random_element(elements=equipamentos)
            quantidade = fake.random_int(min=1, max=3)
            item = ItemCarrinhoModel(
                carrinho=carrinho,
                equipamento=equipamento,
                quantidade=quantidade,
            )
            itens_para_criar.append(item)
        ItemCarrinhoModel.objects.bulk_create(itens_para_criar)
        self.stdout.write(
            self.style.SUCCESS(f"{len(itens_para_criar)} itens de carrinho criados.")
        )

    def _criar_interesses(self, num_interesses: int) -> None:
        """Cria interesses fictícios.

        Args:
            num_interesses (int): Número de interesses a criar.
        """
        if num_interesses == 0:
            self.stdout.write(self.style.NOTICE("Nenhum interesse para criar."))
            return

        lojas = list(LojaModel.objects.all())
        if not lojas:
            self.stdout.write(
                self.style.WARNING("Nenhuma loja encontrada para empregados.")
            )
            return

        clientes = list(ClienteModel.objects.all())
        equipamentos = list(EquipamentoModel.objects.all())
        if not clientes or not equipamentos:
            self.stdout.write(
                self.style.WARNING(
                    "Clientes ou equipamentos insuficientes para interesses."
                )
            )
            return

        interesses_para_criar = []
        for _ in range(num_interesses):
            cliente = fake.random_element(elements=clientes)
            interesse = InteresseModel(
                cliente=cliente,
                marca=fake.company(),
                modelo=fake.bothify(text="Modelo-####"),
                loja=fake.random_element(elements=lojas),
                preco_min=fake.pydecimal(left_digits=4, right_digits=2, positive=True),
                preco_max=fake.pydecimal(left_digits=4, right_digits=2, positive=True),
                ano_min=fake.random_int(min=2000, max=2023),
                ano_max=fake.random_int(min=2000, max=2023),
            )
            interesses_para_criar.append(interesse)
        InteresseModel.objects.bulk_create(interesses_para_criar, ignore_conflicts=True)
        self.stdout.write(
            self.style.SUCCESS(f"{len(interesses_para_criar)} interesses criados.")
        )

    def _criar_transacoes(self, num_transacoes: int) -> None:
        """Cria transações fictícias.

        Args:
            num_transacoes (int): Número de transações a criar.
        """
        if num_transacoes == 0:
            self.stdout.write(self.style.NOTICE("Nenhuma transação para criar."))
            return

        users = list(User.objects.all())
        equipamentos = list(EquipamentoModel.objects.all())
        if not users or not equipamentos:
            self.stdout.write(
                self.style.WARNING(
                    "Utilizadores ou equipamentos insuficientes para transações."
                )
            )
            return

        transacoes_para_criar = []
        for _ in range(num_transacoes):
            utilizador = fake.random_element(elements=users)
            equipamento_escolhido = fake.random_element(elements=equipamentos)
            preco_total = float(equipamento_escolhido.preco_final)
            transacao = TransacaoModel(
                utilizador=utilizador,
                equipamentos=equipamento_escolhido,
                data=fake.date_time_this_year(),
                preco_total=preco_total,
            )
            transacoes_para_criar.append(transacao)
        TransacaoModel.objects.bulk_create(transacoes_para_criar)
        self.stdout.write(
            self.style.SUCCESS(f"{len(transacoes_para_criar)} transações criadas.")
        )
