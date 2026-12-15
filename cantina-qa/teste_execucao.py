
# ==========================================================
#  Teste da TELA da Cantina com evidência automática
#  Rodar: python teste_execucao.py (servidor ligado!)
# ==========================================================
from playwright.sync_api import sync_playwright, expect

# ---- DADOS DO CASO DE TESTE (só mude estas 4 linhas) ----
ct = "CT11"
saldo = "6.50"
item = "salgado"
esperado = "COMPRA APROVADA"
# ----------------------------------------------------------

with sync_playwright() as p:
    navegador = p.chromium.launch(
        channel="msedge",
        headless=False,
        slow_mo=500
    )

    pagina = navegador.new_page()
    pagina.goto("http://127.0.0.1:8000/")

    # Aguarda 2 segundos após abrir a página
    pagina.wait_for_timeout(2000)

    # Digita o saldo lentamente
    campo_saldo = pagina.get_by_role(
        "textbox", name="Saldo disponível (R$)"
    )
    campo_saldo.click()
    campo_saldo.fill("")
    campo_saldo.press_sequentially(saldo, delay=300)

    # Aguarda 1,5 segundo
    pagina.wait_for_timeout(1500)

    # Digita o produto lentamente
    campo_produto = pagina.get_by_role(
        "textbox", name="Produto"
    )
    campo_produto.click()
    campo_produto.fill("")
    campo_produto.press_sequentially(item, delay=300)

    # Aguarda 2 segundos antes de clicar
    pagina.wait_for_timeout(2000)

    # Clica no botão de simulação
    pagina.get_by_role(
        "button", name="Simular compra"
    ).click()

    resultado = pagina.locator("#resultado")
    expect(resultado).not_to_be_empty(timeout=5000)

    # Captura o resultado
    obtido = resultado.inner_text()

    # Salva a evidência
    pagina.screenshot(
        path="evidencias/" + ct + ".png",
        full_page=True
    )

    print(ct, "| saldo:", saldo, "| item:", item)
    print("   esperado:", esperado)
    print("   obtido:  ", obtido)
    print("   evidência salva em: evidencias/" + ct + ".png")

    try:
        expect(resultado).to_contain_text(esperado)
        print(ct, "PASSOU")

    finally:
        # Mantém a tela aberta mesmo se o teste falhar
        pagina.wait_for_timeout(5000)
        navegador.close()