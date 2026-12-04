import json
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "dados_teste.json"


def carregar_dados():
    with open(DATA_FILE, "r", encoding="utf-8") as arquivo:
        return json.load(arquivo)


def executar_testes():
    dados = carregar_dados()

    with sync_playwright() as p:
        navegador = p.chromium.launch(headless=True)
        pagina = navegador.new_page()

        # 1. Cenario positivo: login valido com massa ficticia
        pagina.goto("https://the-internet.herokuapp.com/login")
        pagina.fill("#username", dados["login_valido"]["usuario"])
        pagina.fill("#password", dados["login_valido"]["senha"])
        pagina.click('button[type="submit"]')
        mensagem_sucesso = pagina.locator("#flash").inner_text()
        assert "You logged into a secure area!" in mensagem_sucesso

        # 2. Cenario negativo: login invalido
        pagina.goto("https://the-internet.herokuapp.com/login")
        pagina.fill("#username", dados["login_invalido"]["usuario"])
        pagina.fill("#password", dados["login_invalido"]["senha"])
        pagina.click('button[type="submit"]')
        mensagem_erro = pagina.locator("#flash").inner_text()
        assert "Your username is invalid!" in mensagem_erro

        # 3. Cenario de validacao de dados: estado de caixas de selecao (checkboxes)
        pagina.goto("https://the-internet.herokuapp.com/checkboxes")
        checkboxes = pagina.locator('#checkboxes input[type="checkbox"]')
        primeiro = checkboxes.nth(0)
        segundo = checkboxes.nth(1)

        if not primeiro.is_checked():
            primeiro.check()
        if segundo.is_checked():
            segundo.uncheck()

        assert primeiro.is_checked() is True
        assert segundo.is_checked() is False

        # 4. Cenario opcional: logout apos novo login valido
        pagina.goto("https://the-internet.herokuapp.com/login")
        pagina.fill("#username", dados["login_valido"]["usuario"])
        pagina.fill("#password", dados["login_valido"]["senha"])
        pagina.click('button[type="submit"]')
        pagina.click('a.button[href="/logout"]')
        mensagem_logout = pagina.locator("#flash").inner_text()
        assert "You logged out of the secure area!" in mensagem_logout

        navegador.close()

    print("Todos os cenarios de teste foram executados com sucesso!")


if __name__ == "__main__":
    executar_testes()
