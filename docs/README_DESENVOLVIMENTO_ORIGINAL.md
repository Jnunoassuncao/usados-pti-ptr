# Usados

## Setup para desenvolvedores

### Pré-requisitos

- [Git](https://git-scm.com/downloads)
- [VS Code](https://code.visualstudio.com/download)
- [Podman](https://podman.io/docs/installation)

> [!IMPORTANT]
> No Windows, ler as primeiras secções [nesta página](https://github.com/containers/podman/blob/main/docs/tutorials/podman-for-windows.md).

### Setup

1. Clonar o repositório:

    ```sh
    git clone https://github.com/justbispo/usados && cd usados
    ```

2. Correr os seguintes comandos **(substituir NOME e EMAIL pelo vosso nome e email da faculdade)**

    ```sh
    git config --local user.name "NOME"
    git config --local user.email "EMAIL"
    git config --local include.path '../.gitconfig'
    ```

3. Abrir a pasta do projeto no VS Code

4. Clicar `F1`, pesquisar a opção `Preferences: Open User Settings (JSON)` e adicionar a linha antes do último `}`:

   ```json
   "dev.containers.dockerPath": "podman"
   ```

5. Instalar a extensão [Dev Containers](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers)

6. Se aparecer esta mensagem, clicar no botão azul

    ![Dev Container popup](https://miro.medium.com/v2/resize:fit:1400/1*MpZQJqLpw3AWpT7YqstpLg.png)

    Se não aparecer, clicar `F1`, pesquisar a opção `Dev Containers: Reopen in Container` e clicar nessa opção

7. Esperar que o container seja compilado

> [!IMPORTANT]
> Se enquanto compila, aparecer no terminal a perguntar se deve confiar no mise.toml (ou en inglês, "trust"), escolher sim.

## Comandos

### Comandos para correr em produção

- `sync-env`: cria um ambiente Python isolado do projeto (na pasta `.venv`) e instala as dependências no ambiente
- `server`: corre o servidor web
- `check-server`: verifica o projeto se existe problemas comuns. correr antes de fazer deploy em produção

### Comandos para correr durante o desenvolvimento

- `sync-env`: o mesmo que `sync-env` acima, mas instala também as dependências de desenvolvedor
- `server`: o mesmo que `server` acima, mas o servidor só deve ser utlizado durante o desenvolvimento
- `test`: corre os testes de código
- `lint`: verifica a existência de erros e problemas no código
- `format`: corrige a formatação do código

## Regras para contribuir

Este repositório segue 3 convenções, [GitHub Flow](https://githubflow.github.io/), [Conventional Commits](https://www.conventionalcommits.org) e [Conventional Branch](https://conventional-branch.github.io/). Estas convenções ajudam a cumprir o ponto 9 do relatório de PTR.

Todos os commits devem pertencer a um ramo. Deve-se criar um ramo e só criar commits relacionados com o objetivo desse ramo. Estes são os tipos de ramos que usamos:

- `feature/`: Para novas funcionalidades (por exemplo, feature/add-login-page)
- `fix/`: Para correcções de bugs (por exemplo, fix/fix-header-bug)
- `release/`: Para ramos que estão a preparar um lançamento (por exemplo, release/v1.2.0)
- `chore/`: Para tarefas não-código como dependências, atualizações de documentos (ex.: chore/update-dependencies)

A criação de um ramo é ajudada pela extensão [Conventional Branch](https://marketplace.visualstudio.com/items?itemName=pshaddel.conventional-branch). É simples mas têm instruções de como usar na página da extensão.

Tal como nos ramos, também temos tipos de commits:

- `build`: Alterações que afectam o sistema de construção ou dependências externas (exemplos de âmbitos: gulp, broccoli, npm)
- `ci`: Alterações nos nossos ficheiros de configuração e scripts de CI (exemplos de âmbitos: Travis, Circle, BrowserStack, SauceLabs)
- `docs`: Mudanças apenas na documentação
- `feat`: Um novo recurso
- `fix`: Uma correção de bug
- `perf`: Uma alteração de código que melhora o desempenho
- `refactor`: Uma alteração de código que não corrige um bug nem adiciona um recurso
- `style`: Alterações que não afectam o significado do código (espaços em branco, formatação, falta de ponto e vírgula, etc.)
- `tests`: Adicionar testes em falta ou corrigir testes existentes

E também temos uma extensão que facilita a seguir esta regra, [Conventional Commits](https://marketplace.visualstudio.com/items?itemName=vivaxy.vscode-conventional-commits). Podem ver como usar na página da extensão.

## Como submeter alterações ao código

1. Criar novo ramo para a funcionalidade, `F1` > `Conventional Branch` > escolher tipo de ramo > escrever nome do ramo (curto e tudo minúsculas)
    - Caso um ramo dessa funcionalidade já existe, usar esse ramo (mudar para esse ramo)
2. Fazer as alterações que precisas
3. Abrir o botão do Controle do Código-Fonte > clicar no botão com um círculo branco (Conventional Commits) > escolher tipo de commit > escrever nome do commit > escrever descrição longa se necessário
4. Clicar em `Confirmação` > no popup clicar Sim
    - Podem fazer mais commits se necessário
5. Clicar em `Sincronizar Alterações` para fazer push para o repositório
6. Clicar em `Criar solicitação de pull`
7. Confirmar se está tudo correto e clicar em `Create`
