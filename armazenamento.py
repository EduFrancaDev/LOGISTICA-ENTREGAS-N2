"""Leitura e atualização dos arquivos CSV do aplicativo."""

import csv
import os
from dataclasses import asdict, dataclass, fields, replace
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import RLock

from algoritmos.grafos import Trecho

DIRETORIO_DADOS = Path(__file__).resolve().parent / "dados"
TIPOS_CARGA = (
    "Bebês", "Utilidades domésticas", "Esporte e lazer",
    "Móveis e decoração", "Perfumaria", "Beleza e saúde", "Outras categorias",
)
TIPOS_CARGA_LEGADOS = ("Caixas", "Eletrônicos", "Perecíveis", "Documentos")
PRAZO_MAXIMO_HORAS = 1440
PRIORIDADES = ("Normal", "Alta")
_trava = RLock()


@dataclass(frozen=True)
class Entrega:
    id: str
    origem: str
    destino: str
    peso_kg: float
    prazo_horas: int
    tipo_carga: str
    prioridade: str

    def atributos_classificacao(self) -> dict[str, str]:
        if self.prazo_horas <= 240:
            prazo = "Até 10 dias"
        elif self.prazo_horas <= 360:
            prazo = "11 a 15 dias"
        else:
            prazo = "Acima de 15 dias"

        if self.peso_kg <= 1:
            peso = "Até 1 kg"
        elif self.peso_kg <= 5:
            peso = "Acima de 1 a 5 kg"
        else:
            peso = "Acima de 5 kg"

        return {"Prazo": prazo, "Carga": self.tipo_carga, "Peso": peso}


def carregar_entregas(*, historico: bool = False) -> list[Entrega]:
    """Usa o recorte original no treino e permite edição em arquivo local."""
    cadastro = DIRETORIO_DADOS / "entregas_locais.csv"
    caminho = cadastro if not historico and cadastro.exists() else DIRETORIO_DADOS / "entregas.csv"
    with caminho.open(encoding="utf-8", newline="") as arquivo:
        return [
            Entrega(
                id=linha["id"],
                origem=linha["origem"],
                destino=linha["destino"],
                peso_kg=float(linha["peso_kg"]),
                prazo_horas=int(linha["prazo_horas"]),
                tipo_carga=linha["tipo_carga"],
                prioridade=linha["prioridade"],
            )
            for linha in csv.DictReader(arquivo)
        ]


def carregar_trechos() -> list[Trecho]:
    with (DIRETORIO_DADOS / "trechos.csv").open(encoding="utf-8", newline="") as arquivo:
        return [
            Trecho(linha["origem"], linha["destino"], int(linha["minutos"]))
            for linha in csv.DictReader(arquivo)
        ]


def salvar_entrega(entrega: Entrega) -> Entrega:
    """Inclui uma entrega sem ID ou atualiza uma entrega existente."""
    if entrega.origem == entrega.destino:
        raise ValueError("Escolha localidades diferentes para a origem e o destino.")
    if not (0 < entrega.peso_kg <= 200) or not (1 <= entrega.prazo_horas <= PRAZO_MAXIMO_HORAS):
        raise ValueError(f"Informe um peso de até 200 kg e um prazo entre 1 e {PRAZO_MAXIMO_HORAS} horas.")
    if entrega.tipo_carga not in (*TIPOS_CARGA, *TIPOS_CARGA_LEGADOS) or entrega.prioridade not in PRIORIDADES:
        raise ValueError("Selecione um tipo de carga e uma prioridade válidos.")
    localidades = {local for trecho in carregar_trechos() for local in (trecho.origem, trecho.destino)}
    if entrega.origem not in localidades or entrega.destino not in localidades:
        raise ValueError("Escolha origem e destino presentes na rede.")

    with _trava:
        entregas = carregar_entregas()
        if entrega.id:
            for indice, atual in enumerate(entregas):
                if atual.id == entrega.id:
                    entregas[indice] = entrega
                    break
            else:
                raise ValueError("Entrega não encontrada. Consulte a lista e tente novamente.")
        else:
            proximo = max((int(atual.id[3:]) for atual in entregas), default=0) + 1
            entrega = replace(entrega, id=f"ENT{proximo:03d}")
            entregas.append(entrega)

        _gravar_entregas(entregas)
    return entrega


def _gravar_entregas(entregas: list[Entrega], *, destino: Path | None = None) -> None:
    if destino is None:
        destino = DIRETORIO_DADOS / "entregas_locais.csv"
    with NamedTemporaryFile(
        mode="w", encoding="utf-8", newline="", dir=destino.parent, delete=False
    ) as arquivo:
        temporario = Path(arquivo.name)
        try:
            escritor = csv.DictWriter(arquivo, fieldnames=[campo.name for campo in fields(Entrega)])
            escritor.writeheader()
            escritor.writerows(asdict(entrega) for entrega in entregas)
            arquivo.flush()
            os.fsync(arquivo.fileno())
        except BaseException:
            temporario.unlink(missing_ok=True)
            raise

    try:
        temporario.replace(destino)
    finally:
        temporario.unlink(missing_ok=True)
