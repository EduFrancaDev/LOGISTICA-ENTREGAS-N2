"""ID3 para atributos categóricos, com entropia, ganho e explicação da decisão."""

from collections import Counter
from dataclasses import dataclass, field
from math import log2
from random import Random

type Registro = tuple[dict[str, str], str]


@dataclass
class No:
    classe: str
    amostras: int
    entropia: float
    atributo: str | None = None
    ganhos: dict[str, float] = field(default_factory=dict)
    ramos: dict[str, "No"] = field(default_factory=dict)


@dataclass
class Previsao:
    classe: str
    regras: list[tuple[str, str]]
    usou_classe_majoritaria: bool


def entropia(classes: list[str]) -> float:
    contagem = Counter(classes)
    return -sum(
        (quantidade / len(classes)) * log2(quantidade / len(classes))
        for quantidade in contagem.values()
    )


def particionar(registros: list[Registro], atributo: str) -> dict[str, list[Registro]]:
    grupos: dict[str, list[Registro]] = {}
    for dados, classe in registros:
        grupos.setdefault(dados[atributo], []).append((dados, classe))
    return grupos


def treinar_id3(registros: list[Registro], atributos: tuple[str, ...]) -> No:
    if not registros:
        raise ValueError("Inclua registros de treino para construir a árvore.")

    classes = [classe for _, classe in registros]
    classe_majoritaria = Counter(classes).most_common(1)[0][0]
    no = No(classe_majoritaria, len(registros), entropia(classes))
    if not atributos or no.entropia == 0:
        return no

    melhor_grupos: dict[str, list[Registro]] = {}
    melhor_ganho = float("-inf")
    for atributo in atributos:
        grupos = particionar(registros, atributo)
        ganho = no.entropia - sum(
            len(grupo) / len(registros) * entropia([classe for _, classe in grupo])
            for grupo in grupos.values()
        )
        no.ganhos[atributo] = ganho
        if len(grupos) > 1 and ganho > melhor_ganho:
            no.atributo = atributo
            melhor_ganho = ganho
            melhor_grupos = grupos

    if no.atributo is not None:
        restantes = tuple(atributo for atributo in atributos if atributo != no.atributo)
        no.ramos = {
            valor: treinar_id3(grupo, restantes)
            for valor, grupo in melhor_grupos.items()
        }
    return no


def classificar(arvore: No, atributos: dict[str, str]) -> Previsao:
    regras = []
    no = arvore
    while no.atributo is not None:
        valor = atributos.get(no.atributo, "Não informado")
        regras.append((no.atributo, valor))
        if valor not in no.ramos:
            return Previsao(no.classe, regras, True)
        no = no.ramos[valor]
    return Previsao(no.classe, regras, False)


def separar_treino_teste(
    registros: list[Registro], fracao_teste: float = 0.2, semente: int = 42
) -> tuple[list[Registro], list[Registro]]:
    """Preserva a presença de cada classe no treino e usa teste estratificado."""
    if not 0 < fracao_teste < 1:
        raise ValueError("A fração de teste deve estar entre 0 e 1.")
    grupos: dict[str, list[Registro]] = {}
    for registro in registros:
        grupos.setdefault(registro[1], []).append(registro)

    rng = Random(semente)
    treino = []
    teste = []
    for grupo in grupos.values():
        rng.shuffle(grupo)
        quantidade = min(len(grupo) - 1, max(1, round(len(grupo) * fracao_teste)))
        teste.extend(grupo[:quantidade])
        treino.extend(grupo[quantidade:])
    rng.shuffle(treino)
    rng.shuffle(teste)
    return treino, teste


def representar_arvore(no: No, recuo: str = "") -> str:
    if no.atributo is None:
        return f"{recuo}{no.classe} ({no.amostras} registros)"
    linhas = [f"{recuo}{no.atributo}"]
    for valor, filho in no.ramos.items():
        linhas.append(f"{recuo}  {valor}")
        linhas.append(representar_arvore(filho, recuo + "    "))
    return "\n".join(linhas)
