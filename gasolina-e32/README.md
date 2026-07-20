# Gasolina E32 — Impacto do Aumento da Mistura de Etanol no Preço por Estado

Projeto de Análise de Dados em Python que estima o impacto do aumento da mistura
obrigatória de etanol anidro na gasolina, de **30% (E30) para 32% (E32)**, sobre o
preço do litro da gasolina em cada estado do Brasil.

> **Aviso importante:** todos os valores apresentados são **estimativas**,
> construídas a partir de preços médios de referência da ANP (gasolina comum e
> etanol hidratado) e da mudança de mistura anunciada pelo Governo Federal.
> O Governo estimou uma **redução média nacional de ~R$ 0,03/L**; este projeto
> calcula uma estimativa própria, específica por estado, considerando os preços
> locais de gasolina e etanol, a carga tributária embutida e a logística —
> por isso os números podem (e devem) diferir do valor oficial médio.
> **Isto não é uma previsão oficial de preços.**

---

## Objetivo

Estimar quanto poderá custar o litro da gasolina E32 em cada estado, comparando
com o preço atual (E30) e calculando a redução (ou eventual aumento) esperado
por unidade federativa (UF).

## O que o projeto calcula, por estado

| Métrica | Descrição |
|---|---|
| `preco_gasolina_c_atual` | Preço médio atual da gasolina C (E30) |
| `preco_etanol_hidratado` | Preço médio do etanol hidratado |
| `preco_gasolina_pura_estimado` | Preço implícito da parcela de gasolina pura (P_A) |
| `preco_gasolina_e32_estimado` | Preço estimado da gasolina após a mudança para E32 |
| `reducao_rs_litro` | Redução estimada em R$/L (`atual - E32`) |
| `reducao_percentual` | Redução estimada em % sobre o preço atual |

## Metodologia

A gasolina vendida nos postos ("Gasolina C") é uma mistura linear de:

- **Gasolina A** — o derivado de petróleo puro (sem mistura);
- **Etanol anidro** — adicionado por obrigação legal.

Formalmente, para uma fração de mistura `x`:

```
P_C(x) = (1 - x) * P_A + x * P_E
```

Onde `P_C` é o preço da gasolina C, `P_A` o preço implícito da gasolina pura, e
`P_E` o preço do etanol anidro. Como a ANP não publica o preço do etanol
**anidro** (apenas do **hidratado**, vendido ao consumidor final), usamos o
preço do hidratado como *proxy* do custo do anidro, via um fator de ajuste
configurável (`FATOR_ANIDRO`, padrão = 1.0).

**Passo a passo do cálculo** (implementado em `src/metodologia_calculo.py`):

1. A partir do preço atual (mistura de 30%), isola-se o preço implícito da
   gasolina pura:
   ```
   P_A = [ P_C(30%) - 0.30 * P_E ] / 0.70
   ```
2. Projeta-se o novo preço da gasolina C com 32% de etanol:
   ```
   P_C(32%) = 0.68 * P_A + 0.32 * P_E
   ```
3. A redução estimada é:
   ```
   Δ = P_C(30%) - P_C(32%) = 0.02 * (P_A - P_E)
   ```

**Por que o impacto varia entre estados?** Porque `P_A` e `P_E` variam
localmente devido a:
- **Preço do etanol** — estados produtores/próximos (SP, MT, PR, GO, MG) têm
  etanol mais barato; estados do Norte/Nordeste, mais distantes das usinas,
  pagam mais caro;
- **ICMS estadual** — alíquota varia de estado para estado e incide sobre o
  preço final;
- **Logística/frete** — distância até refinarias e terminais de distribuição.

Quando o etanol é mais barato que a gasolina pura implícita (`P_E < P_A`), o
aumento da mistura **reduz** o preço final. Quando o etanol é relativamente
caro (`P_E > P_A`), o efeito pode ser neutro ou até de **leve aumento** — daí a
importância de calcular estado a estado, em vez de aplicar um número nacional
único.

## Fontes de dados

- **ANP — Levantamento de Preços de Combustíveis** (pesquisa semanal de
  revenda): preço médio da gasolina comum e do etanol hidratado por estado.
  https://www.gov.br/anp/pt-br/assuntos/precos-e-defesa-da-concorrencia/precos/levantamento-de-precos-de-combustiveis-ultimas-semanas-pesquisadas
- **Base dos Dados** (espelho aberto da série ANP):
  https://basedosdados.org/dataset/6ea3e28a-42be-401a-a066-ad87ca931e69
- **Malha geográfica das UFs (IBGE)**, para os mapas coropléticos:
  https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR

O arquivo `dados/precos_referencia_anp.csv` traz uma base de referência
estadual (27 UFs), construída a partir dos valores médios divulgados pela
ANP/imprensa especializada na semana de 28/06 a 04/07/2026 (gasolina nacional:
R$ 6,610/L; etanol nacional: R$ 4,08/L). Em ambientes com acesso à internet,
`src/coleta_dados.py` tenta primeiro baixar os dados diretamente da ANP e só
usa essa base local como *fallback*.

## Estrutura do projeto

```
gasolina-e32/
│
├── dados/
│   ├── precos_referencia_anp.csv   # base de referência por estado (input)
│   ├── resultados_e32.csv          # saída: métricas completas por estado
│   └── ranking_e32.csv             # saída: ranking ordenado por redução
│
├── notebooks/
│   └── analise_e32.ipynb           # notebook exploratório passo a passo
│
├── src/
│   ├── coleta_dados.py             # Etapa 1 — coleta (ANP + fallback local)
│   ├── metodologia_calculo.py      # Etapa 2 — metodologia e fórmulas
│   ├── analise_resultados.py       # Etapa 3 — consolida e salva resultados
│   ├── graficos.py                 # Etapa 4 — gráficos estáticos (matplotlib)
│   └── mapas.py                    # Etapa 5 — mapas (GeoPandas + fallback)
│
├── dashboard/
│   ├── gerar_dashboard.py          # gera dashboard com a biblioteca plotly
│   ├── dashboard.html              # dashboard interativo pronto (Plotly.js)
│   └── dados_dashboard.json        # dados usados pelo dashboard.html
│
├── mapas/
│   └── mapa_reducao_bolhas.png     # mapa gerado (fallback sem shapefile)
│
├── graficos/
│   ├── comparativo_antes_depois.png
│   ├── ranking_reducao.png
│   └── dispersao_etanol_vs_reducao.png
│
├── requirements.txt
└── README.md
```

## Como executar

```bash
pip install -r requirements.txt

cd src
python coleta_dados.py          # testa a coleta de dados
python analise_resultados.py    # roda o pipeline e gera dados/resultados_e32.csv
python graficos.py              # gera os gráficos em graficos/
python mapas.py                 # gera o mapa em mapas/ (usa GeoPandas se disponível)

cd ../dashboard
python gerar_dashboard.py       # gera dashboard.html via biblioteca plotly (requer internet p/ geojson)
```

Também é possível abrir `dashboard/dashboard.html` diretamente no navegador —
ele já contém os dados calculados embutidos e usa o Plotly.js via CDN, apenas
buscando o contorno dos estados brasileiros no carregamento da página.

## Sobre os mapas

O script `src/mapas.py` traz duas implementações:

1. `gerar_mapa_geopandas()` — a implementação de referência, usando
   **GeoPandas** com a malha de UFs do IBGE (requer internet/shapefile local).
2. `gerar_mapa_bolhas_fallback()` — um mapa alternativo, feito somente com
   Matplotlib, plotando um círculo na coordenada aproximada da capital de cada
   estado, colorido e dimensionado pela redução estimada. É acionado
   automaticamente quando o GeoPandas ou o shapefile não estão disponíveis no
   ambiente de execução.

O `dashboard.html` inclui ainda um **mapa coroplético interativo** em
Plotly.js, que busca o geojson das UFs diretamente no navegador do usuário.

## Principais resultados

Com os preços de referência inclusos neste repositório, o modelo estima:

- Redução média nacional: calculada dinamicamente em `resumo_nacional()`
  (ver saída de `python src/analise_resultados.py`);
- Estados do Norte/Centro-Oeste (mais distantes das refinarias, mas com
  etanol competitivo em alguns casos, como Mato Grosso) tendem a concentrar
  as maiores reduções estimadas em R$/L;
- Estados do Sul, com etanol relativamente mais caro frente à gasolina local
  (ex: Rio Grande do Sul), tendem a apresentar as menores reduções.

Rode `python src/analise_resultados.py` para ver o resumo atualizado e o
ranking completo no seu ambiente.

## Limitações do projeto

- Os preços de referência inclusos são **médias estaduais de um único
  período** (semana de 28/06–04/07/2026), não uma série histórica completa;
  para análises contínuas, substitua pelos dados semanais oficiais da ANP.
- O preço do **etanol anidro** (usado na mistura) é aproximado pelo preço do
  **etanol hidratado** (vendido ao consumidor), via um fator de ajuste
  configurável — isso é uma simplificação metodológica, documentada no
  código (`src/metodologia_calculo.py`).
- O modelo assume repasse linear e integral da diferença de custo ao preço
  final, sem considerar margens de revenda, tempo de resposta do mercado ou
  possíveis ajustes tributários que os estados podem fazer em reação à
  mudança federal.
- Este projeto tem finalidade **analítica e educacional**. Não deve ser usado
  como fonte única para decisões financeiras.
