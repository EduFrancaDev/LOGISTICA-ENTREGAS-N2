"""Representação e exploração da rede de trechos com pesos não negativos."""

from collections import deque
from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import count

type Grafo = dict[str, list[tuple[str, int]]]


@dataclass(frozen=True)
class Trecho:
    origem: str
    destino: str
    minutos: int


@dataclass
class ResultadoBusca:
    visitados: list[str]
    predecessores: dict[str, str | None]
    arestas_examinadas: int

    def caminho_ate(self, destino: str) -> list[str]:
        if destino not in self.predecessores:
            return []
        caminho = []
        atual: str | None = destino
        while atual is not None:
            caminho.append(atual)
            atual = self.predecessores[atual]
        caminho.reverse()
        return caminho


@dataclass
class ResultadoDijkstra:
    caminho: list[str]
    minutos: int | None
    visitados: list[str]
    arestas_examinadas: int


def montar_grafo(trechos: list[Trecho]) -> Grafo:
    grafo: Grafo = {}
    for trecho in trechos:
        if trecho.minutos < 0:
            raise ValueError("O tempo de cada trecho deve ser não negativo.")
        grafo.setdefault(trecho.origem, []).append((trecho.destino, trecho.minutos))
        grafo.setdefault(trecho.destino, []).append((trecho.origem, trecho.minutos))
    return grafo


def bfs(grafo: Grafo, origem: str) -> ResultadoBusca:
    if origem not in grafo:
        raise ValueError("Origem fora da rede.")
    predecessores = {origem: None}
    visitados = []
    arestas = 0
    fila = deque([origem])

    while fila:
        atual = fila.popleft()
        visitados.append(atual)
        for vizinho, _ in grafo[atual]:
            arestas += 1
            if vizinho not in predecessores:
                predecessores[vizinho] = atual
                fila.append(vizinho)

    return ResultadoBusca(visitados, predecessores, arestas)


def dfs(grafo: Grafo, origem: str) -> ResultadoBusca:
    if origem not in grafo:
        raise ValueError("Origem fora da rede.")
    predecessores = {origem: None}
    visitados = [origem]
    arestas = 0
    pilha = [(origem, iter(grafo[origem]))]

    while pilha:
        atual, vizinhos = pilha[-1]
        proximo = next(vizinhos, None)
        if proximo is None:
            pilha.pop()
            continue
        vizinho, _ = proximo
        arestas += 1
        if vizinho not in predecessores:
            predecessores[vizinho] = atual
            visitados.append(vizinho)
            pilha.append((vizinho, iter(grafo[vizinho])))

    return ResultadoBusca(visitados, predecessores, arestas)


def dijkstra(grafo: Grafo, origem: str, destino: str) -> ResultadoDijkstra:
    if origem not in grafo or destino not in grafo:
        raise ValueError("Origem e destino devem pertencer à rede.")
    if any(peso < 0 for vizinhos in grafo.values() for _, peso in vizinhos):
        raise ValueError("Dijkstra exige pesos não negativos.")

    distancias = {origem: 0}
    predecessores = {origem: None}
    visitados = []
    arestas = 0
    ordem = count()
    fila = [(0, next(ordem), origem)]

    while fila:
        custo, _, atual = heappop(fila)
        if custo != distancias[atual]:
            continue

        visitados.append(atual)
        if atual == destino:
            caminho = ResultadoBusca(visitados, predecessores, arestas).caminho_ate(destino)
            return ResultadoDijkstra(caminho, custo, visitados, arestas)

        for vizinho, peso in grafo[atual]:
            arestas += 1
            alternativa = custo + peso
            if vizinho not in distancias or alternativa < distancias[vizinho]:
                distancias[vizinho] = alternativa
                predecessores[vizinho] = atual
                heappush(fila, (alternativa, next(ordem), vizinho))

    return ResultadoDijkstra([], None, visitados, arestas)
