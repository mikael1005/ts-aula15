# ==========================================================
#  Teste da TELA da Cantina com evidência automática
#  Rodar:  python teste_execucao.py   (servidor ligado!)
# ==========================================================
from playwright.sync_api import sync_playwright, expect

# ---- DADOS DO CASO DE TESTE (só mude estas 4 linhas) ----
ct = "CT-09"
saldo = "10"
item = "suco"
esperado = "COMPRA APROVADA"
# ----------------------------------------------------------

with sync_playwright() as p:
    navegador = p.chromium.launch(channel="msedge", headless=False, slow_mo=500)
    pagina = navegador.new_page()
    pagina.goto("http://127.0.0.1:8000/")
    pagina.get_by_role("textbox", name="Saldo disponível (R$)").fill(saldo)
    pagina.get_by_role("textbox", name="Produto").fill(item)
    pagina.get_by_role("button", name="Simular compra").click()

    resultado = pagina.locator("#resultado")
    expect(resultado).not_to_be_empty(timeout=5000)
    obtido = resultado.inner_text()
    pagina.screenshot(path="evidencias/" + ct + ".png", full_page=True)
    print(ct, "| saldo:", saldo, "| item:", item)
    print("   esperado:", esperado)
    print("   obtido:  ", obtido)
    print("   evidência salva em: evidencias/" + ct + ".png")

    expect(resultado).to_contain_text(esperado)
    print(ct, "PASSOU")
    navegador.close()
