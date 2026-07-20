import os
import pandas as pd

from coleta_dados import carregar_precos_por_estado
from metodologia_calculo import calcular_impacto_e32, gerar_ranking, resumo_nacional

DIR_DADOS = os.path.join(os.path.dirname(__file__), "..", "dados")


def rodar_pipeline() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    print("Etapa 1/3: coletando preços por estado (ANP)...")
    df_bruto = carregar_precos_por_estado()

    print("Etapa 2/3: aplicando metodologia de estimativa E32...")
    df_resultado = calcular_impacto_e32(df_bruto)
    ranking = gerar_ranking(df_resultado)
    resumo = resumo_nacional(df_resultado)

    print("Etapa 3/3: salvando resultados em dados/...")
    caminho_resultado = os.path.join(DIR_DADOS, "resultados_e32.csv")
    caminho_ranking = os.path.join(DIR_DADOS, "ranking_e32.csv")
    df_resultado.to_csv(caminho_resultado, index=False)
    ranking.to_csv(caminho_ranking, index=False)

    print(f"  -> {caminho_resultado}")
    print(f"  -> {caminho_ranking}")

    return df_resultado, ranking, resumo


if __name__ == "__main__":
    df_resultado, ranking, resumo = rodar_pipeline()

    print("\n=== RESUMO NACIONAL (E30 -> E32) ===")
    for k, v in resumo.items():
        print(f"  {k}: {v}")

    print(
        "\nObs.: o Governo Federal estimou uma redução média nacional de "
        "aproximadamente R$ 0,03/L. O modelo deste projeto calculou uma "
        f"redução média de R$ {resumo['reducao_media_rs_litro']:.4f}/L "
        "considerando os preços locais de gasolina e etanol de cada estado."
    )