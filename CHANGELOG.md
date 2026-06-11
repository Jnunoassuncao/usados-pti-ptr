# CHANGELOG


## v0.10.1 (2025-05-20)

### Bug Fixes

- Fix-alert-sucesso-e-login-required-views
  ([`41a3c80`](https://github.com/justbispo/usados/commit/41a3c804bceab4fbf7ec224afad9962b3441431c))

alert sucesso apenas aparece para atualizacao de dados, edicao de morada ou adicao de nova morada e
  foram adicionados login_required em algumas views


## v0.10.0 (2025-05-20)

### Features

- Password-remover-conta
  ([`72808db`](https://github.com/justbispo/usados/commit/72808db78c8504eb41b4e169d4dd86b59520be32))

necessario dar password correta atual para remover a conta de utilizador


## v0.9.0 (2025-05-20)

### Continuous Integration

- Corrige `deploy.yml` não obter a tag que contém o commit que criou um lançamento
  ([`7f3d02b`](https://github.com/justbispo/usados/commit/7f3d02be8eaa211c3c293578b09ef1266d609796))

### Features

- Validacao-moradas-dados_pessoais-sincrona
  ([`6e929c2`](https://github.com/justbispo/usados/commit/6e929c2f33f67809082d31fc63956013a7bcba0f))

a validacao dos dados de editar e adicionar moradas e de atualizar dados pessoais agora e feita de
  forma sincrona e antes da submissao dos forms


## v0.8.1 (2025-05-20)

### Bug Fixes

- Correção temporária para se poder criar um empregado
  ([`6a5ff4b`](https://github.com/justbispo/usados/commit/6a5ff4b7c49544954444f6e50ca142578f6f0e3b))

Neste momento, o empregado é criado de uma forma mais básica para ser mais fácil a demonstração na
  apresentação.

### Chores

- Adicionada possiblidade de ver todos os erros em `lint`
  ([`1e6c39c`](https://github.com/justbispo/usados/commit/1e6c39cfce09e9ba6e925b30ebc7c36b0ebe911d))

Com este commit, todos os linters correm, mesmo que um deles finalize com erro.

- Agora em `mise.dev.toml`, adicionada possiblidade de ver todos os erros em lint
  ([`843c42c`](https://github.com/justbispo/usados/commit/843c42cee3989113752d31b87b7fa82b21ef45bf))

- Atualiza ferramentas e dependências Python
  ([`cc13299`](https://github.com/justbispo/usados/commit/cc13299a59c6ce98294af2a3c947f0d5a46bb3d1))

- Corrige erro no passo dos linters
  ([`c5128a3`](https://github.com/justbispo/usados/commit/c5128a3e02c7a3212f839d28f7d4d76f8ebac6ac))

- Corrige README com nome errado da tarefa `sync-env`
  ([`a925a51`](https://github.com/justbispo/usados/commit/a925a516385abe50467de4ae64a5f1bb35f1b1bb))

- Corrige valor da variável `MISE_ENV` para os linters em `mise.ci.toml`
  ([`bad8cff`](https://github.com/justbispo/usados/commit/bad8cfff34f253391c5a65b97c8829bcac83a8f1))

- Corrige variável `DATABASE_URL` em falta em `mise.ci.toml`
  ([`017cfba`](https://github.com/justbispo/usados/commit/017cfba181e01a82a284d7d2ba39210534a9f4ac))

- Nova tentativa para corrigir erro no passo dos linters
  ([`9730631`](https://github.com/justbispo/usados/commit/97306310ceb875bec47e4fb0834b97be442a51a8))

Aparentemente a variável MISE_ENC não estava a ser passada para os processos criados com bash.

- Outra tentativa para corrigir erro nos linters
  ([`57ebaee`](https://github.com/justbispo/usados/commit/57ebaeeb2dbdcaf9bb782f7f0778ef9733284e9b))

### Continuous Integration

- Corrige `validar.yml` não acabar com erro se algum linter acabar com erro
  ([`97c940a`](https://github.com/justbispo/usados/commit/97c940a67eadee97436f8b35bc0bc62cacef65b4))

- Corrige multiplas coisas em CI
  ([`c6a7cad`](https://github.com/justbispo/usados/commit/c6a7cade5c7aaf376df0f77a77d91270758007bf))

Corrige comando do mise no ficheiro service do Systemd Corrige também o uso da tag correta durante o
  deploy.


## v0.8.0 (2025-05-15)

### Build System

- Renomeia `mise.prod.template.toml` para `mise.prod.toml`
  ([`1d17648`](https://github.com/justbispo/usados/commit/1d176485339c256447e38d053e7f316970a47650))

Não é necessário substituir variáveis em `mise.prod.toml`, ele lê as variáveis a partir do Google
  Cloud (usando o gcloud).

### Chores

- Adiciona opções a `settings.py` para funcionar em HTTP
  ([`1009130`](https://github.com/justbispo/usados/commit/1009130025c3f7750e95fe0d2e9139ae7e10529e))

A comunicação entre os load balancers e os servidores Django será feita por HTTP, enquanto que a
  comunicação feita entre o exterior e os load balancers será em HTTPS.

### Continuous Integration

- Adiciona possibilidade de correr manualmento o workflow de deploy
  ([`dd51a11`](https://github.com/justbispo/usados/commit/dd51a11cb3fd5ebade1cc45e43e6b9bb6e4c08aa))

- Adiciona script para deploy e ficheiro de serviço de Systemd
  ([`d1c3737`](https://github.com/justbispo/usados/commit/d1c3737ce2b1ff217a24f1827823196e0ef12e82))

- Altera `deploy.yml` para iniciar e conectar à VM e correr o script de deploy
  ([`bca4219`](https://github.com/justbispo/usados/commit/bca4219fc5bb7c4cd73f538e99351b5394c0b0cc))

- Corrige comando do Github obsolento
  ([`365587e`](https://github.com/justbispo/usados/commit/365587ef07ecd2c571899493119ddb4e676c2d96))

- Verifica se uma tag foi criada com `criar-lancamento.yaml` andtes de realizar o deploy
  ([`8a7774b`](https://github.com/justbispo/usados/commit/8a7774b3c9abc086d55b60a7150c443629320252))

Garante também que mesmo que o gcloud tenha dado erro, continua a execução do workflow e, se
  necessário, desliga a VM.

### Features

- Melhoria na manifestacao de interesse e notificacoes
  ([`45a9032`](https://github.com/justbispo/usados/commit/45a903242f78c9c5a3a2c148c519aa9a478188d9))

- **blog**: Manifestacao de interesse
  ([`a90bc5c`](https://github.com/justbispo/usados/commit/a90bc5ce23f275e2747449be24e901bdabab3693))

### Refactoring

- Corrige multiplos pequenos erros dos ficheiros HTML e JS
  ([`67da507`](https://github.com/justbispo/usados/commit/67da5073fe3fcdf384b135a041bf941b0f68a706))

- Corrige multiplos pequenos erros no ficheiros Python
  ([`78bc316`](https://github.com/justbispo/usados/commit/78bc3164a6f0b23d3f8725f41ab4416d0f784710))


## v0.7.0 (2025-05-15)

### Features

- Historico-compras-funcional
  ([`1eb8aff`](https://github.com/justbispo/usados/commit/1eb8aff50ad66796c60aaaf6c4a2a9b3778cfde8))

o utilizador consegue ver o seu historico de compras e os detalhes de cada compra


## v0.6.0 (2025-05-14)

### Features

- Demonstracao de interesse
  ([`b941bff`](https://github.com/justbispo/usados/commit/b941bffb885a0e75bab12f2451ed881604b6beb5))


## v0.5.0 (2025-05-14)

### Chores

- Adiciona mais linters e formatadores de código
  ([`4faed41`](https://github.com/justbispo/usados/commit/4faed41439ab3144cfa64f21b14872e7b332b8ba))

- Adiciona sugestões de ghalint aos workflows
  ([`bab08c6`](https://github.com/justbispo/usados/commit/bab08c62dafcc62c7bb10389da4505ac87a7ad62))

### Features

- Notificacoes e barra de pesquisa
  ([`809e716`](https://github.com/justbispo/usados/commit/809e7166da4f305b4c0f9aa572706dfe8f5d2472))


## v0.4.0 (2025-05-14)

### Features

- Adicionar Equipamento e FIchas, Fix da lista de Equipamentos
  ([`cb10601`](https://github.com/justbispo/usados/commit/cb10601491687b28c61f4277ceb4d0527b3886d2))


## v0.3.2 (2025-05-13)

### Bug Fixes

- Atualizar-dados-contacto-validacao-fix
  ([`0685aca`](https://github.com/justbispo/usados/commit/0685acaf8029e198952f7419f27d7c8ccf7fc76c))

contacto ja existente da erro


## v0.3.1 (2025-05-13)

### Bug Fixes

- Atualizar-dados-username-fix
  ([`a7bb650`](https://github.com/justbispo/usados/commit/a7bb65096fb04f53781c88651033534d16d68c63))

username agora atualiza corretamente


## v0.3.0 (2025-05-13)

### Features

- Atualizar-dados-melhoradas-nif-e-validacao
  ([`f40cb02`](https://github.com/justbispo/usados/commit/f40cb028fd476f08cb9f51c3e00b9f32f91edabc))

nif adicionada a atualizacao de dados e validacao melhorada


## v0.2.1 (2025-05-13)

### Bug Fixes

- Validacao-erro-fix-bug
  ([`9d362a1`](https://github.com/justbispo/usados/commit/9d362a13328ccff45201ddc3f4ed362529ee6ace))


## v0.2.0 (2025-05-13)

### Features

- Demonstracao de interesse pelo cliente
  ([`9703f5b`](https://github.com/justbispo/usados/commit/9703f5b0013ac11a62c466165b0b9c1fca50dc66))


## v0.1.12 (2025-05-13)

### Bug Fixes

- Novo commit vazio para acionar um novo lançamento
  ([`98ab13b`](https://github.com/justbispo/usados/commit/98ab13b603998fe7f16884e7505d3fdf519fc430))


## v0.1.11 (2025-05-13)

### Bug Fixes

- Corrige erro no `deploy.yml` quando não consegue confirmar operação
  ([`8f2b252`](https://github.com/justbispo/usados/commit/8f2b2529ce21b53f148dc33cc990c7981f7ece22))

Como a sessão não é interativa, não era possível confirmar uma ação. A opção `--quiet`
  automaticamente aceita as ações com as respostas predefinidas.


## v0.1.10 (2025-05-13)

### Bug Fixes

- Possível última correção para a conexão à VM em `deploy.yml`
  ([`7dc3f2e`](https://github.com/justbispo/usados/commit/7dc3f2ee28903fc6a5dddbcbfcecfed4ea12d6b2))


## v0.1.9 (2025-05-13)

### Bug Fixes

- Novo commit vazio para acionar um novo lançamento
  ([`c5955c5`](https://github.com/justbispo/usados/commit/c5955c505f29287b9419f54b5d5f0fa1a536fd3a))


## v0.1.8 (2025-05-13)

### Bug Fixes

- Novo commit vazio para acionar um novo lançamento
  ([`abb291c`](https://github.com/justbispo/usados/commit/abb291c4887a60900a60c74f9770a07f5c341d5a))


## v0.1.7 (2025-05-13)

### Bug Fixes

- Novo commit vazio para acionar um novo lançamento
  ([`1e82e84`](https://github.com/justbispo/usados/commit/1e82e84712a20fba07072e3c35b1118e13bf447b))


## v0.1.6 (2025-05-13)

### Bug Fixes

- Novo commit vazio para acionar um novo lançamento
  ([`f43c4f8`](https://github.com/justbispo/usados/commit/f43c4f83cf8f20d612a7d7e714449364e292b4ab))


## v0.1.5 (2025-05-13)

### Bug Fixes

- Nova tentativa para corrigir workflow não correr
  ([`e44c829`](https://github.com/justbispo/usados/commit/e44c82921312dd7502c261c1af6d00397ce26722))


## v0.1.4 (2025-05-13)

### Bug Fixes

- Novo commit vazio para acionar um novo lançamento
  ([`195ff5d`](https://github.com/justbispo/usados/commit/195ff5d766d6798e0b7c4c9eabf4bb9b222fce1d))


## v0.1.3 (2025-05-13)

### Bug Fixes

- Usa um token pessoal em vez do GITHUB_TOKEN em `criar-lancamento-yml`
  ([`fc3cf76`](https://github.com/justbispo/usados/commit/fc3cf762780e852da980ab718b0bac09b340fd45))


## v0.1.2 (2025-05-13)

### Bug Fixes

- Novo commit vazio para acionar um novo lançamento
  ([`7609f9f`](https://github.com/justbispo/usados/commit/7609f9f62f4bcfed006646eabb2e372bba9aa072))

### Continuous Integration

- Pequeno teste para encontrar erro na realização do deploy
  ([`8a4dc5b`](https://github.com/justbispo/usados/commit/8a4dc5bcca923bc0a877ae2d9943752d27e8c570))

- Pequeno teste para encontrar erro na realização do deploy v2
  ([`8424963`](https://github.com/justbispo/usados/commit/84249638ad8ba33f2c67288189d256e3b4395a40))


## v0.1.1 (2025-05-13)

### Bug Fixes

- Novo commit vazio para acionar um novo lançamento
  ([`43231c7`](https://github.com/justbispo/usados/commit/43231c73ec636a1b4f7b67717563efb27da129d4))


## v0.1.0 (2025-05-12)

### Bug Fixes

- Adiciona a biblioteca Pillow, sem ela o servidor não corre
  ([`9c44090`](https://github.com/justbispo/usados/commit/9c4409042ca4e9b71b7d14ba9b3d680ef26fa8a3))

- Adiciona migrações depois de adicionados multiplos modelos
  ([`c8e0a79`](https://github.com/justbispo/usados/commit/c8e0a79d08f8de1ce83dd2cb3a7b75df071f5137))

Corrige também alguns erros detetados pelo django e ruff

- Corrige alguns pequenos erros detetados
  ([`7336b9d`](https://github.com/justbispo/usados/commit/7336b9db2631c1d73cd4648c2c37e6521c9058c5))

- Corrige caminho errado no comando do djLint em `mise dev:format`
  ([`3f9087e`](https://github.com/justbispo/usados/commit/3f9087ecb4a7b95db159dda7a9fa37fcf098595c))

- Corrige falta de botões nas páginas
  ([`0db5e14`](https://github.com/justbispo/usados/commit/0db5e14ddb26bec50dfcc822651b3b3f99a55e08))

Num PR anterior removi o link para o Font Awesome sem que tivesse substituido pela implementação
  correta.

- Corrige falta de docstring que dava erro em CI
  ([`53b74aa`](https://github.com/justbispo/usados/commit/53b74aa80f2ee4e2a383da8f78be7cfb13cc81e6))

- Corrige falta de import de gestao_excecoes
  ([`b365219`](https://github.com/justbispo/usados/commit/b3652194824ab335ede00ac670159d15aa307203))

Este import não é usado mas é necessário para que o Django Ninja veja o ficheiro. A falta deste
  import impediu que a demonstração da API funcionasse na última apresentação.

- Corrige linha que adiciona o django_browser_reload
  ([`78c6aee`](https://github.com/justbispo/usados/commit/78c6aeeb1f961611f725dfa27e5c7fbcf42b8867))

- Fix api do carrinho
  ([`48aab36`](https://github.com/justbispo/usados/commit/48aab36ca37f8d88e2d422b2d09fac36fb6783a7))

- Fix-validacao-erros-editar-morada-faturacao
  ([`1c822bb`](https://github.com/justbispo/usados/commit/1c822bba3dfc00865f5a2db6e977b5482640c32e))

editar morada faturacao validacao erros fixed

- Pequenas correções na parte do cliente
  ([`9377f10`](https://github.com/justbispo/usados/commit/9377f1006aa2eaa543334d9e735d112fa51a6ea4))

- Pequenas correções na parte do empregado
  ([`b8e8e69`](https://github.com/justbispo/usados/commit/b8e8e69041a012b0805b32596f29c1bd17f5340b))

- Remove ficheiros que não são necessários
  ([`49e6d8b`](https://github.com/justbispo/usados/commit/49e6d8b5fd4d726657bac9e70bb3847f455f1756))

- Remove variáveis do Auth0, que ainda não está implementado
  ([`408c4fa`](https://github.com/justbispo/usados/commit/408c4fa6acc088745277f393bca552cc7ecd53b8))

- Remove yamlfmt da tarefa `dev:format`
  ([`f9288f6`](https://github.com/justbispo/usados/commit/f9288f6d9afe66a4bc2aaa0ee28bef5122fb4e0a))

- Tenta outra opção para corrigir erro em CI
  ([`c13b2f9`](https://github.com/justbispo/usados/commit/c13b2f92cd77c8d8911b2bc890fe2802919cf0b7))

### Chores

- Adiciona biblioteca do Python `requests`
  ([`ff8d6cb`](https://github.com/justbispo/usados/commit/ff8d6cba8f296e0e35ed9bf7f7327233d1fb636c))

Adiciona também authlib, mas ainda não será utilizado.

- Adiciona passo no pre-commit para verificar mensagem do commit
  ([`38a109e`](https://github.com/justbispo/usados/commit/38a109e6d9131748e3582cc14b27c46c863080da))

Verifica se a mensagem do commit segue a convenção Conventional Commits.

- Adiciona pre-commit hook para exportar a especificação OpenAPI para um ficheiro JSON
  ([`c32131b`](https://github.com/justbispo/usados/commit/c32131b00f61b1c202616494427e9827abdb6c14))

- Adicionada tarefa para atualizar dependências Python do projeto
  ([`cca296d`](https://github.com/justbispo/usados/commit/cca296d4162bbdfdf9c686d62482bc277732c6d1))

- Adicionar bit executável a `postCreateCommand.sh`
  ([`7d967f6`](https://github.com/justbispo/usados/commit/7d967f61a6d7c53de3e0b552e5e0737246ee39d5))

Adicionado também mensagem de aviso sobre mensagem que podem aparecer durante a compilação do
  container.

- Adicionar confiduração do mise
  ([`31550b0`](https://github.com/justbispo/usados/commit/31550b0a131a900be9b6c7dc8cf934a82431f330))

- Adicionar configuração do Biome
  ([`1f9953a`](https://github.com/justbispo/usados/commit/1f9953ac8efdc8a648aecedb66e0b4a5d91522d0))

- Adicionar configuração do pre-commit
  ([`31fe688`](https://github.com/justbispo/usados/commit/31fe68813d51c6f02734f1508c48206af24e1542))

- Adicionar configuração do taplo
  ([`51ff1fa`](https://github.com/justbispo/usados/commit/51ff1fa68af976ea8e20f35f4e6693d8cbf7d6c8))

- Adicionar configuração do yamlfmt
  ([`411675a`](https://github.com/justbispo/usados/commit/411675a9d5261dad22d7e248d0e7a3ce4e8002c5))

- Adicionar configuração Python do projeto
  ([`0aa2dd9`](https://github.com/justbispo/usados/commit/0aa2dd9cb98239b7694c97d07b23e681524ea08a))

- Adicionar definições do Git
  ([`859b10c`](https://github.com/justbispo/usados/commit/859b10cb8cde9b587d24b40c450104b894f1a365))

- Adicionar definições do VS Code
  ([`92159da`](https://github.com/justbispo/usados/commit/92159da37c7b1e0b4bc21d1ce67c1955d052e868))

- Adicionar devcontainer.json
  ([`e0ff302`](https://github.com/justbispo/usados/commit/e0ff302692bd46ee75ac00e0da9607f2e05323df))

- Adicionar mais extensões ao VS Code
  ([`4706714`](https://github.com/justbispo/usados/commit/4706714627e63f94d5bd78224c4b5a0c6e277931))

Adicionadas extensões Conventional Branch e Conventional Commits. Alterado também o URL da base de
  dados.

- Alterações às definições do VS Code
  ([`3ac8e30`](https://github.com/justbispo/usados/commit/3ac8e30aa236c55868034acc2c185bd9b36facdf))

- Atualiza bulma
  ([`cc864ed`](https://github.com/justbispo/usados/commit/cc864edd49daccf97121b6c8aa05b335ed224706))

- Atualiza bulma
  ([`e21bfed`](https://github.com/justbispo/usados/commit/e21bfed21083ab783592f93b6709bf68c9cbc257))

- Atualiza versão do Python, exclui avisos desnecessários no pytest
  ([`8b4e40b`](https://github.com/justbispo/usados/commit/8b4e40b831cabbf26edaf3f3dff57d1ac685c0b9))

- Corrige extensão do ruff não funcionar no VS Code
  ([`890dfb2`](https://github.com/justbispo/usados/commit/890dfb26ab3654378ddb27b1319d1707e4de6e7d))

- Corrige mypy não estar instalado em CI
  ([`601f9e9`](https://github.com/justbispo/usados/commit/601f9e996730dcf557b34f0dce2c3bfdec627631))

- Corrigir comandos em `postCreateCommand.sh`
  ([`f8d04c4`](https://github.com/justbispo/usados/commit/f8d04c44495a42a6507a39856cb4411f3b956f92))

Corrige os comandos para instalar pre-commits e script para autocompletar comandos do mise.

- Corrigir erro em `devcontainer.json`
  ([`2bfa2d8`](https://github.com/justbispo/usados/commit/2bfa2d898164bcbd41fe43cd4bd44ee6658dd3d4))

- Divide bibliotecas do Python para cada contexto
  ([`e94177d`](https://github.com/justbispo/usados/commit/e94177d53c95784f7afe686a4e733c24aed04347))

- Divide mise.toml em vários ficheiros
  ([`c7f759a`](https://github.com/justbispo/usados/commit/c7f759a14b5e1fc0cae2b9ee7d4638af8bf26f0b))

A divisão ajuda a que tenhamos diferentes programas, variáveis e tarefas para cada contexto (dev, ci
  e prod).

- Faltava tipo do formato da versão em `pyproject.toml`
  ([`095afbe`](https://github.com/justbispo/usados/commit/095afbe5dd801681b6871815b94236f3ce7ac6ea))

- Impede biome de analisar ficheiros do Leaflet
  ([`fa3ad9f`](https://github.com/justbispo/usados/commit/fa3ad9f5ae362a8844de35baf3bc79d408d67f53))

Os ficheiros são muito grande e tornam a análise mais lenta.

- Mover a tarefa `dev:setup` para um ficheiro à parte
  ([`7f71e25`](https://github.com/justbispo/usados/commit/7f71e25f7f0b05268d776c6825cb2777eaf65cfb))

Esta tarefa é mais indicada para ficar no fisheiro bash e ser chamado no ficheiro devcontainer.json

- Mudar do basedpyright para o mypy
  ([`629e70b`](https://github.com/justbispo/usados/commit/629e70bb2b99f68df77edcf9a832df47d08bbf0c))

O projeto precisa de type hints para o django e outras bibliotecas e a melhor biblioteca de type
  hints para o django só funciona com o mypy. Cria stubs para as bibliotecas que não tenham type
  hints, para esconder erros do mypy. Atualiza alguns programas.

- Multiplas alterações
  ([`9dba74c`](https://github.com/justbispo/usados/commit/9dba74cc0923af261a610673eb80d5994529edb8))

Atualiza dependências do Python. Atualiza programas geridos pelo mise. Adiciona tarefa para aplicar
  migrações na base de dados. Adiciona programa para testar a API.

- Multiplas alterações pequenas
  ([`25d32f8`](https://github.com/justbispo/usados/commit/25d32f8e9dcc5fb2a1f88e5ab4d77f0f00408951))

- Programas atualizados - Removida regra de lint ignorada do Ruff - Adicionadas 2 extensões do VS
  Code para facilitar desenvolvimento dos templates

- Obriga o pre-commit a adicionar a especificação OpenAPI gerada ao commit
  ([`865f606`](https://github.com/justbispo/usados/commit/865f6069e5c9e38432419efb04957eab38924d42))

- Remove base de dados incorretamente adicionada ao repositório remoto
  ([`14f690a`](https://github.com/justbispo/usados/commit/14f690a4fba91ad34d4577eb18a3833c9b4992aa))

- Remove extensão Redocly OpenAPI
  ([`9d32436`](https://github.com/justbispo/usados/commit/9d324364ccc186a19501cc03787fa4718596da02))

Já não é necessária porque não estamos a editar ficheiros OpenAPI. Evita que sejam mostrados erros
  no ficheiro `api/openapi.json`

- Remove pacote Python django-countries desnecessário
  ([`4fdfbce`](https://github.com/justbispo/usados/commit/4fdfbce379fc7cd8e211381f47d318cef1807765))

- Remove referências a basedpyright, corrige tarefa `dev:lint`
  ([`dc523a1`](https://github.com/justbispo/usados/commit/dc523a1c2fdb33929a71ca61532d03c2b45dffc4))

- Remove yamlfmt, atualiza algumas dependências
  ([`f2a7c37`](https://github.com/justbispo/usados/commit/f2a7c377511d3309c983926f09664fd93cb2b0e7))

A extensão YAML do VS Code e o yamlfmt formatam de forma diferente. Decidi remover o yamlfmt porque
  os ficheiros yaml idealmente nunca serão alterados com frequência.

### Code Style

- Corrige formatação em alguns ficheiros
  ([`4b998f2`](https://github.com/justbispo/usados/commit/4b998f23dc08cf61e6389ab471b48c97183e40f7))

### Continuous Integration

- Adiciona `RUST_LOG=debug` ao comando `ci:sync`
  ([`b42abf0`](https://github.com/justbispo/usados/commit/b42abf0dfaa42b62a94f5f8c664059731350daee))

- Adiciona flag `RUST_LOG=debug` a `ci:sync`
  ([`58a29d3`](https://github.com/justbispo/usados/commit/58a29d317b2ccec609882352d1de449701476fe4))

CI parou neste passo novamente, talvez dê para perceber porquê.

- Adicionar workflow para validar código
  ([`9ffcb0f`](https://github.com/justbispo/usados/commit/9ffcb0fe5c2919c0f50c167fa6aff9d60404475c))

- Alterar forma como mise faz o setup do ambiente virtual em CI
  ([`cc9b38d`](https://github.com/justbispo/usados/commit/cc9b38d6361cfccbeab91524fb56310c19f82cad))

CI agora usa `mise ci:sync`, que inclui a opção `--frozen` para usar o lockfile como a fonte

- Corrige erro do djlint quando formata fircheiros HTML
  ([`87d261d`](https://github.com/justbispo/usados/commit/87d261d820ed2c3499aabb29622ef81061695ac7))

- Corrige erro que aparece quando `criar-lancamento.yml` corre
  ([`16ce12d`](https://github.com/justbispo/usados/commit/16ce12de86ca2c8eaa2cda2b6bbac5d5423b335f))

- Corrige falha no workflow `criar-lancamento.yml`
  ([`62d5db8`](https://github.com/justbispo/usados/commit/62d5db8070e93d95b77601e502209c727a132eee))

- Corrige mypy não estar instalado em CI v2
  ([`e55806a`](https://github.com/justbispo/usados/commit/e55806abc5e76112a1461edbe61b02b849fbaff6))

- Corrige mypy não estar instalado em CI v3
  ([`dfc9bea`](https://github.com/justbispo/usados/commit/dfc9bea7c97473c6cd3ee7e24e5d5f2910024612))

- Corrige permissão de `verificar_mudancas_upstream.sh`
  ([`42126ed`](https://github.com/justbispo/usados/commit/42126ed5c71dd4310e8f181824c7f8e280baddca))

- Corrigir erro em validar.yml
  ([`2a8fd5e`](https://github.com/justbispo/usados/commit/2a8fd5e133488c935b41749ae71460cd2c2ef783))

- Cria workflow para criar lançamento automaticamente
  ([`0788a4a`](https://github.com/justbispo/usados/commit/0788a4a1b10db074624029531c2bd486ddaed0a5))

- Exclui `api/openapi.json` da análise do Biome
  ([`de7a81d`](https://github.com/justbispo/usados/commit/de7a81df8375720c63f22537f8386b8ebe84b821))

- Primeira iteração do workflow de deploy
  ([`6991a7f`](https://github.com/justbispo/usados/commit/6991a7f7c47edf1b97e1200764c028582b192ec3))

- Remove flag para mostrar mais informações em `ci:sync`
  ([`286439b`](https://github.com/justbispo/usados/commit/286439bc2aeab3af2b8caba5b1890edb1ad153ce))

- Remove tentativa de guardar ouput the erros em CI
  ([`e2298f6`](https://github.com/justbispo/usados/commit/e2298f612b4e5aa182b811338de6bca8155e7a03))

- Remove workflow para deploy adicionado mais cedo por engano
  ([`970bc84`](https://github.com/justbispo/usados/commit/970bc845815463dfbbe218c322ec42af49c76902))

### Documentation

- Adiciona documentação de como submeter pull requests
  ([`a296b2f`](https://github.com/justbispo/usados/commit/a296b2f48bf0519d953c741ee2d19147a227742b))

- Adicionar info sobre como fazer setup, comandos e como contribuir
  ([`6d7246f`](https://github.com/justbispo/usados/commit/6d7246fd1bbd33472b0375859d89647039d1d7d2))

- Adicionar linha relacionada com podman
  ([`a3da661`](https://github.com/justbispo/usados/commit/a3da661b46ef92badb856d7322d78b623ebb59fd))

A extensão Dev Containers espera que seja usado o Docker para criação de containers. Este commit
  altera o caminho do Docker para procurar o executável do Podman.

- Corrige e adiciona documentação às funções
  ([`c87722e`](https://github.com/justbispo/usados/commit/c87722edadea4a8f6bd74e55e92d3eecbdc0dbc9))

Converte também esquema de endereço de Schema para ModelSchema.

- Corrige erro no README
  ([`c1fba70`](https://github.com/justbispo/usados/commit/c1fba70c7854228ca3fce2762d21c68279cff162))

- Corrige falta de """ no commit anterior
  ([`c33861f`](https://github.com/justbispo/usados/commit/c33861fa84f85592dd081812372354d75786dcd0))

Este erro também impedia CI de passar em erros.

- Openapi.json
  ([`3dc4e15`](https://github.com/justbispo/usados/commit/3dc4e150ef7ec24be14ccdc31917d7fa3d189bec))

### Features

- Adiciona biblioteca para suporte a auto-recarregar página
  ([`ca17591`](https://github.com/justbispo/usados/commit/ca1759173840a0c06119a5b929f501a654284ea2))

Quando `debug` é `true`, sempre que alguma alteração seja feita no código, a biblioteca deteta as
  alterações e recarrega a página no browser.

- Adiciona campos ao popup das lojas
  ([`b93238b`](https://github.com/justbispo/usados/commit/b93238b078e8cb144ee01b5a2b4be188e89e978a))

- Adiciona comando a `dev:server` para juntar todos os ficheiros JS, CSS e imagens na pasta `assets`
  ([`2d167d3`](https://github.com/justbispo/usados/commit/2d167d3570c733c4fbb045865b16b6bfdc725d99))

- Adiciona endpoint API para testar a API
  ([`4dfa973`](https://github.com/justbispo/usados/commit/4dfa9733aa32b0c396c4d39cf0516a54d6816d09))

- Adiciona ficheiro HTML para testar a configuração
  ([`97604ab`](https://github.com/justbispo/usados/commit/97604ab896ce62db7984670b994cd480f2652d09))

- Adiciona ficheiros com funções para lidar com criar obter e atualizar modelos
  ([`1c593cf`](https://github.com/justbispo/usados/commit/1c593cf56825337d55fb374543c3534c04bff1c9))

- Adiciona ficheiros relacionados com as lojas
  ([`c1c23be`](https://github.com/justbispo/usados/commit/c1c23be300aceb6f5da09cc9bc573b8b0b9cf86c))

- Adiciona ficheiros relacionados com os doadores
  ([`30b6e9b`](https://github.com/justbispo/usados/commit/30b6e9b738655116bc9c0dac174072b2e6905b82))

- Adiciona ficheiros relacionados com os organizadores
  ([`30ddc21`](https://github.com/justbispo/usados/commit/30ddc219f1bdcfb7f78e884d7f77ef1224037d43))

- Adiciona ficheiros static, favicon e estilo simples no HTML
  ([`9e39de3`](https://github.com/justbispo/usados/commit/9e39de3d73be640b29132fcdd859b66bd9391d01))

Adicionadas bibliotecas htmx e Bulma.

- Adiciona gestão de exceções
  ([`5861f83`](https://github.com/justbispo/usados/commit/5861f83f6d70e74ecdbf2f20f38efcf77a2e5d10))

Permite devolver à API a mensagem correta com todos os erros.

- Adiciona models para Cliente, Empregado e Endereço
  ([`3aeb5f2`](https://github.com/justbispo/usados/commit/3aeb5f27701b967db6fc65f0679ae6e24310c906))

- Adiciona os endpoints da API
  ([`7086076`](https://github.com/justbispo/usados/commit/70860764578c9a1f5ff96624e6ef0a7ffb74c383))

- Adiciona os ficheiros adicionais do Django
  ([`d3df3fb`](https://github.com/justbispo/usados/commit/d3df3fbf017401eeaced46bc3e76533dc3244b67))

Os ficheiros foram gerados com o comando `django-admin startproject usados .` e alterados para a
  nossa configuração.

- Adiciona os ficheiros do Leaflet
  ([`06a73b5`](https://github.com/justbispo/usados/commit/06a73b55becf4ffa633be0e4e9c6c9f627b9518f))

- Adiciona schemas para Cliente, Empregado e Endereço
  ([`241cfdf`](https://github.com/justbispo/usados/commit/241cfdf43f198d357ee5e2a3460ed255fe14316e))

- Adiciona validador para as coordenadas
  ([`83ad308`](https://github.com/justbispo/usados/commit/83ad308b3f0cfaf193cdaf9c7b480cbcf4b56c8e))

- Adicionar exceções personalizadas usadas no projeto
  ([`dca10a8`](https://github.com/justbispo/usados/commit/dca10a89fd28ebdd14b50c85fc1a6084c13e28c0))

- Alteração do workflow `criar-lancamento.yml`
  ([`3330781`](https://github.com/justbispo/usados/commit/3330781a965d9ad1db3c361f9d08204a95c75e8b))

Provavelmente o workflow python-semantic-release também é necessário

- Api do carrinho
  ([`fcae5e5`](https://github.com/justbispo/usados/commit/fcae5e5c6235b159ae61ba0a97b1262d74d68171))

- Commit vazio para acionar um novo lançamento
  ([`3126b78`](https://github.com/justbispo/usados/commit/3126b78527dc19308376ff1375bc3022f9ef4566))

- Editar-moradas
  ([`5cea760`](https://github.com/justbispo/usados/commit/5cea7608f99d258077c840c38421be672863f43b))

edicao moradas

- Elimina-moradas
  ([`9c3fdb7`](https://github.com/justbispo/usados/commit/9c3fdb79259b560af4d183cbafac91c6e35c4cd4))

elimina moradas de entrega e faturacao

- Exibicao de equipamentos na pagina dos produtos
  ([`4f07a16`](https://github.com/justbispo/usados/commit/4f07a16784d08029f6dd46d653bf6449086edb16))

- Feature: adicionar-editar-moradas-mais-alerts-sucesso
  ([`ea7cc6b`](https://github.com/justbispo/usados/commit/ea7cc6bc7fb2cd1a5328f27fe6c9dfcb5f0a3079))

utilizador pode adicionar moradas na sua pagina de conta de cliente, pode tambem editar e estao
  agora feitos os alerts de sucesso de atualizacao de dados

- Implementação do mapa para lojas
  ([`04757e3`](https://github.com/justbispo/usados/commit/04757e364cafd5472f02f789a5d49d626d376b54))

- Melhorias na Compra e no Carrinho
  ([`85511b0`](https://github.com/justbispo/usados/commit/85511b03944be2f65ba7cdd0a6df35c6d86aa861))

- Nova tentativa para criar um novo lançamento
  ([`22de162`](https://github.com/justbispo/usados/commit/22de16298530a1696d46b2aeaba52191cfef7323))

- Nova tentativa para criar um novo lançamento
  ([`609191c`](https://github.com/justbispo/usados/commit/609191ce83f9041775f9baf99b76eb39d61f0eba))

- Preparar para v0.1.0
  ([`0317804`](https://github.com/justbispo/usados/commit/0317804e3340934ed0c6e4727ad2eda083f66f1f))

- Separa API, website, testes e as funções usadas pelos dois em pastas diferentes
  ([`48c5052`](https://github.com/justbispo/usados/commit/48c50527aa04120e3d0325b18a72e7515105c8ff))

Usamos uma BD SQLite para testar enquanto a BD PostgreSQL não está pronta.

- Teste de pesquisa
  ([`52c87f3`](https://github.com/justbispo/usados/commit/52c87f35eadf962fd353674001f5b7e7aa0a4664))

- Transacao carrinho e empregado feature
  ([`a4e818f`](https://github.com/justbispo/usados/commit/a4e818fd1e4a4e6b1b2f827884dfc892157589e2))

- Validacao-moradas-completa/melhorias-em-geral-pagina-cliente
  ([`89afc63`](https://github.com/justbispo/usados/commit/89afc63dc613f5931ba3d9871dc9866573f8e927))

melhorias em geral na pagina cliente, em especial na parte de moradas

### Refactoring

- Altera a forma como functiona a parte do empregado
  ([`7bc8d78`](https://github.com/justbispo/usados/commit/7bc8d782292e36e1fa044716279422635c264d97))

Esta alteração permite que tanto o website como a API usem o mesmo form para validar e criar os
  empregados. Os restantes (cliente, organizador, etc) irão ser alterados para esta nova forma mais
  tarde.

- Converte a parte do cliente para a nova forma usando os forms
  ([`30e871c`](https://github.com/justbispo/usados/commit/30e871c68d901b4b63dd59688f0f2011d49fc8a3))

Adiciona também os endpoints PUT e DELETE

- Move código CSS e JS para ficheiros em separado
  ([`b0a7520`](https://github.com/justbispo/usados/commit/b0a75207e5bb6272c8e6c926b6d2a88e80c57c65))

- Muda forma como `urls.py` importa a API
  ([`2edf2dc`](https://github.com/justbispo/usados/commit/2edf2dc459108d82b2afc3d841d191a313110cfb))

- Remove diretiva não usada do Ruff no código
  ([`975cece`](https://github.com/justbispo/usados/commit/975cecec5b410c23e0d9ca1df8234b844c2206aa))

### Testing

- Adiciona teste exemplo para ignorar erro do pytest em CI
  ([`646cc89`](https://github.com/justbispo/usados/commit/646cc89481fc166dc5636d98c564a4fb689163f1))
