import base64
from pathlib import Path
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager


def criar_driver() -> webdriver.Chrome:
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-gpu")
    service = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=options)


def rolar_para_carregar(driver: webdriver.Chrome, passo_px: int = 400, pausa_seg: float = 0.2) -> None:
    posicao_atual = 0
    while True:
        altura_total = driver.execute_script("return document.body.scrollHeight")
        if posicao_atual >= altura_total:
            break
        posicao_atual = min(posicao_atual + passo_px, altura_total)
        driver.execute_script(f"window.scrollTo(0, {posicao_atual});")
        time.sleep(pausa_seg)

    driver.execute_script("window.scrollTo(0, 0);")
    time.sleep(1)


def salvar_pagina_como_pdf(driver: webdriver.Chrome, arquivo_saida: Path) -> None:
    rolar_para_carregar(driver)
    resultado = driver.execute_cdp_cmd(
        "Page.printToPDF",
        {
            "printBackground": True,
            "preferCSSPageSize": True,
        },
    )
    arquivo_saida.parent.mkdir(parents=True, exist_ok=True)
    dados_pdf = base64.b64decode(resultado["data"])
    arquivo_saida.write_bytes(dados_pdf)
    print(f"[✓] PDF salvo em: {arquivo_saida.resolve()}")


if __name__ == "__main__":
    driver = criar_driver()
    try:
        url_inicial = input("Informe a URL inicial (ou ENTER para about:blank): ").strip() or "about:blank"
        driver.get(url_inicial)

        print("\n" + "=" * 50)
        print("1. Navegue até a página desejada no Chrome.")
        print("2. Aguarde a renderização do conteúdo.")
        print("3. Volte ao terminal e pressione ENTER para gerar o PDF.")
        print("=" * 50)
        input("\n[Pressione ENTER quando estiver pronto...] ")

        salvar_pagina_como_pdf(driver, Path("saida_pdf/pagina_capturada.pdf"))
    except Exception as exc:
        print(f"\n[X] Erro durante a execução: {exc}")
    finally:
        print("\n[!] Encerrando o navegador...")
        driver.quit()
