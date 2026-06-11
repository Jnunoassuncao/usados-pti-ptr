# Usados — Projeto Final PTI/PTR

Projeto académico desenvolvido no âmbito das unidades curriculares **Projeto de Tecnologias de Informação (PTI)** e **Projeto de Tecnologias de Rede (PTR)**.

A aplicação simula uma plataforma de equipamentos usados, com funcionalidades de compra, venda, doação, reparação, gestão de lojas e perfis de utilizadores.

> Projeto de grupo. Este repositório foi preparado para portefólio; ver a secção **Créditos e contexto académico**.

## Funcionalidades principais

- Registo e autenticação de utilizadores.
- Perfis de cliente, empregado, doador, organizador e administrador.
- Gestão de equipamentos usados e respetivas fichas técnicas.
- Carrinho de compras, favoritos e histórico de compras.
- Gestão de vendas, reparações e propostas.
- Doação de equipamentos a organizações/projetos de beneficência.
- API REST documentada com Django Ninja/OpenAPI.
- Integração prevista com Auth0 e Stripe.
- Testes automatizados para API, serviços, formulários e views.

## Tecnologias utilizadas

- **Python 3.13**
- **Django 5**
- **Django Ninja**
- **SQLite/PostgreSQL**, via `DATABASE_URL`
- **Auth0** para autenticação
- **Stripe** para pagamentos
- **Bulma CSS**, HTML, CSS e JavaScript
- **Pytest**, Ruff, Mypy, djlint, Biome e pre-commit
- **Dev Containers**, Podman/Docker e mise

## Estrutura do projeto

```text
api/          Endpoints e schemas da API
core/         Modelos, forms, validações e lógica de domínio
services/     Camada de serviços da aplicação
tests/        Testes automatizados
usados/       Configuração principal do projeto Django
website/      Views, templates, ficheiros estáticos e media
```

## Como correr localmente

### Opção A — com mise/uv

```bash
git clone https://github.com/TEU_USERNAME/usados-pti-ptr.git
cd usados-pti-ptr
mise trust
mise sync-env
mise server
```

Depois abre:

```text
http://127.0.0.1:8000
```

### Opção B — manualmente com Python

```bash
git clone https://github.com/TEU_USERNAME/usados-pti-ptr.git
cd usados-pti-ptr
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install uv
uv sync --no-default-groups --group dev
python manage.py migrate
python manage.py runserver
```

## Variáveis de ambiente

Existe um ficheiro `.env.example` com os nomes das variáveis usadas pelo projeto.

Nunca publiques ficheiros `.env`, tokens, passwords, chaves Stripe/Auth0 ou credenciais de cloud no GitHub.

## Testes e qualidade de código

```bash
mise test
mise lint
mise format
```

Ou, manualmente:

```bash
pytest
ruff check .
```

## Segurança antes de publicar

Antes deste repositório ser publicado, foi removida configuração específica de deploy e foram substituídos valores sensíveis/ambientes do projeto original por placeholders.

Mesmo assim, antes de fazer `push`, confirma:

```bash
grep -RIn "ghp_\|sk_live\|sk_test\|client_secret\|password\|SECRET_KEY" . --exclude-dir=.git
```

## Créditos e contexto académico

Este projeto foi desenvolvido em contexto académico e em grupo para PTI/PTR.

No currículo/LinkedIn, recomenda-se indicar claramente:

- que foi um projeto académico de grupo;
- quais foram as tuas responsabilidades específicas;
- que partes implementaste ou em que módulos contribuíste mais.

Exemplo:

> Projeto final académico PTI/PTR — plataforma Django para gestão de equipamentos usados, compras, doações e reparações. Contribuí para [módulos que desenvolveste], testes e integração da aplicação.

## Nota

O README original de desenvolvimento está em `docs/README_DESENVOLVIMENTO_ORIGINAL.md`.
