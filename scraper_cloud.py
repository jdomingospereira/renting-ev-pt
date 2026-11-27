import os
import re
import pandas as pd
from playwright.sync_api import sync_playwright
from datetime import datetime
from catalogo_tecnico import eh_comercial, obter_ficha_tecnica, calcular_renda_sem_iva, extrair_km_anuais

FICHEIRO_DADOS = "historico_renting.csv"

def aceitar_cookies(page):
    for sel in [
        "#onetrust-accept-btn-handler",
        "button:has-text('Aceitar todos')",
        "button:has-text('Aceitar')",
        "button:has-text('Permitir')",
        "button:has-text('Accept all')",
        "button:has-text('Accept')",
        ".cc-accept"
    ]:
        try:
            btn = page.locator(sel).first
            if btn.is_visible(timeout=1500):
                btn.click()
                page.wait_for_timeout(800)
                break
        except:
            pass

def extrair_de_texto_completo(texto_total: str, operador: str, url: str, exigir_eletrico: bool = False) -> list:
    linhas = [l.strip() for l in texto_total.split("\n") if len(l.strip()) > 1]
    propostas = []
    vistos = set()

    for i, linha in enumerate(linhas):
        if "€" not in linha:
            continue
        # Ignorar banners de texto corrido tipo "Campanha Black Friday X: 399€"
        if len(linha) > 28 or ":" in linha:
            continue

        inicio = max(0, i - 5)
        fim = min(len(linhas), i + 6)
        bloco_linhas = linhas[inicio:fim]
        bloco_texto = " | ".join(bloco_linhas)
        bloco_lower = bloco_texto.lower()

        if exigir_eletrico:
            if not any(k in bloco_lower for k in ["100% elétrico", "elétrico", "electric", "bev", "ev"]):
                continue
            if any(h in bloco_lower for h in ["plug-in", "phev", "híbrido", "hybrid", "gasolina", "diesel", "gasóleo"]):
                continue

        renda = calcular_renda_sem_iva(linha, bloco_texto)
        if renda < 120 or renda > 2500:
            continue

        modelo = ""
        for cand in reversed(linhas[inicio:i]):
            cl = cand.lower()
            if any(x in cl for x in ["€", "iva", "mês", "meses", "km", "entrada", "campanha", "desde", "renting", "ver oferta", "saber mais", "elétrico", "100%", "black friday", "destaque"]):
                continue
            if 3 <= len(cand) <= 55:
                modelo = cand
                break

        if not modelo or eh_comercial(modelo):
            continue

        chave_unica = f"{operador}_{modelo}_{renda}"
        if chave_unica in vistos:
            continue
        vistos.add(chave_unica)

        ficha = obter_ficha_tecnica(modelo)
        propostas.append({
            "Data": datetime.now().strftime("%Y-%m-%d"),
            "Operador": operador,
            "Modelo": modelo,
            "Segmento": ficha["seg"],
            "Renda sem IVA (€)": renda,
            "Tem Seguro": "Sim",
            "Km Anuais": extrair_km_anuais(bloco_texto),
            "Mala Chapeleira (L)": ficha["mala"],
            "Frunk (L)": ficha["frunk"],
            "WLTP Comb. (km)": ficha["wltp"],
            "Carga DC (kW)": ficha["dc"],
            "Carga AC (kW)": ficha["ac"],
            "Câmara 360º": ficha["cam360"],
            "Conforto (1-10)": ficha["conforto"],
            "Insonorização (1-10)": ficha["insonorizacao"],
            "URL": url
        })
    return propostas

def extrair_ayvens(page) -> list:
    url_base = "https://ayvens.com"
    page.goto(url_base, timeout=60000, wait_until="domcontentloaded")
    page.wait_for_timeout(3000)

    # Se redirecionou para o seletor de país ("Select your location"), clicar em Portugal
    if "select your location" in page.locator("body").inner_text().lower():
        try:
            page.locator("a:has-text('Portugal'), button:has-text('Portugal')").first.click()
            page.wait_for_timeout(4000)
            # Navegar novamente para a página de elétricos já com o cookie de país ativo
            page.goto(url_base, timeout=60000, wait_until="domcontentloaded")
            page.wait_for_timeout(4000)
        except Exception as e:
            print(f"Erro ao selecionar Portugal na Ayvens: {e}")

    aceitar_cookies(page)
    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    page.wait_for_timeout(2000)
    print("Ayvens URL final:", page.url, "| Título:", page.title())
    return extrair_de_texto_completo(page.locator("body").inner_text(), "Ayvens", page.url, exigir_eletrico=False)

def extrair_arval(page) -> list:
    url = "https://arval.pt"
    page.goto(url, timeout=60000, wait_until="domcontentloaded")
    aceitar_cookies(page)
    page.wait_for_timeout(4000)
    for _ in range(5):
        try:
            ver_mais = page.locator("button:has-text('Ver mais'), a:has-text('Mostrar mais')").first
            if ver_mais.is_visible(timeout=1500):
                ver_mais.click()
                page.wait_for_timeout(1500)
            else:
                break
        except:
            break
    print("Arval URL final:", page.url)
    return extrair_de_texto_completo(page.locator("body").inner_text(), "Arval", url, exigir_eletrico=True)

def extrair_kinto(page) -> list:
    urls_tentativa = [
        "https://kinto-mobility.eu",
        "https://kinto-mobility.eu"
    ]
    for u in urls_tentativa:
        page.goto(u, timeout=60000, wait_until="domcontentloaded")
        aceitar_cookies(page)
        page.wait_for_timeout(3500)
        # Se abrir seletor de país na KINTO, escolher Portugal
        try:
            pt_link = page.locator("a:has-text('Portugal'), button:has-text('Portugal')").first
            if pt_link.is_visible(timeout=1500):
                pt_link.click()
                page.wait_for_timeout(3000)
        except:
            pass
        if "€" in page.locator("body").inner_text():
            break

    try:
        filtro_ev = page.locator("label:has-text('Elétrico'), button:has-text('Elétrico')").first
        if filtro_ev.is_visible(timeout=2000):
            filtro_ev.click()
            page.wait_for_timeout(2500)
    except:
        pass

    for _ in range(6):
        try:
            btn_mais = page.locator("button:has-text('Carregar mais'), button:has-text('Ver mais')").first
            if btn_mais.is_visible(timeout=1500):
                btn_mais.click()
                page.wait_for_timeout(1500)
            else:
                break
        except:
            break

    texto = page.locator("body").inner_text()
    print("KINTO URL final:", page.url, "| Tamanho:", len(texto))
    return extrair_de_texto_completo(texto, "KINTO", page.url, exigir_eletrico=True)

def correr():
    novas = []
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=["--disable-blink-features=AutomationControlled", "--no-sandbox"]
        )
        context = browser.new_context(
            viewport={"width": 1366, "height": 768},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            locale="pt-PT",
            timezone_id="Europe/Lisbon"
        )
        context.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        page = context.new_page()

        for nome, fn in [("Ayvens", extrair_ayvens), ("Arval", extrair_arval), ("KINTO", extrair_kinto)]:
            try:
                dados = fn(page)
                if dados:
                    df_op = pd.DataFrame(dados)
                    novas.append(df_op)
                print(f"--> {nome}: {len(dados)} propostas extraídas.")
            except Exception as e:
                print(f"--> Erro {nome}: {e}")
        browser.close()

    if novas:
        df_hoje = pd.concat(novas, ignore_index=True)
        data_hoje = df_hoje["Data"].iloc
        if os.path.exists(FICHEIRO_DADOS):
            df_antigo = pd.read_csv(FICHEIRO_DADOS)
            if not df_antigo.empty:
                df_antigo = df_antigo[df_antigo["Data"] != data_hoje]
            variacoes = []
            for _, r in df_hoje.iterrows():
                h = df_antigo[(df_antigo["Operador"] == r["Operador"]) & (df_antigo["Modelo"] == r["Modelo"]) & (df_antigo["Km Anuais"] == r["Km Anuais"])] if not df_antigo.empty else pd.DataFrame()
                if not h.empty:
                    ult = h.sort_values("Data", ascending=False)["Renda sem IVA (€)"].iloc
                    variacoes.append(round(r["Renda sem IVA (€)"] - ult, 2))
                else:
                    variacoes.append(0.0)
            df_hoje["Variação (€)"] = variacoes
            df_final = pd.concat([df_hoje, df_antigo], ignore_index=True)
        else:
            df_hoje["Variação (€)"] = 0.0
            df_final = df_hoje
        df_final.to_csv(FICHEIRO_DADOS, index=False)

if __name__ == "__main__":
    correr()
