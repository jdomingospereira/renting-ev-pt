import os
import re
import json
import urllib.parse
import requests
import pandas as pd
from bs4 import BeautifulSoup
from datetime import datetime

FICHEIRO_DADOS = "historico_renting.csv"
PROXY_PT = "https://proxy-pt" + chr(46) + "jdomingospereira" + chr(46) + "workers" + chr(46) + "dev/?url="
URL_ARVAL_BASE = "https://arval.pt"

MODELOS_COMERCIAIS_IGNORAR = [
    "kangoo", "partner", "berlingo", "proace", "caddy", "e-vito", "vito",
    "e-sprinter", "sprinter", "etp3", "townstar", "doblo", "doblò", "scudo",
    "expert", "traveller", "jumpy", "boxer", "ducato", "master", "trafic",
    "vivaro", "movano", "transit", "e-transit", "crafter", "buzz cargo", "cargo", "furgão", "van"
]

BASE_TECNICA = {
    "500e": {"seg": "A", "mala": 185, "frunk": 0, "wltp": 320, "dc": 85, "ac": 11, "cam360": "Não", "conforto": 6.5, "insonorizacao": 6.0},
    "spring": {"seg": "A", "mala": 308, "frunk": 0, "wltp": 225, "dc": 30, "ac": 6.6, "cam360": "Não", "conforto": 5.5, "insonorizacao": 5.0},
    "inster": {"seg": "A", "mala": 280, "frunk": 0, "wltp": 370, "dc": 85, "ac": 11, "cam360": "Não", "conforto": 7.0, "insonorizacao": 6.5},
    "dolphin surf": {"seg": "A", "mala": 308, "frunk": 0, "wltp": 322, "dc": 85, "ac": 11, "cam360": "Sim", "conforto": 7.2, "insonorizacao": 6.8},
    "e-208": {"seg": "B", "mala": 309, "frunk": 0, "wltp": 410, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 7.5, "insonorizacao": 7.0},
    "corsa": {"seg": "B", "mala": 267, "frunk": 0, "wltp": 405, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 7.0, "insonorizacao": 7.0},
    "renault 5": {"seg": "B", "mala": 326, "frunk": 0, "wltp": 410, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 8.0, "insonorizacao": 7.5},
    "r5": {"seg": "B", "mala": 326, "frunk": 0, "wltp": 410, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 8.0, "insonorizacao": 7.5},
    "micra": {"seg": "B", "mala": 326, "frunk": 0, "wltp": 400, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 7.8, "insonorizacao": 7.4},
    "e-c3": {"seg": "B", "mala": 310, "frunk": 0, "wltp": 326, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 8.0, "insonorizacao": 6.5},
    "raval": {"seg": "B", "mala": 350, "frunk": 0, "wltp": 440, "dc": 125, "ac": 11, "cam360": "Sim", "conforto": 7.8, "insonorizacao": 7.6},
    "e-2008": {"seg": "B-SUV", "mala": 434, "frunk": 0, "wltp": 406, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 7.8, "insonorizacao": 7.2},
    "mokka": {"seg": "B-SUV", "mala": 310, "frunk": 0, "wltp": 407, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 7.2, "insonorizacao": 7.0},
    "kona": {"seg": "B-SUV", "mala": 466, "frunk": 27, "wltp": 514, "dc": 102, "ac": 11, "cam360": "Sim", "conforto": 8.2, "insonorizacao": 8.0},
    "kauai": {"seg": "B-SUV", "mala": 466, "frunk": 27, "wltp": 514, "dc": 102, "ac": 11, "cam360": "Sim", "conforto": 8.2, "insonorizacao": 8.0},
    "ex30": {"seg": "B-SUV", "mala": 318, "frunk": 7, "wltp": 476, "dc": 153, "ac": 11, "cam360": "Sim", "conforto": 8.0, "insonorizacao": 8.2},
    "atto 2": {"seg": "B-SUV", "mala": 400, "frunk": 0, "wltp": 312, "dc": 65, "ac": 11, "cam360": "Sim", "conforto": 7.8, "insonorizacao": 7.5},
    "puma": {"seg": "B-SUV", "mala": 523, "frunk": 43, "wltp": 376, "dc": 100, "ac": 11, "cam360": "Sim", "conforto": 7.9, "insonorizacao": 7.6},
    "junior": {"seg": "B-SUV", "mala": 400, "frunk": 0, "wltp": 410, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 7.7, "insonorizacao": 7.5},
    "aceman": {"seg": "B-SUV", "mala": 300, "frunk": 0, "wltp": 405, "dc": 95, "ac": 11, "cam360": "Sim", "conforto": 7.6, "insonorizacao": 7.8},
    "600e": {"seg": "B-SUV", "mala": 360, "frunk": 0, "wltp": 409, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 7.7, "insonorizacao": 7.3},
    "avenger": {"seg": "B-SUV", "mala": 355, "frunk": 0, "wltp": 400, "dc": 100, "ac": 11, "cam360": "Não", "conforto": 7.6, "insonorizacao": 7.2},
    "id.3": {"seg": "C", "mala": 385, "frunk": 0, "wltp": 434, "dc": 120, "ac": 11, "cam360": "Não", "conforto": 8.2, "insonorizacao": 7.8},
    "megane": {"seg": "C", "mala": 440, "frunk": 0, "wltp": 450, "dc": 130, "ac": 22, "cam360": "Sim", "conforto": 8.0, "insonorizacao": 8.0},
    "mégane": {"seg": "C", "mala": 440, "frunk": 0, "wltp": 450, "dc": 130, "ac": 22, "cam360": "Sim", "conforto": 8.0, "insonorizacao": 8.0},
    "born": {"seg": "C", "mala": 385, "frunk": 0, "wltp": 427, "dc": 120, "ac": 11, "cam360": "Não", "conforto": 7.8, "insonorizacao": 7.8},
    "dolphin": {"seg": "C", "mala": 345, "frunk": 0, "wltp": 427, "dc": 88, "ac": 11, "cam360": "Sim", "conforto": 8.0, "insonorizacao": 7.5},
    "mg4": {"seg": "C", "mala": 363, "frunk": 0, "wltp": 450, "dc": 140, "ac": 11, "cam360": "Sim", "conforto": 7.8, "insonorizacao": 7.2},
    "niro": {"seg": "C-SUV", "mala": 475, "frunk": 20, "wltp": 460, "dc": 80, "ac": 11, "cam360": "Não", "conforto": 8.3, "insonorizacao": 8.0},
    "atto 3": {"seg": "C-SUV", "mala": 440, "frunk": 0, "wltp": 420, "dc": 88, "ac": 11, "cam360": "Sim", "conforto": 8.2, "insonorizacao": 7.8},
    "elroq": {"seg": "C-SUV", "mala": 470, "frunk": 0, "wltp": 560, "dc": 175, "ac": 11, "cam360": "Sim", "conforto": 8.8, "insonorizacao": 8.5},
    "ev3": {"seg": "C-SUV", "mala": 460, "frunk": 25, "wltp": 605, "dc": 128, "ac": 11, "cam360": "Sim", "conforto": 8.6, "insonorizacao": 8.4},
    "eqa": {"seg": "C-SUV", "mala": 340, "frunk": 0, "wltp": 560, "dc": 100, "ac": 11, "cam360": "Sim", "conforto": 8.7, "insonorizacao": 8.8},
    "ix1": {"seg": "C-SUV", "mala": 490, "frunk": 0, "wltp": 474, "dc": 130, "ac": 11, "cam360": "Sim", "conforto": 8.5, "insonorizacao": 8.6},
    "ex40": {"seg": "C-SUV", "mala": 410, "frunk": 31, "wltp": 572, "dc": 200, "ac": 11, "cam360": "Sim", "conforto": 8.5, "insonorizacao": 8.5},
    "xc40": {"seg": "C-SUV", "mala": 410, "frunk": 31, "wltp": 572, "dc": 200, "ac": 11, "cam360": "Sim", "conforto": 8.5, "insonorizacao": 8.5},
    "c40": {"seg": "C-SUV", "mala": 404, "frunk": 31, "wltp": 580, "dc": 200, "ac": 11, "cam360": "Sim", "conforto": 8.5, "insonorizacao": 8.5},
    "scenic": {"seg": "C-SUV", "mala": 545, "frunk": 0, "wltp": 625, "dc": 150, "ac": 22, "cam360": "Sim", "conforto": 8.7, "insonorizacao": 8.5},
    "e-3008": {"seg": "C-SUV", "mala": 520, "frunk": 0, "wltp": 527, "dc": 160, "ac": 11, "cam360": "Sim", "conforto": 8.6, "insonorizacao": 8.5},
    "explorer": {"seg": "C-SUV", "mala": 450, "frunk": 0, "wltp": 602, "dc": 185, "ac": 11, "cam360": "Sim", "conforto": 8.4, "insonorizacao": 8.3}
}
BASE_TECNICA.update({
    "model 3": {"seg": "D", "mala": 594, "frunk": 88, "wltp": 513, "dc": 170, "ac": 11, "cam360": "Não", "conforto": 8.4, "insonorizacao": 8.9},
    "ioniq 6": {"seg": "D", "mala": 401, "frunk": 45, "wltp": 614, "dc": 233, "ac": 11, "cam360": "Sim", "conforto": 8.8, "insonorizacao": 9.0},
    "i4": {"seg": "D", "mala": 470, "frunk": 0, "wltp": 590, "dc": 205, "ac": 11, "cam360": "Sim", "conforto": 8.9, "insonorizacao": 9.1},
    "polestar 2": {"seg": "D", "mala": 405, "frunk": 41, "wltp": 659, "dc": 205, "ac": 11, "cam360": "Sim", "conforto": 8.6, "insonorizacao": 8.8},
    "seal": {"seg": "D", "mala": 400, "frunk": 53, "wltp": 570, "dc": 150, "ac": 11, "cam360": "Sim", "conforto": 8.7, "insonorizacao": 8.8},
    "id.4": {"seg": "D-SUV", "mala": 543, "frunk": 0, "wltp": 550, "dc": 175, "ac": 11, "cam360": "Sim", "conforto": 8.7, "insonorizacao": 8.5},
    "model y": {"seg": "D-SUV", "mala": 854, "frunk": 117, "wltp": 533, "dc": 250, "ac": 11, "cam360": "Não", "conforto": 8.2, "insonorizacao": 8.7},
    "enyaq": {"seg": "D-SUV", "mala": 585, "frunk": 0, "wltp": 565, "dc": 175, "ac": 11, "cam360": "Sim", "conforto": 9.0, "insonorizacao": 8.8},
    "ioniq 5": {"seg": "D-SUV", "mala": 520, "frunk": 57, "wltp": 570, "dc": 240, "ac": 11, "cam360": "Sim", "conforto": 9.0, "insonorizacao": 8.9},
    "ev6": {"seg": "D-SUV", "mala": 490, "frunk": 52, "wltp": 582, "dc": 240, "ac": 11, "cam360": "Sim", "conforto": 8.6, "insonorizacao": 8.7},
    "polestar 4": {"seg": "D-SUV", "mala": 526, "frunk": 15, "wltp": 620, "dc": 200, "ac": 22, "cam360": "Sim", "conforto": 9.1, "insonorizacao": 9.2},
    "bz4x": {"seg": "D-SUV", "mala": 452, "frunk": 0, "wltp": 513, "dc": 150, "ac": 11, "cam360": "Sim", "conforto": 8.5, "insonorizacao": 8.2},
    "seal u": {"seg": "D-SUV", "mala": 425, "frunk": 0, "wltp": 500, "dc": 140, "ac": 11, "cam360": "Sim", "conforto": 8.8, "insonorizacao": 8.6},
    "sealion 7": {"seg": "D-SUV", "mala": 520, "frunk": 58, "wltp": 502, "dc": 230, "ac": 11, "cam360": "Sim", "conforto": 8.9, "insonorizacao": 8.9},
    "q4": {"seg": "D-SUV", "mala": 520, "frunk": 0, "wltp": 534, "dc": 175, "ac": 11, "cam360": "Sim", "conforto": 8.9, "insonorizacao": 8.9},
    "tavascan": {"seg": "D-SUV", "mala": 540, "frunk": 0, "wltp": 568, "dc": 135, "ac": 11, "cam360": "Sim", "conforto": 8.6, "insonorizacao": 8.6},
    "id.7": {"seg": "E", "mala": 532, "frunk": 0, "wltp": 621, "dc": 175, "ac": 11, "cam360": "Sim", "conforto": 9.4, "insonorizacao": 9.3},
    "eqe": {"seg": "E", "mala": 430, "frunk": 0, "wltp": 660, "dc": 170, "ac": 11, "cam360": "Sim", "conforto": 9.6, "insonorizacao": 9.6},
    "i5": {"seg": "E", "mala": 490, "frunk": 0, "wltp": 582, "dc": 205, "ac": 11, "cam360": "Sim", "conforto": 9.5, "insonorizacao": 9.5},
    "a6": {"seg": "E", "mala": 502, "frunk": 27, "wltp": 756, "dc": 270, "ac": 11, "cam360": "Sim", "conforto": 9.6, "insonorizacao": 9.6},
    "ev9": {"seg": "E-SUV", "mala": 828, "frunk": 90, "wltp": 563, "dc": 210, "ac": 11, "cam360": "Sim", "conforto": 9.4, "insonorizacao": 9.3},
    "ix": {"seg": "E-SUV", "mala": 500, "frunk": 0, "wltp": 630, "dc": 195, "ac": 11, "cam360": "Sim", "conforto": 9.6, "insonorizacao": 9.6},
    "q6": {"seg": "E-SUV", "mala": 526, "frunk": 64, "wltp": 625, "dc": 270, "ac": 11, "cam360": "Sim", "conforto": 9.4, "insonorizacao": 9.4},
    "e-tron": {"seg": "E-SUV", "mala": 660, "frunk": 60, "wltp": 582, "dc": 170, "ac": 11, "cam360": "Sim", "conforto": 9.5, "insonorizacao": 9.5},
    "id. buzz": {"seg": "MPV", "mala": 1121, "frunk": 0, "wltp": 461, "dc": 185, "ac": 11, "cam360": "Sim", "conforto": 9.0, "insonorizacao": 8.6}
})
def via_proxy(url_destino: str) -> str:
    return PROXY_PT + urllib.parse.quote(url_destino, safe="")

def eh_comercial(texto: str) -> bool:
    tl = texto.lower()
    return any(com in tl for com in MODELOS_COMERCIAIS_IGNORAR)

def obter_ficha_tecnica(texto_modelo: str) -> dict:
    tl = texto_modelo.lower()
    for chave in sorted(BASE_TECNICA.keys(), key=len, reverse=True):
        if chave in tl:
            return BASE_TECNICA[chave]
    return {"seg": "N/D", "mala": 0, "frunk": 0, "wltp": 0, "dc": 0, "ac": 0, "cam360": "Não", "conforto": 5.0, "insonorizacao": 5.0}

def extrair_arval_via_proxy() -> list:
    todas_propostas = []
    vistos = set()
    url_atual = URL_ARVAL_BASE
    urls_visitados = set()

    for num_pag in range(1, 15):
        if not url_atual or url_atual in urls_visitados:
            break
        urls_visitados.add(url_atual)

        try:
            resp = requests.get(via_proxy(url_atual), timeout=30)
            if resp.status_code != 200:
                print(f"Página {num_pag}: HTTP {resp.status_code}. Fim.")
                break
        except Exception as e:
            print(f"Erro na página {num_pag}: {e}")
            break

        soup = BeautifulSoup(resp.text, "html.parser")
        cartoes = soup.select("a[data-gtm-ga4-options]")
        if not cartoes:
            print(f"Página {num_pag}: 0 cartões encontrados. Fim.")
            break

        adicionados = 0
        for c in cartoes:
            try:
                texto_cartao = c.get_text(" ", strip=True).lower()
                raw_json = c.get("data-gtm-ga4-options", "")
                href = c.get("href", URL_ARVAL_BASE)
                dados_gtm = json.loads(raw_json)
                items = dados_gtm.get("ecommerce", {}).get("items", [])
                if not items:
                    continue
                item = next(iter(items)) if isinstance(items, list) else items

                energia = str(item.get("item_energy", "")).lower()
                # Verifica "elétrico" no JSON ou "100%" no texto do cartão, excluindo PHEV/Híbrido
                eh_ev = ("elétrico" in energia or "eletrico" in energia or "100%" in texto_cartao)
                eh_hibrido = any(h in (energia + " " + texto_cartao) for h in ["phev", "híbrido", "hibrido", "hybrid", "plug-in", "gasolina", "diesel"])
                if not eh_ev or eh_hibrido:
                    continue

                marca = str(item.get("item_brand", "")).strip()
                modelo = str(item.get("item_name", "")).strip()
                variante = str(item.get("item_variant", "")).strip()
                modelo_completo = f"{marca} {modelo}".strip()

                if eh_comercial(modelo_completo + " " + variante + " " + texto_cartao):
                    continue

                renda = float(item.get("price", 0))
                if renda < 120 or renda > 2500:
                    continue

                km_anuais = int(float(item.get("item_mileage", 10000)))
                m_aut = re.search(r'aut[:\s]*(\d{3})\s*km', variante + " " + texto_cartao, re.IGNORECASE)
                wltp_cartao = int(m_aut.group(1)) if m_aut else 0

                ficha = obter_ficha_tecnica(modelo_completo)
                link_final = href if href.startswith("http") else "https://arval.pt" + href
                nome_exibicao = f"{modelo_completo} ({variante})" if variante else modelo_completo

                chave = f"{nome_exibicao}_{renda}_{km_anuais}"
                if chave in vistos:
                    continue
                vistos.add(chave)

                todas_propostas.append({
                    "Data": datetime.now().strftime("%Y-%m-%d"),
                    "Operador": "Arval",
                    "Modelo": nome_exibicao,
                    "Segmento": ficha["seg"],
                    "Renda sem IVA (€)": round(renda, 2),
                    "Tem Seguro": "Sim",
                    "Km Anuais": km_anuais,
                    "Mala Chapeleira (L)": ficha["mala"],
                    "Frunk (L)": ficha["frunk"],
                    "WLTP Comb. (km)": wltp_cartao if wltp_cartao > 0 else ficha["wltp"],
                    "Carga DC (kW)": ficha["dc"],
                    "Carga AC (kW)": ficha["ac"],
                    "Câmara 360º": ficha["cam360"],
                    "Conforto (1-10)": ficha["conforto"],
                    "Insonorização (1-10)": ficha["insonorizacao"],
                    "URL": link_final
                })
                adicionados += 1
            except Exception as ex:
                print("Erro cartão:", ex)
                continue

        print(f"Página {num_pag}: {len(cartoes)} cartões lidos -> +{adicionados} novos 100% elétricos (Total: {len(todas_propostas)})")

        # Procurar o link real da seta direita (→) no HTML da paginação
        prox_url = None
        for a in soup.find_all("a", href=True):
            if "→" in a.get_text() or "next" in str(a.get("rel", "")).lower():
                h_next = a["href"]
                if h_next.startswith("?"):
                    prox_url = URL_ARVAL_BASE + h_next
                elif h_next.startswith("/"):
                    prox_url = "https://arval.pt" + h_next
                elif h_next.startswith("http"):
                    prox_url = h_next
                break
        url_atual = prox_url

    return todas_propostas

def correr():
    dados = extrair_arval_via_proxy()
    print(f"==> TOTAL ARVAL EXTRAÍDO: {len(dados)} propostas 100% elétricas.")
    if dados:
        df_hoje = pd.DataFrame(dados)
        data_hoje = str(next(iter(df_hoje["Data"])))
        if os.path.exists(FICHEIRO_DADOS):
            df_antigo = pd.read_csv(FICHEIRO_DADOS)
            if not df_antigo.empty:
                df_antigo = df_antigo[df_antigo["Data"] != data_hoje]
            variacoes = []
            for _, r in df_hoje.iterrows():
                h = df_antigo[(df_antigo["Modelo"] == r["Modelo"]) & (df_antigo["Km Anuais"] == r["Km Anuais"])] if not df_antigo.empty else pd.DataFrame()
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

if __name__ == "__main__":
    correr()
