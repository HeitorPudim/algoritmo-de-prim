import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from baixar_mapa import baixar_mapa
from prim import ARQUIVO_MAPA, carregar_mapa, escolher_poste_central, executar_prim

PASTA_ATUAL = Path(__file__).parent
ARQUIVO_HTML = PASTA_ATUAL / "index.html"

GRAFO = None
DADOS_MAPA_BYTES = b""


def preparar_servidor():
    global GRAFO, DADOS_MAPA_BYTES
    if not ARQUIVO_MAPA.exists():
        baixar_mapa(ARQUIVO_MAPA)

    GRAFO = carregar_mapa(ARQUIVO_MAPA)
    poste_padrao = escolher_poste_central(GRAFO)
    resposta_mapa = {
        "bairro": GRAFO["bairro"],
        "cidade": GRAFO["cidade"],
        "poste_padrao": poste_padrao,
        "nodes": GRAFO["nodes"],
        "edges": GRAFO["edges"],
    }
    DADOS_MAPA_BYTES = json.dumps(resposta_mapa, ensure_ascii=False).encode("utf-8")


class ServidorPrim(BaseHTTPRequestHandler):
    def enviar(self, conteudo, tipo, status=200):
        self.send_response(status)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(conteudo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(conteudo)

    def do_GET(self):
        rota = urlparse(self.path)

        if rota.path == "/" or rota.path == "/index.html":
            pagina = ARQUIVO_HTML.read_bytes()
            self.enviar(pagina, "text/html; charset=utf-8")
            return

        if rota.path == "/api/mapa":
            self.enviar(DADOS_MAPA_BYTES, "application/json; charset=utf-8")
            return

        if rota.path == "/api/prim":
            parametros = parse_qs(rota.query)
            inicio = parametros.get("inicio", [None])[0]
            resultado = executar_prim(GRAFO, inicio)
            corpo = json.dumps(resultado, ensure_ascii=False).encode("utf-8")
            self.enviar(corpo, "application/json; charset=utf-8")
            return

        self.enviar(b"Pagina nao encontrada", "text/plain; charset=utf-8", 404)


def iniciar():
    preparar_servidor()
    host = os.environ.get("HOST", "0.0.0.0")
    porta = int(os.environ.get("PORT", "8000"))
    servidor = ThreadingHTTPServer((host, porta), ServidorPrim)
    print("Dashboard do Algoritmo de Prim iniciado!")
    print(f"Postes |V|: {len(GRAFO['nodes'])} | Ruas |E|: {len(GRAFO['edges'])}")
    print(f"Acesse em: http://127.0.0.1:{porta}")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor encerrado.")
        servidor.server_close()


if __name__ == "__main__":
    iniciar()
