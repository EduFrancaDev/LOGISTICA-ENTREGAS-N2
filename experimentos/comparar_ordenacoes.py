"""Compara os três algoritmos com as mesmas chaves de prazo por cenário."""

import argparse
import csv
import tracemalloc
from pathlib import Path
from random import Random
from statistics import median
from tempfile import NamedTemporaryFile
from time import perf_counter_ns

from algoritmos.ordenacao import ALGORITMOS

TAMANHOS = (100, 500, 1000, 5000, 10000)
CENARIOS = ("Aleatória", "Crescente", "Decrescente")
RESULTADOS = Path(__file__).with_name("resultados.csv")
CAMPOS = (
    "algoritmo", "cenario", "registros", "tempo_ms", "comparacoes",
    "movimentacoes", "memoria_kib", "repeticoes", "semente",
)


def identidade(valor: int) -> int:
    return valor


def medir_memoria(algoritmo, entrada: list[int]) -> float:
    dados = entrada.copy()
    tracemalloc.start()
    try:
        algoritmo(dados, identidade)
        _, pico = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return pico / 1024


def comparar(tamanhos: tuple[int, ...], repeticoes: int, semente: int) -> list[dict]:
    rng = Random(semente)
    resultados = []

    for tamanho in tamanhos:
        # Prazos distintos em minutos, para controlar a ordem das entradas.
        crescente = [15 + indice * 4 for indice in range(tamanho)]
        aleatoria = crescente.copy()
        rng.shuffle(aleatoria)
        entradas = (aleatoria, crescente, crescente[::-1])

        for cenario, entrada in zip(CENARIOS, entradas, strict=True):
            print(f"{tamanho:>5} registros · {cenario}", flush=True)
            for nome, algoritmo in ALGORITMOS.items():
                tempos = []
                for _ in range(repeticoes):
                    dados = entrada.copy()
                    inicio = perf_counter_ns()
                    metricas = algoritmo(dados, identidade)
                    tempos.append((perf_counter_ns() - inicio) / 1_000_000)
                    if dados != crescente:
                        raise RuntimeError(f"{nome} retornou uma ordenação incorreta.")
                memoria = None
                if tamanho == max(tamanhos) and cenario == "Aleatória":
                    memoria = round(medir_memoria(algoritmo, entrada), 3)
                resultados.append(dict(zip(CAMPOS, (
                    nome, cenario, tamanho, round(median(tempos), 6),
                    metricas.comparacoes, metricas.movimentacoes, memoria,
                    repeticoes, semente,
                ), strict=True)))
    return resultados


def gravar_resultados(resultados: list[dict]) -> None:
    with NamedTemporaryFile(
        mode="w", encoding="utf-8", newline="", dir=RESULTADOS.parent, delete=False
    ) as arquivo:
        temporario = Path(arquivo.name)
        escritor = csv.DictWriter(arquivo, fieldnames=CAMPOS)
        escritor.writeheader()
        escritor.writerows(resultados)
    try:
        temporario.replace(RESULTADOS)
    finally:
        temporario.unlink(missing_ok=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--tamanhos", nargs="+", type=int, default=TAMANHOS)
    cli.add_argument("--repeticoes", type=int, default=3)
    cli.add_argument("--semente", type=int, default=2026)
    args = cli.parse_args()
    if min(args.tamanhos) < 2 or args.repeticoes < 1:
        cli.error("Informe tamanhos a partir de 2 e pelo menos uma repetição.")
    gravar_resultados(comparar(tuple(args.tamanhos), args.repeticoes, args.semente))
    print(f"Resultados gravados em {RESULTADOS}")
