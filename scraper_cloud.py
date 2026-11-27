import os
import pandas as pd
from playwright.sync_api import sync_playwright
from datetime import datetime
from catalogo_tecnico import eh_comercial, obter_ficha_tecnica, calcular_renda_sem_iva, extrair_km_anuais

FICHEIRO_DADOS = "historico_renting.csv"

def aceitar_cookies(page):
    for sel in ["#onetrust-accept-btn-handler", "button:has-text('Aceitar todos')", "button:has-text('Aceitar')", ".cc-accept"]:
        try:
            btn = page.locator(sel).first
            if btn.is_visible(timeout=1500):
                btn.click()
                page.wait_for_timeout(500)
                break
        except:
            pass

def extrair_ayvens(page) -> list:
    url = "https://ayvens.com"
    page.goto(url, timeout=60000, wait_until="domcontentloaded")
    aceitar_cookies(page)
    page.wait_for_timeout(3000)
    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    page.wait_for_timeout(1500)

    propostas = []
    for card in page.locator("article, [class*='offer-card'], [class*='vehicle-card'], [class*='ProductCard']").all():
        texto = card.inner_text()
        if "€" not in texto:
            continue
        linhas = [l.strip() for l in texto.split("\n") if l.strip()]
        modelo = linhas[0] if linhas else ""
        if len(modelo) < 3 or "renting" in modelo.lower() or eh_comercial(modelo):
            continue
        linha_preco = next((l for l in linhas if "€" in l), "")
        renda = calcular_renda_sem_iva(linha_preco, texto)
        if renda == 0:
            continue
        ficha = obter_ficha_tecnica(modelo)
        propostas.append({
            "Data": datetime.now().strftime("%Y-%m-%d"),
            "Operador": "Ayvens",
            "Modelo": modelo,
            "Segmento": ficha["seg"],
            "Renda sem IVA (€)": renda,
            "Tem Seguro": "Sim" if ("seguro" in texto.lower() or "tudo incluído" in texto.lower() or "sem iva" in texto.lower()) else "Verificar",
            "Km Anuais": extrair_km_anuais(texto),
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

def extrair_arval(page) -> list:
    url = "https://arval.pt"
    page.goto(url, timeout=60000, wait_until="domcontentloaded")
    aceitar_cookies(page)
    page.wait_for_timeout(3000)
    while True:
        try:
            ver_mais = page.locator("button:has-text('Ver mais'), a:has-text('Mostrar mais')").first
            if ver_mais.is_visible(timeout=2000):
                ver_mais.click()
                page.wait_for_timeout(1500)
            else:
                break
        except:
            break

    propostas = []
    for card in page.locator(".views-row, [class*='offer'], [class*='vehicle-item'], article").all():
        texto = card.inner_text()
        if "€" not in texto:
            continue
        tl = texto.lower()
        if not any(k in tl for k in ["100% elétrico", "bev", "elétrico"]) or any(k in tl for k in ["plug-in", "phev", "híbrido"]):
            continue
        linhas = [l.strip() for l in texto.split("\n") if l.strip()]
        modelo = linhas[0] if linhas else ""
        if eh_comercial(modelo):
            continue
        linha_preco = next((l for l in linhas if "€" in l), "")
        renda = calcular_renda_sem_iva(linha_preco, texto)
        if renda == 0:
            continue
        ficha = obter_ficha_tecnica(modelo)
        propostas.append({
            "Data": datetime.now().strftime("%Y-%m-%d"),
            "Operador": "Arval",
            "Modelo": modelo,
            "Segmento": ficha["seg"],
            "Renda sem IVA (€)": renda,
            "Tem Seguro": "Sim",
            "Km Anuais": extrair_km_anuais(texto),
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

def extrair_kinto(page) -> list:
    url = "https://kinto-mobility.eu"
    page.goto(url, timeout=60000, wait_until="domcontentloaded")
    aceitar_cookies(page)
    page.wait_for_timeout(3000)
    try:
        filtro_ev = page.locator("label:has-text('Elétrico'), button:has-text('Elétrico')").first
        if filtro_ev.is_visible(timeout=2000):
            filtro_ev.click()
            page.wait_for_timeout(2000)
    except:
        pass
    for _ in range(5):
        try:
            btn_mais = page.locator("button:has-text('Carregar mais'), button:has-text('Ver mais')").first
            if btn_mais.is_visible(timeout=1500):
                btn_mais.click()
                page.wait_for_timeout(1500)
            else:
                break
        except:
            break

    propostas = []
    for card in page.locator("[class*='car-card'], [class*='vehicle-card'], article").all():
        texto = card.inner_text()
        if "€" not in texto:
            continue
        tl = texto.lower()
        if not any(k in tl for k in ["elétrico", "bev", "ev"]) or any(c in tl for c in ["gasolina", "gasóleo", "diesel", "hev", "mhev", "phev", "híbrido"]):
            continue
        linhas = [l.strip() for l in texto.split("\n") if l.strip()]
        modelo = linhas[0] if linhas else ""
        if eh_comercial(modelo):
            continue
        linha_preco = next((l for l in linhas if "€" in l), "")
        renda = calcular_renda_sem_iva(linha_preco, texto)
        if renda == 0:
            continue
        ficha = obter_ficha_tecnica(modelo)
        propostas.append({
            "Data": datetime.now().strftime("%Y-%m-%d"),
            "Operador": "KINTO",
            "Modelo": modelo,
            "Segmento": ficha["seg"],
            "Renda sem IVA (€)": renda,
            "Tem Seguro": "Sim",
            "Km Anuais": extrair_km_anuais(texto),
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

def correr():
    novas = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_context(viewport={"width": 1366, "height": 768}).new_page()
        for nome, fn in [("Ayvens", extrair_ayvens), ("Arval", extrair_arval), ("KINTO", extrair_kinto)]:
            try:
                dados = fn(page)
                if dados:
                    df_op = pd.DataFrame(dados).drop_duplicates(subset=["Operador", "Modelo", "Renda sem IVA (€)"])
                    novas.append(df_op)
                print(f"{nome}: {len(dados)} propostas.")
            except Exception as e:
                print(f"Erro {nome}: {e}")
        browser.close()

    if novas:
        df_hoje = pd.concat(novas, ignore_index=True)
        data_hoje = df_hoje["Data"].iloc[0]
        if os.path.exists(FICHEIRO_DADOS):
            df_antigo = pd.read_csv(FICHEIRO_DADOS)
            df_antigo = df_antigo[df_antigo["Data"] != data_hoje]
            variacoes = []
            for _, r in df_hoje.iterrows():
                h = df_antigo[(df_antigo["Operador"] == r["Operador"]) & (df_antigo["Modelo"] == r["Modelo"]) & (df_antigo["Km Anuais"] == r["Km Anuais"])]
                if not h.empty:
                    ult = h.sort_values("Data", ascending=False)["Renda sem IVA (€)"].iloc[0]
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
