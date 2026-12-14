# ==========================================================
#  CANTINA SENAI - simulador de compras - versão 1.1
#  Servidor da API e da tela. Não precisa instalar nada:
#  só o Python. Para ligar:  python servidor.py
# ==========================================================
import json
import os
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSAO = "1.1"
PORTA = 8000
PRECOS = {"suco": 5.0, "salgado": 6.5, "bolo": 4.0}
PASTA_LOGS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
ARQUIVO_LOG = os.path.join(PASTA_LOGS, "cantina.log")


def registrar_log(metodo, rota, entrada, status, mensagem):
    agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    linha = f"{agora} | {metodo} {rota} | entrada={entrada} | status={status} | {mensagem}"
    print(linha, flush=True)
    os.makedirs(PASTA_LOGS, exist_ok=True)
    with open(ARQUIVO_LOG, "a", encoding="utf-8") as arquivo:
        arquivo.write(linha + "\n")


def simular_compra(saldo, item):
    if item not in PRECOS:
        return 404, {"mensagem": "ITEM NAO EXISTE", "saldo_restante": None}
    preco = PRECOS[item]
    if saldo >= preco:
        return 200, {"mensagem": "COMPRA APROVADA", "saldo_restante": round(saldo - preco, 2)}
    return 422, {"mensagem": "SALDO INSUFICIENTE", "saldo_restante": None}


def simular_recarga(saldo, valor):
    if valor >= 5 and valor < 100:
        return 200, {"mensagem": "RECARGA APROVADA", "saldo_novo": round(saldo + valor, 2)}
    return 422, {"mensagem": "VALOR INVALIDO", "saldo_novo": None}


PAGINA = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>Cantina SENAI</title>
<style>
 body { font-family: Arial, sans-serif; background: #f3f6f4; margin: 0; }
 main { max-width: 520px; margin: 40px auto; background: #fff; padding: 24px 28px; border-radius: 10px; box-shadow: 0 2px 8px #0002; }
 h1 { color: #0b5d3b; margin-top: 0; }
 table { width: 100%; border-collapse: collapse; margin-bottom: 18px; }
 td, th { border-bottom: 1px solid #ddd; padding: 6px; text-align: left; }
 label { display: block; margin-top: 12px; font-weight: bold; }
 input { width: 100%; padding: 8px; font-size: 16px; box-sizing: border-box; }
 button { margin-top: 16px; padding: 10px 18px; font-size: 16px; background: #0b5d3b; color: #fff; border: 0; border-radius: 6px; cursor: pointer; }
 #resultado { margin-top: 18px; font-size: 18px; font-weight: bold; min-height: 24px; }
 footer { margin-top: 24px; color: #777; font-size: 13px; }
</style>
</head>
<body>
<main>
 <h1>Cantina SENAI</h1>
 <table>
  <tr><th>Produto</th><th>Preço</th></tr>
  <tr><td>suco</td><td>R$ 5,00</td></tr>
  <tr><td>salgado</td><td>R$ 6,50</td></tr>
  <tr><td>bolo</td><td>R$ 4,00</td></tr>
 </table>
 <label for="saldo">Saldo disponível (R$)</label>
 <input id="saldo" type="text">
 <label for="item">Produto</label>
 <input id="item" type="text">
 <button id="simular">Simular compra</button>
 <div id="resultado"></div>
 <footer>Cantina SENAI · versão VERSAO_AQUI</footer>
</main>
<script>
 document.getElementById("simular").addEventListener("click", async function () {
   const saldo = parseFloat(document.getElementById("saldo").value);
   const item = document.getElementById("item").value.trim();
   const resposta = await fetch("/api/compras/simular", {
     method: "POST",
     headers: { "Content-Type": "application/json" },
     body: JSON.stringify({ saldo: saldo, item: item })
   });
   const dados = await resposta.json();
   let texto = dados.mensagem;
   if (dados.saldo_restante !== null && dados.saldo_restante !== undefined) {
     texto += " · restante R$ " + dados.saldo_restante.toFixed(2).replace(".", ",");
   }
   document.getElementById("resultado").textContent = texto;
 });
</script>
</body>
</html>
""".replace("VERSAO_AQUI", VERSAO)


class Cantina(BaseHTTPRequestHandler):

    def log_message(self, *args):
        pass

    def responder(self, status, dados, tipo="application/json"):
        corpo = dados if isinstance(dados, bytes) else json.dumps(dados, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", tipo + "; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        if self.path == "/":
            registrar_log("GET", "/", "-", 200, "PAGINA")
            self.responder(200, PAGINA.encode("utf-8"), "text/html")
        elif self.path == "/api/produtos":
            lista = [{"item": nome, "preco": preco} for nome, preco in PRECOS.items()]
            registrar_log("GET", self.path, "-", 200, "PRODUTOS LISTADOS")
            self.responder(200, lista)
        elif self.path == "/api/versao":
            registrar_log("GET", self.path, "-", 200, "VERSAO " + VERSAO)
            self.responder(200, {"sistema": "Cantina SENAI", "versao": VERSAO})
        else:
            registrar_log("GET", self.path, "-", 404, "ROTA NAO EXISTE")
            self.responder(404, {"mensagem": "ROTA NAO EXISTE"})

    def do_POST(self):
        tamanho = int(self.headers.get("Content-Length", 0))
        texto = self.rfile.read(tamanho).decode("utf-8")
        try:
            dados = json.loads(texto)
        except ValueError:
            registrar_log("POST", self.path, texto, 400, "JSON INVALIDO")
            self.responder(400, {"mensagem": "JSON INVALIDO"})
            return
        entrada = json.dumps(dados, ensure_ascii=False)
        try:
            if self.path == "/api/compras/simular":
                status, resposta = simular_compra(float(dados["saldo"]), str(dados["item"]))
            elif self.path == "/api/recargas/simular":
                status, resposta = simular_recarga(float(dados["saldo"]), float(dados["valor"]))
            else:
                status, resposta = 404, {"mensagem": "ROTA NAO EXISTE"}
        except (KeyError, TypeError, ValueError):
            status, resposta = 400, {"mensagem": "DADOS INVALIDOS"}
        registrar_log("POST", self.path, entrada, status, resposta["mensagem"])
        self.responder(status, resposta)


if __name__ == "__main__":
    print("Cantina SENAI versão " + VERSAO + " rodando em http://127.0.0.1:" + str(PORTA) + "/", flush=True)
    print("Deixe esta janela ABERTA. Para desligar: Ctrl+C", flush=True)
    print("Os registros (log) ficam em: " + ARQUIVO_LOG, flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORTA), Cantina).serve_forever()
