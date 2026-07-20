import os
import pandas as pd

CAMINHO_LOCAL = os.path.join(os.path.dirname(__file__), "..", "dados", "precos_referencia_anp.csv")

URLS_ANP_CANDIDATAS = [
    "https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-precos-semanais.csv",
]


def _tentar_download_anp() -> pd.DataFrame | None:
    for url in URLS_ANP_CANDIDATAS:
        try:
            df = pd.read_csv(url, sep=";", encoding="latin1")
            print(f"[coleta] Dados baixados com sucesso de: {url}")
            return df
        except Exception as e:
            print(f"[coleta] Falha ao baixar de {url}: {e}")
    return None


def carregar_precos_por_estado() -> pd.DataFrame:
    df_online = _tentar_download_anp()
    if df_online is not None:
        return df_online

    print("[coleta] Usando base de referência local (offline).")
    df = pd.read_csv(CAMINHO_LOCAL)
    return df


if __name__ == "__main__":
    df = carregar_precos_por_estado()
    print(df.head(27))
    print(f"\nTotal de UFs carregadas: {len(df)}")