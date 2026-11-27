import re

MODELOS_COMERCIAIS_IGNORAR = [
    "kangoo", "partner", "berlingo", "proace", "caddy", "e-vito", "vito",
    "e-sprinter", "sprinter", "etp3", "townstar", "doblo", "doblò", "scudo",
    "expert", "traveller", "jumpy", "boxer", "ducato", "master", "trafic",
    "vivaro", "movano", "transit", "e-transit", "crafter", "buzz cargo", "cargo", "furgão"
]

BASE_TECNICA = {
    "500e": {"seg": "A", "mala": 185, "frunk": 0, "wltp": 320, "dc": 85, "ac": 11, "cam360": "Não", "conforto": 6.5, "insonorizacao": 6.0},
    "Spring": {"seg": "A", "mala": 308, "frunk": 0, "wltp": 225, "dc": 30, "ac": 6.6, "cam360": "Não", "conforto": 5.5, "insonorizacao": 5.0},
    "Inster": {"seg": "A", "mala": 280, "frunk": 0, "wltp": 370, "dc": 85, "ac": 11, "cam360": "Não", "conforto": 7.0, "insonorizacao": 6.5},
    "e-208": {"seg": "B", "mala": 309, "frunk": 0, "wltp": 410, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 7.5, "insonorizacao": 7.0},
    "Corsa": {"seg": "B", "mala": 267, "frunk": 0, "wltp": 405, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 7.0, "insonorizacao": 7.0},
    "R5": {"seg": "B", "mala": 326, "frunk": 0, "wltp": 410, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 8.0, "insonorizacao": 7.5},
    "Renault 5": {"seg": "B", "mala": 326, "frunk": 0, "wltp": 410, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 8.0, "insonorizacao": 7.5},
    "e-C3": {"seg": "B", "mala": 310, "frunk": 0, "wltp": 326, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 8.0, "insonorizacao": 6.5},
    "e-2008": {"seg": "B-SUV", "mala": 434, "frunk": 0, "wltp": 406, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 7.8, "insonorizacao": 7.2},
    "Mokka": {"seg": "B-SUV", "mala": 310, "frunk": 0, "wltp": 407, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 7.2, "insonorizacao": 7.0},
    "Kona": {"seg": "B-SUV", "mala": 466, "frunk": 27, "wltp": 514, "dc": 102, "ac": 11, "cam360": "Sim", "conforto": 8.2, "insonorizacao": 8.0},
    "Kauai": {"seg": "B-SUV", "mala": 466, "frunk": 27, "wltp": 514, "dc": 102, "ac": 11, "cam360": "Sim", "conforto": 8.2, "insonorizacao": 8.0},
    "EX30": {"seg": "B-SUV", "mala": 318, "frunk": 7, "wltp": 476, "dc": 153, "ac": 11, "cam360": "Sim", "conforto": 8.0, "insonorizacao": 8.2},
    "Atto 2": {"seg": "B-SUV", "mala": 400, "frunk": 0, "wltp": 312, "dc": 65, "ac": 11, "cam360": "Sim", "conforto": 7.8, "insonorizacao": 7.5},
    "ID.3": {"seg": "C", "mala": 385, "frunk": 0, "wltp": 434, "dc": 120, "ac": 11, "cam360": "Não", "conforto": 8.2, "insonorizacao": 7.8},
    "Megane": {"seg": "C", "mala": 440, "frunk": 0, "wltp": 450, "dc": 130, "ac": 22, "cam360": "Sim", "conforto": 8.0, "insonorizacao": 8.0},
    "Mégane": {"seg": "C", "mala": 440, "frunk": 0, "wltp": 450, "dc": 130, "ac": 22, "cam360": "Sim", "conforto": 8.0, "insonorizacao": 8.0},
    "Born": {"seg": "C", "mala": 385, "frunk": 0, "wltp": 427, "dc": 120, "ac": 11, "cam360": "Não", "conforto": 7.8, "insonorizacao": 7.8},
    "Dolphin": {"seg": "C", "mala": 345, "frunk": 0, "wltp": 427, "dc": 88, "ac": 11, "cam360": "Sim", "conforto": 8.0, "insonorizacao": 7.5},
    "MG4": {"seg": "C", "mala": 363, "frunk": 0, "wltp": 450, "dc": 140, "ac": 11, "cam360": "Sim", "conforto": 7.8, "insonorizacao": 7.2},
    "Niro": {"seg": "C-SUV", "mala": 475, "frunk": 20, "wltp": 460, "dc": 80, "ac": 11, "cam360": "Não", "conforto": 8.3, "insonorizacao": 8.0},
    "Atto 3": {"seg": "C-SUV", "mala": 440, "frunk": 0, "wltp": 420, "dc": 88, "ac": 11, "cam360": "Sim", "conforto": 8.2, "insonorizacao": 7.8},
    "Elroq": {"seg": "C-SUV", "mala": 470, "frunk": 0, "wltp": 560, "dc": 175, "ac": 11, "cam360": "Sim", "conforto": 8.8, "insonorizacao": 8.5},
    "EV3": {"seg": "C-SUV", "mala": 460, "frunk": 25, "wltp": 605, "dc": 128, "ac": 11, "cam360": "Sim", "conforto": 8.6, "insonorizacao": 8.4},
    "EQA": {"seg": "C-SUV", "mala": 340, "frunk": 0, "wltp": 560, "dc": 100, "ac": 11, "cam360": "Sim", "conforto": 8.7, "insonorizacao": 8.8},
    "iX1": {"seg": "C-SUV", "mala": 490, "frunk": 0, "wltp": 474, "dc": 130, "ac": 11, "cam360": "Sim", "conforto": 8.5, "insonorizacao": 8.6},
    "EX40": {"seg": "C-SUV", "mala": 410, "frunk": 31, "wltp": 572, "dc": 200, "ac": 11, "cam360": "Sim", "conforto": 8.5, "insonorizacao": 8.5},
    "XC40": {"seg": "C-SUV", "mala": 410, "frunk": 31, "wltp": 572, "dc": 200, "ac": 11, "cam360": "Sim", "conforto": 8.5, "insonorizacao": 8.5},
    "Scenic": {"seg": "C-SUV", "mala": 545, "frunk": 0, "wltp": 625, "dc": 150, "ac": 22, "cam360": "Sim", "conforto": 8.7, "insonorizacao": 8.5},
    "e-3008": {"seg": "C-SUV", "mala": 520, "frunk": 0, "wltp": 527, "dc": 160, "ac": 11, "cam360": "Sim", "conforto": 8.6, "insonorizacao": 8.5},
    "Explorer": {"seg": "C-SUV", "mala": 450, "frunk": 0, "wltp": 602, "dc": 185, "ac": 11, "cam360": "Sim", "conforto": 8.4, "insonorizacao": 8.3},
    "Model 3": {"seg": "D", "mala": 594, "frunk": 88, "wltp": 513, "dc": 170, "ac": 11, "cam360": "Não", "conforto": 8.4, "insonorizacao": 8.9},
    "Ioniq 6": {"seg": "D", "mala": 401, "frunk": 45, "wltp": 614, "dc": 233, "ac": 11, "cam360": "Sim", "conforto": 8.8, "insonorizacao": 9.0},
    "i4": {"seg": "D", "mala": 470, "frunk": 0, "wltp": 590, "dc": 205, "ac": 11, "cam360": "Sim", "conforto": 8.9, "insonorizacao": 9.1},
    "Seal": {"seg": "D", "mala": 400, "frunk": 53, "wltp": 570, "dc": 150, "ac": 11, "cam360": "Sim", "conforto": 8.7, "insonorizacao": 8.8},
    "ID.4": {"seg": "D-SUV", "mala": 543, "frunk": 0, "wltp": 550, "dc": 175, "ac": 11, "cam360": "Sim", "conforto": 8.7, "insonorizacao": 8.5},
    "Model Y": {"seg": "D-SUV", "mala": 854, "frunk": 117, "wltp": 533, "dc": 250, "ac": 11, "cam360": "Não", "conforto": 8.2, "insonorizacao": 8.7},
    "Enyaq": {"seg": "D-SUV", "mala": 585, "frunk": 0, "wltp": 565, "dc": 175, "ac": 11, "cam360": "Sim", "conforto": 9.0, "insonorizacao": 8.8},
    "Ioniq 5": {"seg": "D-SUV", "mala": 520, "frunk": 57, "wltp": 570, "dc": 240, "ac": 11, "cam360": "Sim", "conforto": 9.0, "insonorizacao": 8.9},
    "EV6": {"seg": "D-SUV", "mala": 490, "frunk": 52, "wltp": 582, "dc": 240, "ac": 11, "cam360": "Sim", "conforto": 8.6, "insonorizacao": 8.7},
    "bZ4X": {"seg": "D-SUV", "mala": 452, "frunk": 0, "wltp": 513, "dc": 150, "ac": 11, "cam360": "Sim", "conforto": 8.5, "insonorizacao": 8.2},
    "Seal U": {"seg": "D-SUV", "mala": 425, "frunk": 0, "wltp": 500, "dc": 140, "ac": 11, "cam360": "Sim", "conforto": 8.8, "insonorizacao": 8.6},
    "Sealion 7": {"seg": "D-SUV", "mala": 520, "frunk": 58, "wltp": 502, "dc": 230, "ac": 11, "cam360": "Sim", "conforto": 8.9, "insonorizacao": 8.9},
    "Q4": {"seg": "D-SUV", "mala": 520, "frunk": 0, "wltp": 534, "dc": 175, "ac": 11, "cam360": "Sim", "conforto": 8.9, "insonorizacao": 8.9},
    "ID.7": {"seg": "E", "mala": 532, "frunk": 0, "wltp": 621, "dc": 175, "ac": 11, "cam360": "Sim", "conforto": 9.4, "insonorizacao": 9.3},
    "EQE": {"seg": "E", "mala": 430, "frunk": 0, "wltp": 660, "dc": 170, "ac": 11, "cam360": "Sim", "conforto": 9.6, "insonorizacao": 9.6},
    "i5": {"seg": "E", "mala": 490, "frunk": 0, "wltp": 582, "dc": 205, "ac": 11, "cam360": "Sim", "conforto": 9.5, "insonorizacao": 9.5},
    "EV9": {"seg": "E-SUV", "mala": 828, "frunk": 90, "wltp": 563, "dc": 210, "ac": 11, "cam360": "Sim", "conforto": 9.4, "insonorizacao": 9.3},
    "iX": {"seg": "E-SUV", "mala": 500, "frunk": 0, "wltp": 630, "dc": 195, "ac": 11, "cam360": "Sim", "conforto": 9.6, "insonorizacao": 9.6},
    "ID. Buzz": {"seg": "MPV", "mala": 1121, "frunk": 0, "wltp": 461, "dc": 185, "ac": 11, "cam360": "Sim", "conforto": 9.0, "insonorizacao": 8.6}
}

def eh_comercial(modelo: str) -> bool:
    modelo_lower = modelo.lower()
    return any(com in modelo_lower for com in MODELOS_COMERCIAIS_IGNORAR)

def obter_ficha_tecnica(modelo: str) -> dict:
    chaves_ordenadas = sorted(BASE_TECNICA.keys(), key=len, reverse=True)
    for chave in chaves_ordenadas:
        if re.search(rf'\b{re.escape(chave.lower())}\b', modelo.lower()) or chave.lower() in modelo.lower():
            return BASE_TECNICA[chave]
    return {"seg": "N/D", "mala": 0, "frunk": 0, "wltp": 0, "dc": 0, "ac": 0, "cam360": "Não", "conforto": 5.0, "insonorizacao": 5.0}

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
