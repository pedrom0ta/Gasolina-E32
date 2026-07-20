import os
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

DIR_DADOS = os.path.join(os.path.dirname(__file__), "..", "dados")
DIR_GRAFICOS = os.path.join(os.path.dirname(__file__), "..", "graficos")

CORES = {
    "atual": "#4C6EF5",
    "e32": "#40C057",
    "reducao": "#2B8A3E",
    "aumento": "#E03131",
}


def grafico_comparativo_antes_depois(df: pd.DataFrame):
    df = df.sort_values("reducao_rs_litro", ascending=False)
    fig, ax = plt.subplots(figsize=(14, 9))

    y = np.arange(len(df))
    altura = 0.38

    ax.barh(y + altura / 2, df["preco_gasolina_c_atual"], height=altura,
            color=CORES["atual"], label="Gasolina C atual (E30)")
    ax.barh(y - altura / 2, df["preco_gasolina_e32_estimado"], height=altura,
            color=CORES["e32"], label="Gasolina E32 (estimado)")

    ax.set_yticks(y)
    ax.set_yticklabels(df["estado"], fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel("Preço da gasolina (R$/L)")
    ax.set_title("Comparativo do preço da gasolina por estado: E30 (atual) x E32 (estimado)",
                 fontsize=13, fontweight="bold")
    ax.legend(loc="lower right")
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    fig.tight_layout()

    caminho = os.path.join(DIR_GRAFICOS, "comparativo_antes_depois.png")
    fig.savefig(caminho, dpi=150)
    plt.close(fig)
    print(f"Salvo: {caminho}")


def grafico_ranking_reducao(df: pd.DataFrame):
    df = df.sort_values("reducao_rs_litro", ascending=True)
    fig, ax = plt.subplots(figsize=(12, 9))

    cores = [CORES["reducao"] if v >= 0 else CORES["aumento"] for v in df["reducao_rs_litro"]]
    ax.barh(df["estado"], df["reducao_rs_litro"], color=cores)

    ax.set_xlabel("Redução estimada de preço (R$/L)")
    ax.set_title("Ranking de estados por redução estimada de preço com a gasolina E32",
                 fontsize=13, fontweight="bold")
    ax.axvline(0, color="black", linewidth=0.8)
    ax.grid(axis="x", linestyle="--", alpha=0.4)

    for i, v in enumerate(df["reducao_rs_litro"]):
        ax.text(v, i, f" R$ {v:.3f}", va="center",
                ha="left" if v >= 0 else "right", fontsize=8)

    fig.tight_layout()
    caminho = os.path.join(DIR_GRAFICOS, "ranking_reducao.png")
    fig.savefig(caminho, dpi=150)
    plt.close(fig)
    print(f"Salvo: {caminho}")


def grafico_dispersao_etanol_vs_reducao(df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(10, 7))
    cores_regiao = {
        "Norte": "#F08C00", "Nordeste": "#E8590C", "Centro-Oeste": "#2F9E44",
        "Sudeste": "#1971C2", "Sul": "#5F3DC4",
    }
    for regiao, grupo in df.groupby("regiao"):
        ax.scatter(
            grupo["preco_etanol_hidratado"], grupo["reducao_rs_litro"],
            label=regiao, s=90, color=cores_regiao.get(regiao, "gray"),
            edgecolor="white", linewidth=0.6,
        )
        for _, row in grupo.iterrows():
            ax.annotate(row["uf"], (row["preco_etanol_hidratado"], row["reducao_rs_litro"]),
                        fontsize=7, xytext=(4, 3), textcoords="offset points")

    ax.set_xlabel("Preço do etanol hidratado (R$/L)")
    ax.set_ylabel("Redução estimada de preço da gasolina (R$/L)")
    ax.set_title("Relação entre o preço local do etanol e a redução estimada com a E32",
                 fontsize=12, fontweight="bold")
    ax.legend(title="Região")
    ax.grid(linestyle="--", alpha=0.4)
    fig.tight_layout()

    caminho = os.path.join(DIR_GRAFICOS, "dispersao_etanol_vs_reducao.png")
    fig.savefig(caminho, dpi=150)
    plt.close(fig)
    print(f"Salvo: {caminho}")


if __name__ == "__main__":
    df = pd.read_csv(os.path.join(DIR_DADOS, "resultados_e32.csv"))
    grafico_comparativo_antes_depois(df)
    grafico_ranking_reducao(df)
    grafico_dispersao_etanol_vs_reducao(df)