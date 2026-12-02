"""Três ordenações próprias, com contagem de comparações e escritas."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any


@dataclass
class Metricas:
    comparacoes: int = 0
    movimentacoes: int = 0


def heap_sort[T](dados: list[T], chave: Callable[[T], Any]) -> Metricas:
    metricas = Metricas()

    def descer(raiz: int, limite: int) -> None:
        while (esquerdo := 2 * raiz + 1) < limite:
            maior = esquerdo
            direito = esquerdo + 1
            if direito < limite:
                metricas.comparacoes += 1
                if chave(dados[maior]) < chave(dados[direito]):
                    maior = direito

            metricas.comparacoes += 1
            if chave(dados[maior]) <= chave(dados[raiz]):
                return
            dados[raiz], dados[maior] = dados[maior], dados[raiz]
            metricas.movimentacoes += 2
            raiz = maior

    for raiz in range(len(dados) // 2 - 1, -1, -1):
        descer(raiz, len(dados))
    for fim in range(len(dados) - 1, 0, -1):
        dados[0], dados[fim] = dados[fim], dados[0]
        metricas.movimentacoes += 2
        descer(0, fim)
    return metricas


def quick_sort[T](dados: list[T], chave: Callable[[T], Any]) -> Metricas:
    metricas = Metricas()
    pilha = [(0, len(dados) - 1)]

    while pilha:
        inicio, fim = pilha.pop()
        while inicio < fim:
            # Lomuto, com o último elemento como pivô.
            pivo = chave(dados[fim])
            posicao = inicio
            metricas.comparacoes += fim - inicio
            for indice in range(inicio, fim):
                if chave(dados[indice]) <= pivo:
                    if indice != posicao:
                        dados[indice], dados[posicao] = dados[posicao], dados[indice]
                        metricas.movimentacoes += 2
                    posicao += 1
            if posicao != fim:
                dados[posicao], dados[fim] = dados[fim], dados[posicao]
                metricas.movimentacoes += 2

            # Processar a menor partição primeiro limita o tamanho da pilha.
            if posicao - inicio < fim - posicao:
                if posicao + 1 < fim:
                    pilha.append((posicao + 1, fim))
                fim = posicao - 1
            else:
                if inicio < posicao - 1:
                    pilha.append((inicio, posicao - 1))
                inicio = posicao + 1

    return metricas


def merge_sort[T](dados: list[T], chave: Callable[[T], Any]) -> Metricas:
    metricas = Metricas()
    if len(dados) < 2:
        return metricas

    auxiliar = dados.copy()
    metricas.movimentacoes += len(dados)

    def ordenar(inicio: int, fim: int) -> None:
        if fim - inicio < 2:
            return
        meio = (inicio + fim) // 2
        ordenar(inicio, meio)
        ordenar(meio, fim)

        for indice in range(inicio, fim):
            auxiliar[indice] = dados[indice]
        esquerda = inicio
        direita = meio
        for indice in range(inicio, fim):
            if esquerda == meio:
                usar_esquerda = False
            elif direita == fim:
                usar_esquerda = True
            else:
                metricas.comparacoes += 1
                usar_esquerda = chave(auxiliar[esquerda]) <= chave(auxiliar[direita])

            if usar_esquerda:
                dados[indice] = auxiliar[esquerda]
                esquerda += 1
            else:
                dados[indice] = auxiliar[direita]
                direita += 1
        metricas.movimentacoes += 2 * (fim - inicio)

    ordenar(0, len(dados))
    return metricas


ALGORITMOS = {"Heap Sort": heap_sort, "Quick Sort": quick_sort, "Merge Sort": merge_sort}
