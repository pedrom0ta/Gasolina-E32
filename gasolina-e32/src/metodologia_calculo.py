from __future__ import annotations
import pandas as pd

X1_MISTURA_ATUAL = 0.30
X2_MISTURA_NOVA = 0.32
FATOR_ANIDRO = 1.0


def calcular_impacto_e32(
    df: pd.DataFrame,
    x1: float = X1_MISTURA_ATUAL,
    x2: float = X2_MISTURA_NOVA,
    fator_anidro: float = FATOR_ANIDRO,
) -> pd.DataFrame:
    df = df.copy()

    df["preco_etanol_anidro_estimado"] = fator_anidro * df["preco_etanol_hidratado"]

    df["preco_gasolina_pura_estimado"] = (
        df["preco_gasolina_c_atual"] - x1 * df["preco_etanol_anidro_estimado"]
    ) / (1 - x1)

    df["preco_gasolina_e32_estimado"] = (
        (1 - x2) * df["preco_gasolina_pura_estimado"]
        + x2 * df["preco_etanol_anidro_estimado"]
    )

    df["reducao_rs_litro"] = df["preco_gasolina_c_atual"] - df["preco_gasolina_e32_estimado"]
    df["reducao_percentual"] = 100 * df["reducao_rs_litro"] / df["preco_gasolina_c_atual"]

    colunas_valor = [
        "preco_etanol_anidro_estimado",
        "preco_gasolina_pura_estimado",
        "preco_gasolina_e32_estimado",
        "reducao_rs_litro",
    ]
    df[colunas_valor] = df[colunas_valor].round(4)
    df["reducao_percentual"] = df["reducao_percentual"].round(2)

    return df


def gerar_ranking(df: pd.DataFrame) -> pd.DataFrame:
    ranking = df.sort_values("reducao_rs_litro", ascending=False).reset_index(drop=True)
    ranking.insert(0, "ranking", ranking.index + 1)
    return ranking


def resumo_nacional(df: pd.DataFrame) -> dict:
    return {
        "preco_medio_gasolina_atual": round(df["preco_gasolina_c_atual"].mean(), 4),
        "preco_medio_etanol": round(df["preco_etanol_hidratado"].mean(), 4),
        "preco_medio_gasolina_e32_estimado": round(df["preco_gasolina_e32_estimado"].mean(), 4),
        "reducao_media_rs_litro": round(df["reducao_rs_litro"].mean(), 4),
        "reducao_media_percentual": round(df["reducao_percentual"].mean(), 2),
        "n_estados_com_reducao": int((df["reducao_rs_litro"] > 0).sum()),
        "n_estados_com_aumento": int((df["reducao_rs_litro"] < 0).sum()),
    }


if __name__ == "__main__":
    from coleta_dados import carregar_precos_por_estado

    df_bruto = carregar_precos_por_estado()
    df_resultado = calcular_impacto_e32(df_bruto)
    ranking = gerar_ranking(df_resultado)

    print("=== RESUMO NACIONAL ===")
    for k, v in resumo_nacional(df_resultado).items():
        print(f"{k}: {v}")

    print("\n=== TOP 5 MAIOR REDUÇÃO ===")
    print(ranking.head(5)[["ranking", "estado", "reducao_rs_litro", "reducao_percentual"]])

    print("\n=== TOP 5 MENOR REDUÇÃO (ou aumento) ===")
    print(ranking.tail(5)[["ranking", "estado", "reducao_rs_litro", "reducao_percentual"]])