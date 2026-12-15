import heapq
import json
import time
from collections import defaultdict
from pathlib import Path

ARQUIVO_MAPA = Path(__file__).with_name("jardim_karaiba.json")


def carregar_mapa(arquivo=ARQUIVO_MAPA):
    texto = arquivo.read_text(encoding="utf-8")
    return json.loads(texto)


def escolher_poste_central(grafo):
    nos = grafo["nodes"]
    soma_x = 0.0
    soma_y = 0.0
    for dados in nos.values():
        soma_x += dados["x"]
        soma_y += dados["y"]

    centro_x = soma_x / len(nos)
    centro_y = soma_y / len(nos)

    melhor_poste = None
    menor_dist = float("inf")
    for poste, dados in nos.items():
        dist = (dados["x"] - centro_x) ** 2 + (dados["y"] - centro_y) ** 2
        if dist < menor_dist:
            menor_dist = dist
            melhor_poste = poste
    return melhor_poste


def executar_prim(grafo, inicio=None):
    nos = grafo["nodes"]
    arestas = grafo["edges"]

    if inicio is None or inicio not in nos:
        inicio = escolher_poste_central(grafo)

    vizinhos = defaultdict(list)
    extensao_rede = 0.0
    for indice, aresta in enumerate(arestas):
        u = aresta["u"]
        v = aresta["v"]
        peso = float(aresta["peso"])
        rua = aresta["rua"]
        extensao_rede += peso
        vizinhos[u].append((v, indice, peso, rua))
        vizinhos[v].append((u, indice, peso, rua))

    tempo_inicial = time.perf_counter()

    conectados = {inicio}
    fila = []
    ordem_fila = 0
    fronteira_inicial = []

    for viz, indice, peso, rua in vizinhos[inicio]:
        ordem_fila += 1
        heapq.heappush(fila, (peso, ordem_fila, inicio, viz, indice, rua))
        fronteira_inicial.append(indice)

    passos = []
    custo_total = 0.0
    total_postes = len(nos)

    while fila and len(conectados) < total_postes:
        peso, _, u, v, indice, rua = heapq.heappop(fila)

        if v in conectados:
            continue

        conectados.add(v)
        custo_total += peso

        novas_fronteira = []
        for viz, prox_indice, prox_peso, prox_rua in vizinhos[v]:
            if viz not in conectados:
                ordem_fila += 1
                heapq.heappush(fila, (prox_peso, ordem_fila, v, viz, prox_indice, prox_rua))
                novas_fronteira.append(prox_indice)

        passos.append({
            "ordem": len(passos) + 1,
            "aresta_idx": indice,
            "u": u,
            "v": v,
            "peso": round(peso, 2),
            "rua": rua,
            "custo_acumulado": round(custo_total, 2),
            "conectados": len(conectados),
            "restantes": total_postes - len(conectados),
            "novas_fronteira": novas_fronteira,
        })

    duracao = time.perf_counter() - tempo_inicial
    economia = max(0.0, extensao_rede - custo_total)
    economia_pct = (economia / extensao_rede * 100.0) if extensao_rede > 0 else 0.0

    return {
        "inicio": inicio,
        "inicio_label": nos[inicio]["label"],
        "qtd_vertices": total_postes,
        "qtd_arestas_grafo": len(arestas),
        "qtd_arestas_mst": len(passos),
        "custo_total_m": round(custo_total, 2),
        "extensao_rede_m": round(extensao_rede, 2),
        "economia_m": round(economia, 2),
        "economia_pct": round(economia_pct, 1),
        "duracao_s": round(duracao, 6),
        "fronteira_inicial": fronteira_inicial,
        "passos": passos,
    }


if __name__ == "__main__":
    mapa = carregar_mapa()
    resultado = executar_prim(mapa)
    print("Bairro:", mapa["bairro"])
    print("Poste inicial:", resultado["inicio"], "-", resultado["inicio_label"])
    print("Postes |V|:", resultado["qtd_vertices"])
    print("Ruas |E|:", resultado["qtd_arestas_grafo"])
    print("Conexoes |T|:", resultado["qtd_arestas_mst"])
    print("Total de fibra w(T):", resultado["custo_total_m"], "m")
    print("Economia:", resultado["economia_pct"], "%")
