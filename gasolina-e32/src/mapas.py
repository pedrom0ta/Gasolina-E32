import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors

DIR_DADOS = os.path.join(os.path.dirname(__file__), "..", "dados")
DIR_MAPAS = os.path.join(os.path.dirname(__file__), "..", "mapas")

COORDENADAS_CAPITAIS = {
    "AC": (-9.97, -67.81), "AL": (-9.65, -35.71), "AP": (0.03, -51.07),
    "AM": (-3.10, -60.02), "BA": (-12.97, -38.51), "CE": (-3.72, -38.54),
    "DF": (-15.78, -47.93), "ES": (-20.32, -40.34), "GO": (-16.68, -49.25),
    "MA": (-2.53, -44.30), "MT": (-15.60, -56.10), "MS": (-20.44, -54.65),
    "MG": (-19.92, -43.94), "PA": (-1.46, -48.50), "PB": (-7.12, -34.86),
    "PR": (-25.43, -49.27), "PE": (-8.05, -34.90), "PI": (-5.09, -42.80),
    "RJ": (-22.91, -43.17), "RN": (-5.79, -35.21), "RS": (-30.03, -51.23),
    "RO": (-8.76, -63.90), "RR": (2.82, -60.67), "SC": (-27.60, -48.55),
    "SP": (-23.55, -46.63), "SE": (-10.91, -37.07), "TO": (-10.25, -48.32),
}


def gerar_mapa_geopandas(caminho_geojson: str | None = None):
    import geopandas as gpd
    import urllib.request

    df = pd.read_csv(os.path.join(DIR_DADOS, "resultados_e32.csv"))

    if caminho_geojson is None:
        url = (
            "https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR"
            "?formato=application/vnd.geo+json&intrarregiao=UF"
        )
        caminho_geojson = os.path.join(DIR_DADOS, "malha_uf_ibge.geojson")
        if not os.path.exists(caminho_geojson):
            print(f"Baixando malha de UFs do IBGE: {url}")
            urllib.request.urlretrieve(url, caminho_geojson)

    gdf = gpd.read_file(caminho_geojson)
    gdf = gdf.merge(df, left_on="codarea", right_on="codigo_ibge", how="left")

    fig, ax = plt.subplots(figsize=(10, 10))
    gdf.plot(
        column="reducao_rs_litro", cmap="RdYlGn", legend=True,
        edgecolor="black", linewidth=0.3, ax=ax,
        legend_kwds={"label": "Redução estimada (R$/L)", "shrink": 0.6},
    )
    ax.set_title("Redução estimada do preço da gasolina por estado — E30 → E32")
    ax.set_axis_off()

    caminho_saida = os.path.join(DIR_MAPAS, "mapa_reducao_geopandas.png")
    fig.savefig(caminho_saida, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"Salvo: {caminho_saida}")


def gerar_mapa_bolhas_fallback():
    df = pd.read_csv(os.path.join(DIR_DADOS, "resultados_e32.csv"))
    df["lat"] = df["uf"].map(lambda u: COORDENADAS_CAPITAIS[u][0])
    df["lon"] = df["uf"].map(lambda u: COORDENADAS_CAPITAIS[u][1])

    fig, ax = plt.subplots(figsize=(9, 10))

    norm = mcolors.Normalize(vmin=df["reducao_rs_litro"].min(), vmax=df["reducao_rs_litro"].max())
    cmap = plt.get_cmap("RdYlGn")

    tamanhos = 300 + 4000 * (df["reducao_rs_litro"] - df["reducao_rs_litro"].min()) / (
        df["reducao_rs_litro"].max() - df["reducao_rs_litro"].min() + 1e-9
    )

    sc = ax.scatter(
        df["lon"], df["lat"], s=tamanhos, c=df["reducao_rs_litro"],
        cmap=cmap, norm=norm, edgecolor="black", linewidth=0.5, alpha=0.85,
    )

    for _, row in df.iterrows():
        ax.annotate(
            f"{row['uf']}\nR$ {row['reducao_rs_litro']:.3f}",
            (row["lon"], row["lat"]), fontsize=7, ha="center", va="center",
            fontweight="bold",
        )

    cbar = fig.colorbar(sc, ax=ax, shrink=0.6)
    cbar.set_label("Redução estimada (R$/L)")

    ax.set_title(
        "Mapa do Brasil — Redução estimada do preço da gasolina por estado (E30 → E32)",
        fontsize=11, fontweight="bold",
    )
    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")
    ax.set_aspect("equal")
    ax.grid(linestyle="--", alpha=0.3)
    fig.tight_layout()

    caminho_saida = os.path.join(DIR_MAPAS, "mapa_reducao_bolhas.png")
    fig.savefig(caminho_saida, dpi=150)
    plt.close(fig)
    print(f"Salvo: {caminho_saida}")


if __name__ == "__main__":
    try:
        gerar_mapa_geopandas()
    except Exception as e:
        print(f"[mapas] GeoPandas/shapefile indisponível neste ambiente ({e}).")
        gerar_mapa_bolhas_fallback()