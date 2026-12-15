# 🌳 Algoritmo de Prim — Fibra Óptica no Jardim Karaíba

Um projeto que aplica o **Algoritmo de Prim** para resolver um problema real de infraestrutura: reconectar os postes de fibra óptica de um bairro inteiro com o menor custo possível, após uma tempestade ter derrubado toda a rede.

## 📋 Sobre o Projeto

O **Algoritmo de Prim** é um algoritmo guloso (greedy) que encontra a **Árvore Geradora Mínima (MST)** de um grafo ponderado. Neste projeto, o algoritmo é aplicado sobre uma representação geográfica da malha viária do bairro Jardim Karaíba, em Uberlândia (MG), simulando a reconexão de uma rede de fibra óptica após uma tempestade.
A rede é representada por um grafo não direcionado e ponderado:

- **Vértices (V):** pontos de referência da malha viária, como cruzamentos, junções e extremidades de ruas (seriam os postes).
- **Arestas (E):** trechos de vias que conectam esses pontos, com pesos correspondentes às distâncias calculadas em metros (seriam as ruas).
- **Grafo ponderado:** cada poste (hipotético) é um vértice e cada trecho de rua é uma aresta com peso igual à distância real em metros.
- **Árvore Geradora Mínima (MST):** conjunto de arestas que conecta todos os vértices do grafo sem ciclos, minimizando a soma dos pesos.
- **Interface web interativa:** painéis de animação passo a passo do algoritmo e tabela de conexões com exportação em CSV.

## ✨ Funcionalidades

### Visualização Interativa
- Mapa real do bairro desenhado em HTML5 Canvas com coordenadas do OpenStreetMap.
- Animação passo a passo do algoritmo de Prim expandindo a fibra óptica.
- Visualização do corte `(S, V \ S)` em amarelo e das arestas da MST em verde.
- Controles de velocidade, zoom, drag para arrastar o mapa e busca na tabela de conexões.

### Modelo Matemático
- **`|V| = 299`** pontos de referência da malha viária (postes).
- **`|E| = 406`** trechos de via que conectam esses pontos (ruas).
- **`|T| = |V| − 1 = 298`** conexões escolhidas pela MST sem ciclos.
- **`w(T) = 22 073,13 m`** (22,07 km) de fibra total — minimizando o custo de cabeamento.
- **Economia de 48,5%** em relação à extensão total de 42,83 km do bairro.

### Motor do Algoritmo
- Implementação com **fila de prioridade (heap binária)** — complexidade `O((n + m) log n)`.
- Complexidade de tempo em notação Big O: O((V + E) log V).
- Tempo de execução do Prim: aproximadamente 0,6 ms para o grafo atual (299 vértices, 406 arestas), considerando a execução do algoritmo após a preparação da estrutura de adjacência.

## 🛠️ Tecnologias

| Tecnologia | Descrição |
|---|---|
| Python | Linguagem principal, sem dependências externas (Standard Library) |
| heapq | Fila de prioridade (heap binária) para o Algoritmo de Prim |
| http.server | Servidor HTTP embutido para o painel web |
| HTML5 Canvas | Renderização do mapa e animação do algoritmo |
| OpenStreetMap | Dados geográficos reais do bairro (Overpass API) |

## 📦 Instalação

### Pré-requisitos

1. **Python 3.10+** instalado
2. Nenhuma biblioteca externa é necessária — o projeto usa apenas a Standard Library do Python

### Passo a passo

```bash
# 1. Clone ou baixe o repositório
git clone https://github.com/HeitorPudim/algoritmo-de-prim.git
cd algoritmo-de-prim

# 2. Instale as dependências (nenhuma adicional)
python -m pip install -r requirements.txt

# 3. (Opcional) Baixe dados de outro bairro
# Edite baixar_mapa.py com a area do bairro desejado e execute:
# python baixar_mapa.py
```

## 🚀 Execução

### Painel Web (recomendado)

```bash
python app.py
```

Acesse no navegador: `http://127.0.0.1:8000`

O servidor iniciará o algoritmo automaticamente e exibirá o mapa com a animação da fibra óptica se propagando pelo bairro.

### Execução direta do algoritmo (terminal)

```bash
python prim.py
```

Mostra no terminal os resultados numéricos: postes conectados, arestas da MST, custo total em metros e porcentagem de economia.

## 📐 Algoritmo de Prim

O algoritmo segue a propriedade de corte: a cada passo, escolhe a aresta de menor peso que cruza o par `(S, V \ S)`, onde `S` é o conjunto de postes já conectados e `V \ S` são os postes ainda isolados. Esse processo repete `n − 1` vezes e garante uma árvore geradora mínima.

```python
while fila and len(conectados) < total_postes:
    peso, _, u, v, indice, rua = heapq.heappop(fila)
    if v in conectados:
        continue
    conectados.add(v)
    custo_total += peso
    for viz, prox_indice, prox_peso, prox_rua in vizinhos[v]:
        if viz not in conectados:
            heapq.heappush(fila, (prox_peso, ordem_fila, v, viz, prox_indice, prox_rua))
```

### Métricas do Jardim Karaíba

| Métrica | Valor |
|---|---:|
| Pontos de referência (postes) (|V|) | 299 |
| Trechos de via (ruas) (|E|) | 406 |
| Conexões da MST (|T|) | 298 |
| Extensão da MST (fibra total) | 22.073,13 m (22,07 km) |
| Soma dos trechos do grafo (bairro) | 42.829,00 m (42,83 km) |
| Redução de extensão calculada (economia) | 20.755,87 m (48,5%) |
| Tempo de execução do Prim | Aproximadamente 0,6 ms |

## 📄 Licenças

### Código do Projeto
Este projeto é de autoria pessoal e está sob licença [MIT](LICENSE).

### Dados Geográficos
Os dados de ruas e coordenadas do bairro Jardim Karaíba são oriundos do [OpenStreetMap](https://www.openstreetmap.org/) e estão licenciados sob **Open Database License (ODbL)**.
