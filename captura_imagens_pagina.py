from io import BytesIO
from pathlib import Path
import time
from urllib.parse import urljoin
from PIL import Image
from playwright.sync_api import sync_playwright
import requests


def rolar_pagina_completa(page, passo_px: int = 500, pausa_seg: float = 0.2) -> None:
    """Rola a página gradualmente para acionar o carregamento sob demanda (lazy loading)."""
    posicao = 0
    while True:
        altura_total = page.evaluate("document.body.scrollHeight")
        if posicao >= altura_total:
            break
        posicao = min(posicao + passo_px, altura_total)
        page.evaluate(f"window.scrollTo(0, {posicao})")
        time.sleep(pausa_seg)
    time.sleep(1)


def capturar_imagens(url_inicial: str, pasta_saida: Path, pasta_perfil: Path) -> None:
    pasta_saida.mkdir(parents=True, exist_ok=True)
    pasta_perfil.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        contexto = p.chromium.launch_persistent_context(
            user_data_dir=str(pasta_perfil),
            headless=False,
            args=["--start-maximized"],
        )
        page = contexto.pages[0] if contexto.pages else contexto.new_page()
        page.goto(url_inicial, wait_until="domcontentloaded")

        print("\n" + "=" * 50)
        print("1. Navegue até a página alvo no navegador aberto.")
        print("2. Aguarde o carregamento inicial do conteúdo.")
        print("3. Volte ao terminal e pressione ENTER para iniciar.")
        print("=" * 50)
        input("\n[Pressione ENTER quando a página estiver pronta...] ")

        print("[!] Rolando a página para carregar imagens sob demanda...")
        rolar_pagina_completa(page)

        elementos_img = page.query_selector_all("img")
        urls_unicas: list[str] = []
        for img in elementos_img:
            src = img.get_attribute("src")
            if src:
                url_completa = urljoin(page.url, src.strip())
                if url_completa not in urls_unicas:
                    urls_unicas.append(url_completa)

        if not urls_unicas:
            print("[X] Nenhuma imagem encontrada na página.")
            contexto.close()
            return

        print(f"[✓] {len(urls_unicas)} URLs de imagem encontradas. Baixando...")

        sessao = requests.Session()
        for cookie in contexto.cookies():
            sessao.cookies.set(cookie["name"], cookie["value"])

        headers = {
            "User-Agent": page.evaluate("navigator.userAgent"),
            "Referer": page.url,
        }

        salvas = 0
        for indice, url in enumerate(urls_unicas, start=1):
            try:
                resposta = sessao.get(url, headers=headers, timeout=15)
                if resposta.status_code == 200:
                    with Image.open(BytesIO(resposta.content)) as img_original:
                        img_rgb = img_original.convert("RGB")
                        destino = pasta_saida / f"imagem_{indice:03d}.jpg"
                        img_rgb.save(destino, "JPEG", quality=95)
                        salvas += 1
                        print(f" -> Salva: {destino.name}")
            except Exception as exc:
                print(f" [X] Falha ao baixar imagem {indice}: {exc}")

        print(f"\n[✓] Concluído! {salvas} imagem(ns) salva(s) em '{pasta_saida}'.")
        contexto.close()


if __name__ == "__main__":
    url_alvo = input("Informe a URL inicial (ou ENTER para about:blank): ").strip() or "about:blank"
    capturar_imagens(
        url_inicial=url_alvo,
        pasta_saida=Path("saida_imagens"),
        pasta_perfil=Path(".perfil_navegador"),
    )
