# Dados de entregas

A tabela `entregas.csv` é uma adaptação de **Brazilian E-Commerce Public Dataset by Olist**, versão 2, publicado no Kaggle. O recorte é distribuído para uso acadêmico sob a mesma licença [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). [Fonte original](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

O script `experimentos/importar_olist.py` cruza pedidos, itens, clientes, vendedores e produtos. Ele conserva pedidos entregues com exatamente um item, origem e destino distintos no conjunto de cidades do grafo, peso positivo, categoria e datas válidas. O recorte inclui todos os **142 pedidos** elegíveis, com compras de 11/02/2017 a 21/08/2018.

Cada registro recebe um ID local. A origem vem da cidade do vendedor e o destino da cidade do cliente. O peso é convertido de gramas para quilos. O prazo em horas corresponde à diferença em dias entre a compra e a data prometida, multiplicada por 24. Seis categorias são mantidas e as demais são agrupadas em **Outras categorias**. O CSV derivado mantém somente ID local, cidades, peso, prazo, categoria e rótulo.

O rótulo **Alta** indica que a data da entrega foi posterior à data prometida. **Normal** indica entrega no prazo ou antecipada. A Olist disponibiliza as datas. O rótulo é uma decisão didática do projeto. A data de entrega realizada serve apenas para derivar o rótulo e fica fora dos dados de entrada do ID3.

O arquivo `trechos.csv` descreve a rede didática de 10 cidades e 16 conexões com tempos simulados. A comparação de ordenações usa chaves de prazo geradas com ordem e volume controlados.

## Reproduzir o recorte

Baixe a versão 2 do ZIP no link da fonte e execute:

```bash
.venv/bin/python -m experimentos.importar_olist CAMINHO_DO_ZIP --saida dados/entregas-conferencia.csv
```

Compare o CSV gerado com `dados/entregas.csv`. O arquivo publicado alimenta o treino e o teste. A interface grava alterações de cadastro em `dados/entregas_locais.csv`.
