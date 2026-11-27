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

def extrair_blocos_genericos(page, operador: str, url: str, exigir_eletrico: bool = False) -> list:
    """Lê todos os cartões/blocos visíveis que contêm valores em € e filtra viaturas elétricas."""
    propostas = []
    # Procura elementos que contenham o símbolo € e tenham texto suficiente para ser um cartão de carro
    elementos = page.locator("div, article, li, section").all()
    vistos = set()

    for el in elementos:
        try:
            texto = el.inner_text().strip()
        except:
            continue

        if "€" not in texto or len(texto) < 25 or len(texto) > 650:
            continue

        # Evitar processar o mesmo bloco repetido por elementos pai/filho
        assinatura = texto[:80]
        if assinatura in vistos:
            continue
        vistos.add(assinatura)

        tl = texto.lower()
        if exigir_eletrico:
            if not any(k in tl for k in ["100% elétrico", "elétrico", "electric", "bev", "ev"]):
                continue
            if any(h in tl for h in ["plug-in", "phev", "híbrido", "hybrid", "gasolina", "diesel", "gasóleo"]):
                continue

        linhas = [l.strip() for l in texto.split("\n") if len(l.strip()) > 2]
        if len(linhas) < 2:
            continue

        # Identificar a linha do modelo (normalmente a primeira linha que não é etiqueta promocional nem preço)
        modelo = ""
        for l in linhas[:4]:
            ll = l.lower()
            if "€" in l or "iva" in ll or "mês" in ll or "campanha" in ll or "destaque" in ll or "novo" == ll:
                continue
            modelo = l
            break

        if not modelo or len(modelo) < 3 or eh_comercial(modelo):
            continue

        linha_preco = next((l for l in linhas if "€" in l), "")
        renda = calcular_renda_sem_iva(linha_preco, texto)
        if renda < 120 or renda > 2500:
            continue

        ficha = obter_ficha_tecnica(modelo)
        # Se não reconheceu o modelo na base técnica e não tem indicação clara de carro, ignora lixo de menu
        if ficha["seg"] == "N/D" and not any(m in modelo.lower() for m in ["byd", "peugeot", "renault", "volvo", "bmw", "mercedes", "kia", "hyundai", "vw", "volkswagen", "skoda", "tesla", "fiat", "opel", "citroen", "citroën", "mg", "audi", "ford", "polestar", "cupra", "nissan", "toyota", "smart", "mini", "jeep", "alfa", "leapmotor", "xpeng"]):
            continue

        propostas.append({
            "Data": datetime.now().strftime("%Y-%m-%d"),
            "Operador": operador,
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

def extrair_ayvens(page) -> list:
    url = "https://ayvens.com"
    page.goto(url, timeout=60000, wait_until="networkidle")
    aceitar_cookies(page)
    page.wait_for_timeout(3000)
    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    page.wait_for_timeout(2000)
    print("Ayvens título:", page.title())
    return extrair_blocos_genericos(page, "Ayvens", url, exigir_eletrico=False)

def extrair_arval(page) -> list:
    url = "https://arval.pt"
    page.goto(url, timeout=60000, wait_until="networkidle")
    aceitar_cookies(page)
    page.wait_for_timeout(3000)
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
    print("Arval título:", page.title())
    return extrair_blocos_genericos(page, "Arval", url, exigir_eletrico=True)

def extrair_kinto(page) -> list:
    url = "https://kinto-mobility.eu"
    page.goto(url, timeout=60000, wait_until="networkidle")
    aceitar_cookies(page)
    page.wait_for_timeout(3000)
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
    print("KINTO título:", page.title())
    return extrair_blocos_genericos(page, "KINTO", url, exigir_eletrico=True)

def correr():
    novas = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 1366, "height": 768},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
            locale="pt-PT"
        )
        page = context.new_page()
        for nome, fn in [("Ayvens", extrair_ayvens), ("Arval", extrair_arval), ("KINTO", extrair_kinto)]:
            try:
                dados = fn(page)
                if dados:
                    df_op = pd.DataFrame(dados).drop_duplicates(subset=["Operador", "Modelo", "Renda sem IVA (€)"])
                    novas.append(df_op)
                print(f"{nome}: {len(dados)} propostas extraídas.")
            except Exception as e:
                print(f"Erro {nome}: {e}")
        browser.close()

    if novas:
        df_hoje = pd.concat(novas, ignore_index=True)
        data_hoje = df_hoje["Data"].iloc
        if os.path.exists(FICHEIRO_DADOS):
            df_antigo = pd.read_csv(FICHEIRO_DADOS)
            df_antigo = df_antigo[df_antigo["Data"] != data_hoje]
            variacoes = []
            for _, r in df_hoje.iterrows():
                h = df_antigo[(df_antigo["Operador"] == r["Operador"]) & (df_antigo["Modelo"] == r["Modelo"]) & (df_antigo["Km Anuais"] == r["Km Anuais"])]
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
    else:
        print("Aviso: Nenhuma proposta encontrada nesta execução.")
        if not os.path.exists(FICHEIRO_DADOS):
            pd.DataFrame(columns=[
                "Data", "Operador", "Modelo", "Segmento", "Renda sem IVA (€)", "Variação (€)",
                "Tem Seguro", "Km Anuais", "Mala Chapeleira (L)", "Frunk (L)", "WLTP Comb. (km)",
                "Carga DC (kW)", "Carga AC (kW)", "Câmara 360º", "Conforto (1-10)", "Insonorização (1-10)", "URL"
            ]).to_csv(FICHEIRO_DADOS, index=False)

if __name__ == "__main__":
    correr()
