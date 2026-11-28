import os
import re
import pandas as pd
from playwright.sync_api import sync_playwright
from datetime import datetime

FICHEIRO_DADOS = "historico_renting.csv"

MODELOS_COMERCIAIS_IGNORAR = [
    "kangoo", "partner", "berlingo", "proace", "caddy", "e-vito", "vito",
    "e-sprinter", "sprinter", "etp3", "townstar", "doblo", "doblò", "scudo",
    "expert", "traveller", "jumpy", "boxer", "ducato", "master", "trafic",
    "vivaro", "movano", "transit", "e-transit", "crafter", "buzz cargo", "cargo", "furgão"
]

BASE_TECNICA = {
    "500e": {"nome": "Fiat 500e", "seg": "A", "mala": 185, "frunk": 0, "wltp": 320, "dc": 85, "ac": 11, "cam360": "Não", "conforto": 6.5, "insonorizacao": 6.0},
    "spring": {"nome": "Dacia Spring", "seg": "A", "mala": 308, "frunk": 0, "wltp": 225, "dc": 30, "ac": 6.6, "cam360": "Não", "conforto": 5.5, "insonorizacao": 5.0},
    "inster": {"nome": "Hyundai Inster", "seg": "A", "mala": 280, "frunk": 0, "wltp": 370, "dc": 85, "ac": 11, "cam360": "Não", "conforto": 7.0, "insonorizacao": 6.5},
    "dolphin surf": {"nome": "BYD Dolphin Surf", "seg": "A", "mala": 308, "frunk": 0, "wltp": 322, "dc": 85, "ac": 11, "cam360": "Sim", "conforto": 7.2, "insonorizacao": 6.8},
    "e-208": {"nome": "Peugeot e-208", "seg": "B", "mala": 309, "frunk": 0, "wltp": 410, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 7.5, "insonorizacao": 7.0},
    "e208": {"nome": "Peugeot e-208", "seg": "B", "mala": 309, "frunk": 0, "wltp": 410, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 7.5, "insonorizacao": 7.0},
    "corsa": {"nome": "Opel Corsa Electric", "seg": "B", "mala": 267, "frunk": 0, "wltp": 405, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 7.0, "insonorizacao": 7.0},
    "renault 5": {"nome": "Renault 5 E-Tech", "seg": "B", "mala": 326, "frunk": 0, "wltp": 410, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 8.0, "insonorizacao": 7.5},
    "r5": {"nome": "Renault 5 E-Tech", "seg": "B", "mala": 326, "frunk": 0, "wltp": 410, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 8.0, "insonorizacao": 7.5},
    "micra": {"nome": "Nissan Micra EV", "seg": "B", "mala": 326, "frunk": 0, "wltp": 400, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 7.8, "insonorizacao": 7.4},
    "e-c3": {"nome": "Citroën ë-C3", "seg": "B", "mala": 310, "frunk": 0, "wltp": 326, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 8.0, "insonorizacao": 6.5},
    "raval": {"nome": "Cupra Raval", "seg": "B", "mala": 350, "frunk": 0, "wltp": 440, "dc": 125, "ac": 11, "cam360": "Sim", "conforto": 7.8, "insonorizacao": 7.6},
    "e-2008": {"nome": "Peugeot e-2008", "seg": "B-SUV", "mala": 434, "frunk": 0, "wltp": 406, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 7.8, "insonorizacao": 7.2},
    "e2008": {"nome": "Peugeot e-2008", "seg": "B-SUV", "mala": 434, "frunk": 0, "wltp": 406, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 7.8, "insonorizacao": 7.2},
    "mokka": {"nome": "Opel Mokka Electric", "seg": "B-SUV", "mala": 310, "frunk": 0, "wltp": 407, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 7.2, "insonorizacao": 7.0},
    "kona": {"nome": "Hyundai Kona EV", "seg": "B-SUV", "mala": 466, "frunk": 27, "wltp": 514, "dc": 102, "ac": 11, "cam360": "Sim", "conforto": 8.2, "insonorizacao": 8.0},
    "kauai": {"nome": "Hyundai Kauai EV", "seg": "B-SUV", "mala": 466, "frunk": 27, "wltp": 514, "dc": 102, "ac": 11, "cam360": "Sim", "conforto": 8.2, "insonorizacao": 8.0},
    "ex30": {"nome": "Volvo EX30", "seg": "B-SUV", "mala": 318, "frunk": 7, "wltp": 476, "dc": 153, "ac": 11, "cam360": "Sim", "conforto": 8.0, "insonorizacao": 8.2},
    "single motor essential": {"nome": "Volvo EX30 Essential", "seg": "B-SUV", "mala": 318, "frunk": 7, "wltp": 337, "dc": 134, "ac": 11, "cam360": "Não", "conforto": 8.0, "insonorizacao": 8.2},
    "atto 2": {"nome": "BYD Atto 2", "seg": "B-SUV", "mala": 400, "frunk": 0, "wltp": 312, "dc": 65, "ac": 11, "cam360": "Sim", "conforto": 7.8, "insonorizacao": 7.5},
    "38.5 kwh plus": {"nome": "BYD Atto 2 / Dolphin Surf", "seg": "B-SUV", "mala": 400, "frunk": 0, "wltp": 312, "dc": 65, "ac": 11, "cam360": "Sim", "conforto": 7.8, "insonorizacao": 7.5},
    "puma": {"nome": "Ford Puma Gen-E", "seg": "B-SUV", "mala": 523, "frunk": 43, "wltp": 376, "dc": 100, "ac": 11, "cam360": "Sim", "conforto": 7.9, "insonorizacao": 7.6},
    "gen-e": {"nome": "Ford Puma Gen-E", "seg": "B-SUV", "mala": 523, "frunk": 43, "wltp": 376, "dc": 100, "ac": 11, "cam360": "Sim", "conforto": 7.9, "insonorizacao": 7.6},
    "junior": {"nome": "Alfa Romeo Junior Elettrica", "seg": "B-SUV", "mala": 400, "frunk": 0, "wltp": 410, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 7.7, "insonorizacao": 7.5},
    "aceman": {"nome": "MINI Aceman", "seg": "B-SUV", "mala": 300, "frunk": 0, "wltp": 405, "dc": 95, "ac": 11, "cam360": "Sim", "conforto": 7.6, "insonorizacao": 7.8},
    "600e": {"nome": "Fiat 600e", "seg": "B-SUV", "mala": 360, "frunk": 0, "wltp": 409, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 7.7, "insonorizacao": 7.3},
    "avenger": {"nome": "Jeep Avenger EV", "seg": "B-SUV", "mala": 355, "frunk": 0, "wltp": 400, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 7.6, "insonorizacao": 7.2},
    "id.3": {"nome": "VW ID.3", "seg": "C", "mala": 385, "frunk": 0, "wltp": 434, "dc": 120, "ac": 11, "cam360": "Não", "conforto": 8.2, "insonorizacao": 7.8},
    "megane": {"nome": "Renault Megane E-Tech", "seg": "C", "mala": 440, "frunk": 0, "wltp": 450, "dc": 130, "ac": 22, "cam360": "Sim", "conforto": 8.0, "insonorizacao": 8.0},
    "mégane": {"nome": "Renault Mégane E-Tech", "seg": "C", "mala": 440, "frunk": 0, "wltp": 450, "dc": 130, "ac": 22, "cam360": "Sim", "conforto": 8.0, "insonorizacao": 8.0},
    "born": {"nome": "Cupra Born", "seg": "C", "mala": 385, "frunk": 0, "wltp": 427, "dc": 120, "ac": 11, "cam360": "Não", "conforto": 7.8, "insonorizacao": 7.8},
    "dolphin": {"nome": "BYD Dolphin", "seg": "C", "mala": 345, "frunk": 0, "wltp": 427, "dc": 88, "ac": 11, "cam360": "Sim", "conforto": 8.0, "insonorizacao": 7.5},
    "mg4": {"nome": "MG4 Electric", "seg": "C", "mala": 363, "frunk": 0, "wltp": 450, "dc": 140, "ac": 11, "cam360": "Sim", "conforto": 7.8, "insonorizacao": 7.2},
    "niro": {"nome": "Kia Niro EV", "seg": "C-SUV", "mala": 475, "frunk": 20, "wltp": 460, "dc": 80, "ac": 11, "cam360": "Não", "conforto": 8.3, "insonorizacao": 8.0},
    "atto 3": {"nome": "BYD Atto 3", "seg": "C-SUV", "mala": 440, "frunk": 0, "wltp": 420, "dc": 88, "ac": 11, "cam360": "Sim", "conforto": 8.2, "insonorizacao": 7.8},
    "elroq": {"nome": "Skoda Elroq", "seg": "C-SUV", "mala": 470, "frunk": 0, "wltp": 560, "dc": 175, "ac": 11, "cam360": "Sim", "conforto": 8.8, "insonorizacao": 8.5},
    "ev3": {"nome": "Kia EV3", "seg": "C-SUV", "mala": 460, "frunk": 25, "wltp": 605, "dc": 128, "ac": 11, "cam360": "Sim", "conforto": 8.6, "insonorizacao": 8.4},
    "eqa": {"nome": "Mercedes EQA", "seg": "C-SUV", "mala": 340, "frunk": 0, "wltp": 560, "dc": 100, "ac": 11, "cam360": "Sim", "conforto": 8.7, "insonorizacao": 8.8},
    "ix1": {"nome": "BMW iX1", "seg": "C-SUV", "mala": 490, "frunk": 0, "wltp": 474, "dc": 130, "ac": 11, "cam360": "Sim", "conforto": 8.5, "insonorizacao": 8.6},
    "ex40": {"nome": "Volvo EX40", "seg": "C-SUV", "mala": 410, "frunk": 31, "wltp": 572, "dc": 200, "ac": 11, "cam360": "Sim", "conforto": 8.5, "insonorizacao": 8.5},
    "single motor core": {"nome": "Volvo EX40 Core", "seg": "C-SUV", "mala": 410, "frunk": 31, "wltp": 479, "dc": 135, "ac": 11, "cam360": "Não", "conforto": 8.5, "insonorizacao": 8.5},
    "xc40": {"nome": "Volvo XC40 Recharge", "seg": "C-SUV", "mala": 410, "frunk": 31, "wltp": 572, "dc": 200, "ac": 11, "cam360": "Sim", "conforto": 8.5, "insonorizacao": 8.5},
    "c40": {"nome": "Volvo EC40", "seg": "C-SUV", "mala": 404, "frunk": 31, "wltp": 580, "dc": 200, "ac": 11, "cam360": "Sim", "conforto": 8.5, "insonorizacao": 8.5},
    "scenic": {"nome": "Renault Scenic E-Tech", "seg": "C-SUV", "mala": 545, "frunk": 0, "wltp": 625, "dc": 150, "ac": 22, "cam360": "Sim", "conforto": 8.7, "insonorizacao": 8.5},
    "e-3008": {"nome": "Peugeot e-3008", "seg": "C-SUV", "mala": 520, "frunk": 0, "wltp": 527, "dc": 160, "ac": 11, "cam360": "Sim", "conforto": 8.6, "insonorizacao": 8.5},
    "explorer": {"nome": "Ford Explorer EV", "seg": "C-SUV", "mala": 450, "frunk": 0, "wltp": 602, "dc": 185, "ac": 11, "cam360": "Sim", "conforto": 8.4, "insonorizacao": 8.3},
    "pro urban": {"nome": "Ford Explorer Pro Urban", "seg": "C-SUV", "mala": 450, "frunk": 0, "wltp": 572, "dc": 135, "ac": 11, "cam360": "Sim", "conforto": 8.4, "insonorizacao": 8.3},
    "model 3": {"nome": "Tesla Model 3", "seg": "D", "mala": 594, "frunk": 88, "wltp": 513, "dc": 170, "ac": 11, "cam360": "Não", "conforto": 8.4, "insonorizacao": 8.9},
    "ioniq 6": {"nome": "Hyundai Ioniq 6", "seg": "D", "mala": 401, "frunk": 45, "wltp": 614, "dc": 233, "ac": 11, "cam360": "Sim", "conforto": 8.8, "insonorizacao": 9.0},
    "i4": {"nome": "BMW i4", "seg": "D", "mala": 470, "frunk": 0, "wltp": 590, "dc": 205, "ac": 11, "cam360": "Sim", "conforto": 8.9, "insonorizacao": 9.1},
    "polestar 2": {"nome": "Polestar 2", "seg": "D", "mala": 405, "frunk": 41, "wltp": 659, "dc": 205, "ac": 11, "cam360": "Sim", "conforto": 8.6, "insonorizacao": 8.8},
    "seal": {"nome": "BYD Seal", "seg": "D", "mala": 400, "frunk": 53, "wltp": 570, "dc": 150, "ac": 11, "cam360": "Sim", "conforto": 8.7, "insonorizacao": 8.8},
    "id.4": {"nome": "VW ID.4", "seg": "D-SUV", "mala": 543, "frunk": 0, "wltp": 550, "dc": 175, "ac": 11, "cam360": "Sim", "conforto": 8.7, "insonorizacao": 8.5},
    "model y": {"nome": "Tesla Model Y", "seg": "D-SUV", "mala": 854, "frunk": 117, "wltp": 533, "dc": 250, "ac": 11, "cam360": "Não", "conforto": 8.2, "insonorizacao": 8.7},
"enyaq": {"nome": "Skoda Enyaq", "seg": "D-SUV", "mala": 585, "frunk": 0, "wltp": 565, "dc": 175, "ac": 11, "cam360": "Sim", "conforto": 9.0, "insonorizacao": 8.8},
"ioniq 5": {"nome": "Hyundai Ioniq 5", "seg": "D-SUV", "mala": 520, "frunk": 57, "wltp": 570, "dc": 240, "ac": 11, "cam360": "Sim", "conforto": 9.0, "insonorizacao": 8.9},
"ev6": {"nome": "Kia EV6", "seg": "D-SUV", "mala": 490, "frunk": 52, "wltp": 582, "dc": 240, "ac": 11, "cam360": "Sim", "conforto": 8.6, "insonorizacao": 8.7},
"polestar 4": {"nome": "Polestar 4", "seg": "D-SUV", "mala": 526, "frunk": 15, "wltp": 620, "dc": 200, "ac": 22, "cam360": "Sim", "conforto": 9.1, "insonorizacao": 9.2},
"bz4x": {"nome": "Toyota bZ4X", "seg": "D-SUV", "mala": 452, "frunk": 0, "wltp": 513, "dc": 150, "ac": 11, "cam360": "Sim", "conforto": 8.5, "insonorizacao": 8.2},
"seal u": {"nome": "BYD Seal U", "seg": "D-SUV", "mala": 425, "frunk": 0, "wltp": 500, "dc": 140, "ac": 11, "cam360": "Sim", "conforto": 8.8, "insonorizacao": 8.6},
"sealion 7": {"nome": "BYD Sealion 7", "seg": "D-SUV", "mala": 520, "frunk": 58, "wltp": 502, "dc": 230, "ac": 11, "cam360": "Sim", "conforto": 8.9, "insonorizacao": 8.9},
"q4": {"nome": "Audi Q4 e-tron", "seg": "D-SUV", "mala": 520, "frunk": 0, "wltp": 534, "dc": 175, "ac": 11, "cam360": "Sim", "conforto": 8.9, "insonorizacao": 8.9},
"tavascan": {"nome": "Cupra Tavascan", "seg": "D-SUV", "mala": 540, "frunk": 0, "wltp": 568, "dc": 135, "ac": 11, "cam360": "Sim", "conforto": 8.6, "insonorizacao": 8.6},
"id.7": {"nome": "VW ID.7", "seg": "E", "mala": 532, "frunk": 0, "wltp": 621, "dc": 175, "ac": 11, "cam360": "Sim", "conforto": 9.4, "insonorizacao": 9.3},
"eqe": {"nome": "Mercedes EQE", "seg": "E", "mala": 430, "frunk": 0, "wltp": 660, "dc": 170, "ac": 11, "cam360": "Sim", "conforto": 9.6, "insonorizacao": 9.6},
    "i5": {"nome": "BMW i5", "seg": "E", "mala": 490, "frunk": 0, "wltp": 582, "dc": 205, "ac": 11, "cam360": "Sim", "conforto": 9.5, "insonorizacao": 9.5},
"a6": {"nome": "Audi A6 e-tron", "seg": "E", "mala": 502, "frunk": 27, "wltp": 756, "dc": 270, "ac": 11, "cam360": "Sim", "conforto": 9.6, "insonorizacao": 9.6},
"ev9": {"nome": "Kia EV9", "seg": "E-SUV", "mala": 828, "frunk": 90, "wltp": 563, "dc": 210, "ac": 11, "cam360": "Sim", "conforto": 9.4, "insonorizacao": 9.3},
"ix": {"nome": "BMW iX", "seg": "E-SUV", "mala": 500, "frunk": 0, "wltp": 630, "dc": 195, "ac": 11, "cam360": "Sim", "conforto": 9.6, "insonorizacao": 9.6},
"q6": {"nome": "Audi Q6 e-tron", "seg": "E-SUV", "mala": 526, "frunk": 64, "wltp": 625, "dc": 270, "ac": 11, "cam360": "Sim", "conforto": 9.4, "insonorizacao": 9.4},
"e-tron": {"nome": "Audi e-tron", "seg": "E-SUV", "mala": 660, "frunk": 60, "wltp": 582, "dc": 170, "ac": 11, "cam360": "Sim", "conforto": 9.5, "insonorizacao": 9.5},
"id. buzz": {"nome": "VW ID. Buzz", "seg": "MPV", "mala": 1121, "frunk": 0, "wltp": 461, "dc": 185, "ac": 11, "cam360": "Sim", "conforto": 9.0, "insonorizacao": 8.6}
}
def eh_comercial(texto: str) -> bool:
    tl = texto.lower()
    return any(com in tl for com in MODELOS_COMERCIAIS_IGNORAR)

def identificar_viatura(bloco_texto: str) -> dict:
    tl = bloco_texto.lower()
    for chave in sorted(BASE_TECNICA.keys(), key=len, reverse=True):
        if chave in tl:
            return BASE_TECNICA[chave]
    return None

def calcular_renda_sem_iva(texto_preco: str, texto_contexto: str = "") -> float:
    limpo = texto_preco.replace(" ", "").replace("\xa0", "")
    match = re.search(r'(\d+(?:[.,]\d+)?)', limpo)
    if not match:
        return 0.0
    raw_num = match.group(1)
    valor = float(raw_num.replace(".", "").replace(",", ".")) if ("," in raw_num and "." in raw_num) else float(raw_num.replace(",", "."))
    contexto_total = (texto_preco + " " + texto_contexto).lower()
    if ("com iva" in contexto_total or "iva inc" in contexto_total) and not any(x in contexto_total for x in ["sem iva", "+iva", "+ iva"]):
        valor = valor / 1.23
    return round(valor, 2)

def extrair_km_anuais(texto: str) -> int:
    match = re.search(r'(\d{2,3})[\.\s]?(\d{3})\s*km', texto, re.IGNORECASE)
    return int(match.group(1) + match.group(2)) if match else 10000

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
            if btn.is_visible(timeout=1000):
                btn.click()
                page.wait_for_timeout(500)
                break
        except:
            pass

def extrair_de_texto_completo(texto_total: str, operador: str, url: str, exigir_eletrico: bool = False) -> list:
    linhas = [l.strip() for l in texto_total.split("\n") if len(l.strip()) > 1]
    propostas = []
    vistos = set()

    for i, linha in enumerate(linhas):
        if "€" not in linha or len(linha) > 35 or ":" in linha:
            continue

        inicio = max(0, i - 9)
        fim = min(len(linhas), i + 5)
        bloco_linhas = linhas[inicio:fim]
        bloco_texto = " | ".join(bloco_linhas)
        bloco_lower = bloco_texto.lower()

        if eh_comercial(bloco_texto):
            continue

        if exigir_eletrico:
            if not any(k in bloco_lower for k in ["100% elétrico", "elétrico", "electric", "bev", "ev"]):
                continue
            if any(h in bloco_lower for h in ["plug-in", "phev", "híbrido", "hybrid", "gasolina", "diesel", "gasóleo"]):
                continue

        renda = calcular_renda_sem_iva(linha, bloco_texto)
        if renda < 120 or renda > 2500:
            continue

        ficha = identificar_viatura(bloco_texto)
        if not ficha:
            continue

        modelo_limpo = ficha["nome"]
        chave_unica = f"{operador}_{modelo_limpo}_{renda}"
        if chave_unica in vistos:
            continue
        vistos.add(chave_unica)

        propostas.append({
            "Data": datetime.now().strftime("%Y-%m-%d"),
            "Operador": operador,
            "Modelo": modelo_limpo,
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
    page.goto(url_base, timeout=45000, wait_until="domcontentloaded")
    page.wait_for_timeout(3000)

    if "select your location" in page.locator("body").inner_text().lower():
        try:
            page.get_by_text("Portugal", exact=True).first.click(timeout=5000)
            page.wait_for_timeout(3000)
            page.goto(url_base, timeout=45000, wait_until="domcontentloaded")
            page.wait_for_timeout(3000)
        except Exception as e:
            print(f"Ayvens país: {e}")

    aceitar_cookies(page)
    for pos in ["0.3", "0.6", "1.0"]:
        page.evaluate(f"window.scrollTo(0, document.body.scrollHeight * {pos})")
        page.wait_for_timeout(1200)

    texto = page.locator("body").inner_text()
    print("Ayvens URL:", page.url, "| Euros encontrados:", texto.count("€"))
    return extrair_de_texto_completo(texto, "Ayvens", page.url, exigir_eletrico=False)

def extrair_arval(page) -> list:
    url = "https://arval.pt"
    page.goto(url, timeout=45000, wait_until="domcontentloaded")
    aceitar_cookies(page)
    page.wait_for_timeout(3000)
    for _ in range(4):
        try:
            ver_mais = page.locator("button:has-text('Ver mais'), a:has-text('Mostrar mais')").first
            if ver_mais.is_visible(timeout=1000):
                ver_mais.click()
                page.wait_for_timeout(1200)
            else:
                break
        except:
            break
    texto = page.locator("body").inner_text()
    print("Arval URL:", page.url, "| Euros encontrados:", texto.count("€"))
    return extrair_de_texto_completo(texto, "Arval", url, exigir_eletrico=True)

def extrair_kinto(page) -> list:
    url_catalogo = "https://kinto-mobility.eu"
    page.goto(url_catalogo, timeout=45000, wait_until="domcontentloaded")
    aceitar_cookies(page)
    page.wait_for_timeout(3000)

    if "/eu/en" in page.url:
        try:
            page.locator("button:has-text('EU'), a:has-text('EU'), [aria-label*='country'], [aria-label*='region']").first.click(timeout=3000)
            page.wait_for_timeout(1500)
            page.get_by_text("Portugal", exact=False).first.click(timeout=4000)
            page.wait_for_timeout(3000)
            page.goto(url_catalogo, timeout=45000, wait_until="domcontentloaded")
            page.wait_for_timeout(3000)
        except Exception as e:
            print(f"KINTO país: {e}")

    try:
        filtro_ev = page.locator("label:has-text('Elétrico'), button:has-text('Elétrico')").first
        if filtro_ev.is_visible(timeout=1500):
            filtro_ev.click()
            page.wait_for_timeout(2000)
    except:
        pass

    texto = page.locator("body").inner_text()
    print("KINTO URL:", page.url, "| Euros encontrados:", texto.count("€"))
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
            timezone_id="Europe/Lisbon",
            geolocation={"latitude": 38.7223, "longitude": -9.1393},
            permissions=["geolocation"]
        )
        context.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        page = context.new_page()

        for nome, fn in [("Ayvens", extrair_ayvens), ("Arval", extrair_arval), ("KINTO", extrair_kinto)]:
            try:
                dados = fn(page)
                if dados:
                    novas.append(pd.DataFrame(dados))
                print(f"--> {nome}: {len(dados)} propostas extraídas.")
            except Exception as e:
                print(f"--> Erro {nome}: {e}")
        browser.close()

    if novas:
        df_hoje = pd.concat(novas, ignore_index=True)
        data_hoje = str(next(iter(df_hoje["Data"])))
        if os.path.exists(FICHEIRO_DADOS):
            df_antigo = pd.read_csv(FICHEIRO_DADOS)
            if not df_antigo.empty:
                df_antigo = df_antigo[df_antigo["Data"] != data_hoje]
            variacoes = []
            for _, r in df_hoje.iterrows():
                h = df_antigo[(df_antigo["Operador"] == r["Operador"]) & (df_antigo["Modelo"] == r["Modelo"]) & (df_antigo["Km Anuais"] == r["Km Anuais"])] if not df_antigo.empty else pd.DataFrame()
                if not h.empty:
                    ult = float(next(iter(h.sort_values("Data", ascending=False)["Renda sem IVA (€)"])))
                    variacoes.append(round(r["Renda sem IVA (€)"] - ult, 2))
                else:
                    variacoes.append(0.0)
            df_hoje["Variação (€)"] = variacoes
            df_final = pd.concat([df_hoje, df_antigo], ignore_index=True)
        else:
            df_hoje["Variação (€)"] = 0.0
            df_final = df_hoje
        df_final.to_csv(FICHEIRO_DADOS, index=False)
        print(f"Sucesso! {len(df_hoje)} propostas gravadas em {FICHEIRO_DADOS}.")

if __name__ == "__main__":
    correr()

def extrair_kinto(page) -> list:
    page.goto("https://kinto-mobility.eu", timeout=25000, wait_until="domcontentloaded")
    aceitar_cookies(page)
    page.wait_for_timeout(2000)

    url_catalogo = "https://kinto-mobility.eu"
    page.goto(url_catalogo, timeout=25000, wait_until="domcontentloaded")
    page.wait_for_timeout(2500)

    try:
        filtro_ev = page.locator("label:has-text('Elétrico'), button:has-text('Elétrico')").first
        if filtro_ev.is_visible(timeout=1500):
            filtro_ev.click()
            page.wait_for_timeout(2000)
    except:
        pass

    texto = page.locator("body").inner_text()
    print("KINTO URL:", page.url, "| Tamanho:", len(texto))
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
                    novas.append(pd.DataFrame(dados))
                print(f"--> {nome}: {len(dados)} propostas extraídas.")
            except Exception as e:
                print(f"--> Erro {nome}: {e}")
        browser.close()

    if novas:
        df_hoje = pd.concat(novas, ignore_index=True)
        data_hoje = str(next(iter(df_hoje["Data"])))
        if os.path.exists(FICHEIRO_DADOS):
            df_antigo = pd.read_csv(FICHEIRO_DADOS)
            if not df_antigo.empty:
                df_antigo = df_antigo[df_antigo["Data"] != data_hoje]
            variacoes = []
            for _, r in df_hoje.iterrows():
                h = df_antigo[(df_antigo["Operador"] == r["Operador"]) & (df_antigo["Modelo"] == r["Modelo"]) & (df_antigo["Km Anuais"] == r["Km Anuais"])] if not df_antigo.empty else pd.DataFrame()
                if not h.empty:
                    ult = float(next(iter(h.sort_values("Data", ascending=False)["Renda sem IVA (€)"])))
                    variacoes.append(round(r["Renda sem IVA (€)"] - ult, 2))
                else:
                    variacoes.append(0.0)
            df_hoje["Variação (€)"] = variacoes
            df_final = pd.concat([df_hoje, df_antigo], ignore_index=True)
        else:
            df_hoje["Variação (€)"] = 0.0
            df_final = df_hoje
        df_final.to_csv(FICHEIRO_DADOS, index=False)
        print(f"Sucesso! {len(df_hoje)} propostas gravadas em {FICHEIRO_DADOS}.")

if __name__ == "__main__":
    correr()
