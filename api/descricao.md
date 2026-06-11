## Autenticação API

Esta API utiliza o Auth0 para autenticação de utilizadores. Para interagir com a API, é necessário obter um token de acesso (access_token) através do processo de autenticação.

### Obter os tokens de acesso

1. Registe um utilizador através do endpoint especifico de cada tipo de utilizador:
  - **Cliente**: `POST /api/clientes`
  - **Empregado**: `POST /api/empregados`
  - **Doador**: `POST /api/doadores`
  - **Organizador**: `POST /api/organizadores`
  - **Administrador**: `POST /api/admins`
2. O endpoint irá devolver um URL para criar a conta através do Auth0.
3. Aceda ao URL fornecido e complete o processo de criação da conta. O Auth0 irá redirecioná-lo para uma página onde poderá ver o `access_token` e o `refresh_token`.
4. Guarde o `access_token` e o `refresh_token` apresentados no browser após a criação da conta.

### Autenticação nesta página

Clique no botão `Authorize` e preencha o campo consoante com o tipo de utilizador para o qual criou uma conta. Após clicar em `Authorize`, o token de acesso será adicionado aos cabeçalhos de todos os pedidos feitos a esta API.

### Renovação do token de acesso

Quando o `access_token` expirar, deverá fazer um pedido ao Auth0 para obter um novo token utilizando o `refresh_token`. O pedido deve ser feito para o seguinte endpoint:

`POST https://SEU_AUTH0_DOMAIN/oauth/token`

**Corpo do pedido:**
```json
{
  "grant_type": "refresh_token",
  "client_id": "SEU_AUTH0_CLIENT_ID",
  "refresh_token": "O_SEU_REFRESH_TOKEN"
}
```
