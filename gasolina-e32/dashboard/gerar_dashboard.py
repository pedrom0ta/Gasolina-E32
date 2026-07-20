import os
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

DIR_DADOS = os.path.join(os.path.dirname(__file__), "..", "dados")
DIR_SAIDA = os.path.dirname(__file__)

GEOJSON_URL = (
    "https://raw.githubusercontent.com/codeforamerica/click_that_hood/"
    "master/public/data/brazil-states.geojson"
)


def montar_dashboard():
    df = pd.read_csv(os.path.join(DIR_DADOS, "resultados_e32.csv"))

    mapa = px.choropleth(
        df, geojson=GEOJSON_URL, locations="estado", featureidkey="properties.name",
        color="reducao_rs_litro", color_continuous_scale="RdYlGn",
        hover_data=["preco_gasolina_c_atual", "preco_gasolina_e32_estimado", "reducao_percentual"],
        labels={"reducao_rs_litro": "Redução (R$/L)"},
        title="Redução estimada do preço da gasolina por estado (E30 → E32)",
    )
    mapa.update_geos(fitbounds="locations", visible=False)

    df_rank = df.sort_values("reducao_rs_litro", ascending=True)
    ranking = go.Figure(go.Bar(
        x=df_rank["reducao_rs_litro"], y=df_rank["estado"], orientation="h",
        marker_color=df_rank["reducao_rs_litro"], marker_colorscale="RdYlGn",
    ))
    ranking.update_layout(title="Ranking de redução estimada por estado (R$/L)")

    antes_depois = go.Figure()
    antes_depois.add_trace(go.Bar(name="Gasolina atual (E30)", x=df["uf"], y=df["preco_gasolina_c_atual"]))
    antes_depois.add_trace(go.Bar(name="Gasolina E32 (estimado)", x=df["uf"], y=df["preco_gasolina_e32_estimado"]))
    antes_depois.update_layout(barmode="group", title="Preço da gasolina: antes x depois, por estado")

    dispersao = px.scatter(
        df, x="preco_etanol_hidratado", y="reducao_rs_litro", color="regiao",
        hover_name="estado", title="Preço do etanol x redução estimada",
    )

    mapa.write_html(os.path.join(DIR_SAIDA, "dashboard.html"), include_plotlyjs="cdn")
    ranking.write_html(os.path.join(DIR_SAIDA, "ranking.html"), include_plotlyjs="cdn")
    antes_depois.write_html(os.path.join(DIR_SAIDA, "antes_depois.html"), include_plotlyjs="cdn")
    dispersao.write_html(os.path.join(DIR_SAIDA, "dispersao.html"), include_plotlyjs="cdn")

    print("Dashboard(s) gerado(s) em dashboard/*.html")


if __name__ == "__main__":
    montar_dashboard()