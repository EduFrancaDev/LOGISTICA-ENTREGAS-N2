"""Gera uma base sintética de treinamento com regras e variação controlada."""

import argparse
from random import Random

from armazenamento import Entrega, TIPOS_CARGA_LEGADOS, _gravar_entregas, carregar_trechos


def gerar_entregas(quantidade: int = 60, semente: int = 2026) -> list[Entrega]:
    rng = Random(semente)
    localidades = list(dict.fromkeys(
        local for trecho in carregar_trechos() for local in (trecho.origem, trecho.destino)
    ))
    entregas = []
    for numero in range(1, quantidade + 1):
        origem, destino = rng.sample(localidades, 2)
        tipo = rng.choice(TIPOS_CARGA_LEGADOS)
        prazo = rng.choice([4, 8, 12, 18, 24, 36, 48, 72, 96])
        peso = round(rng.uniform(1, 40), 1)
        prioritaria = prazo <= 12 or (tipo == "Perecíveis" and prazo <= 36)
        if rng.random() < 0.08:
            prioritaria = not prioritaria
        entregas.append(Entrega(
            f"ENT{numero:03d}", origem, destino, peso, prazo, tipo,
            "Alta" if prioritaria else "Normal",
        ))
    return entregas


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--quantidade", type=int, default=60)
    cli.add_argument("--semente", type=int, default=2026)
    cli.add_argument("--substituir", action="store_true", help="Substitui apenas o cadastro local por pedidos simulados.")
    args = cli.parse_args()
    if not args.substituir:
        cli.error("Use --substituir para gravar uma nova base e substituir o cadastro local.")
    if args.quantidade < 50:
        cli.error("Escolha pelo menos 50 registros.")
    _gravar_entregas(gerar_entregas(args.quantidade, args.semente))
