# Automação de Navegador Web e Captura de Páginas

Conjunto de utilitários em **Python** utilizando **Playwright** e **Selenium** para automação de rolagem gradual (*lazy loading*), extração de imagens renderizadas e exportação de páginas web completas em formato **PDF**.

## Estrutura do Repositório

* **`captura_imagens_pagina.py`** *(Playwright)*
  * Inicia um contexto de navegador persistente para navegação assistida.
  * Realiza rolagem progressiva até o final da página para acionar o carregamento sob demanda (*lazy loading*).
  * Coleta URLs únicas de imagens renderizadas, reutiliza os cookies e headers da sessão ativa e salva os arquivos padronizados em `.jpg`.

* **`capturar_pagina_pdf.py`** *(Selenium + Chrome DevTools Protocol)*
  * Automatiza o Chrome via `webdriver-manager`, executa rolagem completa da página para garantir a renderização de todos os elementos visuais e utiliza `Page.printToPDF` para exportar o conteúdo inteiro em um único arquivo `.pdf` limpo (sem cabeçalhos/rodapés padrão de impressão).

## Como Executar

1. **Capturar imagens de uma página:**
   ```bash
   python captura_imagens_pagina.py

## Pré-requisitos

Instale as dependências do projeto:

```bash
pip install -r requirements.txt
playwright install chromium
