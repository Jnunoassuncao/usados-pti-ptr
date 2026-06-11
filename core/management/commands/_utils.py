from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from faker import Faker

import json
import random
from pathlib import Path

from shapely.geometry import Point, shape

from core.models.endereco_model import EnderecoModel


def _gerar_coordenadas() -> tuple:
    """Gera coordenadas aleatórias dentro dos limites de Portugal."""
    ficheiro_geojson = Path(__file__).with_name("portugal.geo.json")
    with ficheiro_geojson.open("r", encoding="utf-8") as f:
        dados = json.load(f)
    pais = next(
        country
        for country in dados["features"]
        if country["properties"]["name"] in "Portugal"
    )

    feature = shape(pais["geometry"])
    minx, miny, maxx, maxy = feature.bounds

    while True:
        ponto = Point(random.uniform(minx, maxx), random.uniform(miny, maxy))  # nosec: B311
        if feature.contains(ponto):
            return float(ponto.y), float(ponto.x)


def _helper_criar_endereco(fake: Faker) -> EnderecoModel:
    """Cria o modelo EnderecoModel com dados fictícios."""
    numero = fake.building_number()
    numero_final = str(fake.random_int(min=0, max=15)) if numero == "S/N" else numero

    return EnderecoModel(
        rua=fake.street_name(),
        numero=numero_final,
        codigo_postal=fake.postcode(),
        cidade=fake.city(),
        distrito=fake.distrito(),
    )
