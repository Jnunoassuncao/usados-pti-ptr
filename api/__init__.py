from pathlib import Path

from ninja import NinjaAPI

from api.seguranca import jwt_auth

with Path(__file__).with_name("descricao.md").open() as f:
    descricao_api = f.read()

api = NinjaAPI(
    title="Usados API",
    description=descricao_api,
    auth=jwt_auth,
    version="1.0.0",
)
