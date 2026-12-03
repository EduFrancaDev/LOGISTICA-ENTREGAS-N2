# Laboratório de Entregas

Mini projeto de Complexidade de Algoritmos. O sistema usa pedidos históricos da Olist para cadastro e classificação de risco de atraso. Também explora uma rede didática e compara algoritmos de ordenação.

## Documentação

- [Relatório técnico (PDF)](docs/relatorio-tecnico-logistica.pdf) — metodologia, implementação, experimentos e análise de complexidade.
- [Guia de apresentação (PDF)](docs/guia-apresentacao-logistica.pdf) — como usar o sistema, estudar o código e apresentar em três partes.

## Executar

Requer Python 3.12 ou posterior. Na pasta do projeto:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

O Streamlit informa o endereço local no terminal. No Windows, use `.venv\Scripts\python.exe` no lugar de `.venv/bin/python`.

## Onde começar a ler

| Arquivo | Responsabilidade |
| --- | --- |
| `app.py` | Carrega a base e abre as quatro abas. |
| `telas/` | Recebe entradas, chama as funções e mostra seus resultados. |
| `armazenamento.py` | Define a entrega, lê a base histórica e salva alterações em um CSV local. |
| `algoritmos/id3.py` | Calcula entropia, escolhe atributos, treina e percorre a árvore. |
| `algoritmos/grafos.py` | Monta a lista de adjacência e implementa BFS, DFS e Dijkstra. |
| `algoritmos/ordenacao.py` | Ordena registros e contabiliza comparações e escritas. |
| `experimentos/comparar_ordenacoes.py` | Mede os algoritmos e gera os dados exibidos na interface. |

Ao calcular uma rota, por exemplo, `telas/rotas.py` passa a lista de adjacência, a origem e o destino para `dijkstra`. A função devolve o caminho e o custo. A tela desenha o grafo e destaca os trechos retornados.

## Dados e roteiro de demonstração

- **Entregas.** A base inicial traz 142 pedidos reais anonimizados do [dataset da Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). Busque `ENT001` e experimente ordenar por prazo. O cadastro e a edição gravam em `dados/entregas_locais.csv`. A [metodologia e a licença CC BY-NC-SA 4.0 do recorte](dados/FONTE.md) estão documentadas.
- **Classificação.** O ID3 usa categoria do produto, faixa de prazo prometido e faixa de peso. A classe **Alta** representa atraso histórico. A divisão estratificada reserva 114 pedidos para treino e 28 para teste. A raiz escolheu **Carga** (ganho de 0,0244 bit, entropia de 0,3666 bit). Houve **26/28 acertos e 0/2 atrasos detectados**. Prever Normal para todos obteria a mesma acurácia. Para demonstrar o caminho da árvore, teste o `ENT001` com Perfumaria, 192 h e 0,425 kg. Ele passa direto para a folha Normal.
- **Rotas.** São 10 localidades e 16 conexões bidirecionais com tempos fictícios em minutos. No exemplo Campinas–Sorocaba, a BFS encontra o trecho direto, de 95 min, e Dijkstra retorna Campinas → Indaiatuba → Itu → Sorocaba, de 74 min. A DFS segue Campinas → Indaiatuba → Salto → Itu → Sorocaba na sua árvore de exploração. A ordem de visita em BFS e DFS segue a ordem dos vizinhos no CSV. Dijkstra encerra ao chegar ao destino.
- **Experimentos.** Alterne o cenário de entrada e a métrica no gráfico. A tabela pode ser baixada em CSV. A medição cobre 100, 500, 1.000, 5.000 e 10.000 prazos distintos, com a mesma entrada para cada algoritmo e três repetições por combinação.

## Experimentos reproduzíveis

```bash
.venv/bin/python -m experimentos.comparar_ordenacoes
```

A semente padrão é 2026. O experimento copia a entrada antes de medir, confere a ordenação após cada execução e salva a mediana dos tempos em `experimentos/resultados.csv`. Uma comparação avalia duas chaves. Uma movimentação é uma escrita em uma posição da lista original ou auxiliar. Uma troca de duas posições conta como duas movimentações. A medição de memória usa `tracemalloc` em uma execução separada com 10.000 chaves aleatórias, iniciada depois de copiar a entrada.

**Hipótese.** O Quick Sort com o último elemento como pivô fará mais comparações quando a entrada já estiver ordenada. Com 10.000 chaves, foram **158.956** comparações em ordem aleatória e **49.995.000** em ordem crescente, valor que também ocorreu no cenário decrescente. Na execução registrada, o Quick Sort foi o mais rápido para 10.000 chaves aleatórias e o Merge Sort para o mesmo volume em ordem crescente e decrescente. O Merge Sort também teve o maior pico auxiliar no cenário aleatório, cerca de 79,4 KiB. Os tempos podem variar entre execuções e máquinas.

## Complexidade das implementações

| Algoritmo | Tempo | Espaço auxiliar |
| --- | --- | --- |
| BFS e DFS | O(V + E) | O(V) |
| Dijkstra com heap e entradas obsoletas | O(V + E log(E + 1)) | O(V + E) |
| Heap Sort | O(n log n) | O(1) |
| Quick Sort com último pivô | O(n log n) em média, O(n²) no pior caso | O(log n), processando a menor partição primeiro |
| Merge Sort | O(n log n) | O(n) |
| Treino do ID3 | O(n a²) no pior caso | O(n a), incluindo a árvore com os ganhos por nó |

Aqui, `n` é a quantidade de registros, `a` é a quantidade de atributos, `V` é o número de localidades e `E` é o número de conexões. O Merge Sort faz partições aproximadamente iguais e revisita todos os elementos em cada nível. No ID3, cada nó avalia os atributos disponíveis sobre os registros que chegam até ele. O conjunto de teste mede o comportamento do modelo no recorte histórico da Olist. A classe Alta é minoritária, e os dois atrasos reservados não foram detectados.

A importação reproduzível está em `experimentos/importar_olist.py`. O comando `python -m experimentos.gerar_entregas --substituir` usa dados simulados somente no cadastro local para ensaios. A classificação continua lendo o recorte histórico.
