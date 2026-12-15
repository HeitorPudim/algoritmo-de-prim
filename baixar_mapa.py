import json
import math
from collections import defaultdict, deque
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ARQUIVO_MAPA = Path(__file__).with_name("jardim_karaiba.json")
AREA_JARDIM_KARAIBA = 3600000000 + 5264634
URLS_OVERPASS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]
TIPOS_RUA = "primary|secondary|tertiary|unclassified|residential|living_street"


def distancia_metros(lat1, lon1, lat2, lon2):
    raio = 6371000.0
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2.0 * raio * math.asin(min(1.0, math.sqrt(a)))


def comprimento_rua(coords):
    total = 0.0
    for i in range(len(coords) - 1):
        lon1, lat1 = coords[i]
        lon2, lat2 = coords[i + 1]
        total += distancia_metros(lat1, lon1, lat2, lon2)
    return total


def buscar_dados_osm():
    consulta = f"""
    [out:json][timeout:60];
    area({AREA_JARDIM_KARAIBA})->.bairro;
    (
      way["highway"~"^({TIPOS_RUA})$"](area.bairro);
    );
    (._;>;);
    out body;
    """
    dados = urlencode({"data": consulta}).encode("utf-8")

    for url in URLS_OVERPASS:
        try:
            print("Baixando ruas de:", url)
            req = Request(url, data=dados, headers={"User-Agent": "PrimJardimKaraiba/1.0"})
            with urlopen(req, timeout=90) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as erro:
            print("Erro ao acessar", url, erro)

    raise RuntimeError("Nao foi possivel baixar o mapa do OpenStreetMap.")


def preencher_nomes_faltantes(arestas_dict):
    ruas_vizinhas = defaultdict(list)
    for (u, v), dados in arestas_dict.items():
        if dados["rua"]:
            ruas_vizinhas[u].append(dados["rua"])
            ruas_vizinhas[v].append(dados["rua"])

    for _ in range(5):
        alterou = False
        for (u, v), dados in arestas_dict.items():
            if dados["rua"]:
                continue
            candidatos = ruas_vizinhas[u] + ruas_vizinhas[v]
            if candidatos:
                if dados["rotatoria"]:
                    dados["rua"] = "Rotatoria (" + candidatos[0] + ")"
                else:
                    dados["rua"] = candidatos[0]
                ruas_vizinhas[u].append(dados["rua"])
                ruas_vizinhas[v].append(dados["rua"])
                alterou = True
        if not alterou:
            break

    contador = 1
    for dados in arestas_dict.values():
        if not dados["rua"]:
            dados["rua"] = f"Via Local {contador} (Jardim Karaiba)"
            contador += 1


def montar_grafo(dados_osm):
    pontos_osm = {}
    ruas_osm = []

    for item in dados_osm.get("elements", []):
        if item["type"] == "node":
            pontos_osm[item["id"]] = (float(item["lon"]), float(item["lat"]))
        elif item["type"] == "way" and len(item.get("nodes", [])) >= 2:
            ruas_osm.append(item)

    grau = defaultdict(int)
    for rua in ruas_osm:
        lista_nos = rua["nodes"]
        for i in range(len(lista_nos) - 1):
            a = lista_nos[i]
            b = lista_nos[i + 1]
            if a in pontos_osm and b in pontos_osm and a != b:
                grau[a] += 1
                grau[b] += 1

    esquinas = set()
    for nid, g in grau.items():
        if g != 2:
            esquinas.add(nid)

    arestas_dict = {}
    for rua in ruas_osm:
        lista_nos = [n for n in rua["nodes"] if n in pontos_osm]
        if len(lista_nos) < 2:
            continue

        tags = rua.get("tags", {})
        nome = tags.get("name") or tags.get("alt_name") or tags.get("ref") or ""
        eh_rotatoria = tags.get("junction") == "roundabout"

        cortes = [0]
        for i in range(1, len(lista_nos) - 1):
            if lista_nos[i] in esquinas:
                cortes.append(i)
        cortes.append(len(lista_nos) - 1)

        for i in range(len(cortes) - 1):
            ini = cortes[i]
            fim = cortes[i + 1]
            trecho = lista_nos[ini : fim + 1]
            u = trecho[0]
            v = trecho[-1]
            if u == v:
                continue

            coords = []
            for n in trecho:
                lon, lat = pontos_osm[n]
                coords.append([round(lon, 7), round(lat, 7)])

            dist = round(comprimento_rua(coords), 2)
            if dist <= 0:
                continue

            if u < v:
                chave = (u, v)
            else:
                chave = (v, u)
                coords.reverse()

            if chave not in arestas_dict or dist < arestas_dict[chave]["peso"]:
                arestas_dict[chave] = {
                    "u": chave[0],
                    "v": chave[1],
                    "peso": dist,
                    "rua": nome,
                    "rotatoria": eh_rotatoria,
                    "coords": coords,
                }

    preencher_nomes_faltantes(arestas_dict)

    adj = defaultdict(list)
    for u, v in arestas_dict:
        adj[u].append(v)
        adj[v].append(u)

    visitados = set()
    maior_grupo = set()
    for no in adj:
        if no in visitados:
            continue
        grupo = set()
        fila = deque([no])
        visitados.add(no)
        while fila:
            atual = fila.popleft()
            grupo.add(atual)
            for viz in adj[atual]:
                if viz not in visitados:
                    visitados.add(viz)
                    fila.append(viz)
        if len(grupo) > len(maior_grupo):
            maior_grupo = grupo

    ruas_do_no = defaultdict(set)
    for (u, v), dados in arestas_dict.items():
        if u in maior_grupo and v in maior_grupo:
            ruas_do_no[u].add(dados["rua"])
            ruas_do_no[v].add(dados["rua"])

    nos_ordenados = sorted(maior_grupo)
    novo_id = {}
    for i, osm_id in enumerate(nos_ordenados):
        novo_id[osm_id] = f"P{i + 1}"

    nodes = {}
    for osm_id in nos_ordenados:
        pid = novo_id[osm_id]
        lon, lat = pontos_osm[osm_id]
        lista_ruas = sorted(ruas_do_no[osm_id])
        nodes[pid] = {
            "x": round(lon, 7),
            "y": round(lat, 7),
            "label": " x ".join(lista_ruas[:2]),
            "ruas": lista_ruas,
        }

    edges = []
    for (u, v), dados in arestas_dict.items():
        if u in maior_grupo and v in maior_grupo:
            edges.append({
                "u": novo_id[u],
                "v": novo_id[v],
                "peso": dados["peso"],
                "rua": dados["rua"],
                "coords": dados["coords"],
            })

    return {
        "bairro": "Jardim Karaíba",
        "cidade": "Uberlândia - MG",
        "nodes": nodes,
        "edges": edges,
    }


def baixar_mapa(arquivo=ARQUIVO_MAPA):
    print("Baixando mapa do bairro Jardim Karaiba...")
    dados_osm = buscar_dados_osm()
    grafo = montar_grafo(dados_osm)
    arquivo.write_text(json.dumps(grafo, ensure_ascii=False), encoding="utf-8")
    print("Mapa salvo em:", arquivo.resolve())
    print("Postes (|V|):", len(grafo["nodes"]))
    print("Ruas (|E|):", len(grafo["edges"]))
    return grafo


if __name__ == "__main__":
    baixar_mapa()
