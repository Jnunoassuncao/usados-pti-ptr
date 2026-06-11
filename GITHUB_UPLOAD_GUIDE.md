# Guia rápido para publicar no teu GitHub

## 1. Criar repositório no GitHub

Cria um repositório vazio chamado, por exemplo:

```text
usados-pti-ptr
```

Não marques as opções para adicionar README, .gitignore ou license, porque o projeto já tem ficheiros.

## 2. Inicializar Git e enviar

Dentro da pasta do projeto:

```bash
git init
git add .
git commit -m "Initial portfolio upload"
git branch -M main
git remote add origin https://github.com/TEU_USERNAME/usados-pti-ptr.git
git push -u origin main
```

## 3. Depois de publicar

No GitHub, em **About**, preenche:

```text
Projeto final académico PTI/PTR: plataforma Django para venda, doação e reparação de equipamentos usados.
```

Topics sugeridos:

```text
django python django-ninja pytest stripe auth0 academic-project portfolio
```

## 4. Texto para currículo

```text
Usados — Projeto final académico PTI/PTR
Plataforma web em Django para gestão de equipamentos usados, vendas, doações, reparações, carrinho de compras e perfis de utilizador. Inclui API REST com Django Ninja, autenticação Auth0, integração Stripe e testes automatizados.
GitHub: https://github.com/TEU_USERNAME/usados-pti-ptr
```

Substitui `TEU_USERNAME` pelo teu username do GitHub e acrescenta as tuas contribuições concretas.
