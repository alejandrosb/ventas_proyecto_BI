import pandas as pd
from dash import Dash, dcc, html, Input, Output
import plotly.express as px

ventas = pd.read_csv("ventas.csv", parse_dates=["fecha"])
ventas["total_ventas"] = ventas["cantidad"] * ventas["precio"]

app = Dash(__name__)

regiones = ventas["region"].unique()
productos = ventas["producto"].unique()
fechamin = ventas["fecha"].min()
formatofechamin = fechamin.strftime("%Y-%m-%d")
fechamax = ventas["fecha"].max()
formatofechamax = fechamax.strftime("%Y-%m-%d")

app.layout = html.Div([
    html.H1("Dashboard de Ventas", style={"textAlign": "center"}),
    html.H3("Ventas desde " + str(formatofechamin) + " al " + str(formatofechamax), style={"textAlign": "center"}),
 
    html.Div([
        html.Div([
            html.Label("Selecciona Región:"),
            dcc.Dropdown(
                id="region_filtro",
                options=[{"label": r, "value": r} for r in regiones],
                value=regiones[0],
                clearable=False
            )
        ], style={"width": "32%", "display": "inline-block"}),

        html.Div([
            html.Label("Selecciona Producto:"),
            dcc.Dropdown(
                id="producto_filtro",
                options=[{"label": p, "value": p} for p in productos],
                value=productos[0],
                clearable=False
            )
        ], style={"width": "32%", "display": "inline-block", "marginLeft": "2%"})
    ], style={"marginBottom": "40px","display": "flex", "align-items": "center", "justify-content": "center", "width": "100%"}),


    html.Div(id="kpi_tarjetas", style={
        "display": "flex",
        "justifyContent": "space-around",
        "marginBottom": "30px"
    }),


    dcc.Graph(id="ventas_tiempo"),
    dcc.Graph(id="region_ventas")
])

@app.callback(
    [Output("kpi_tarjetas", "children"),
     Output("ventas_tiempo", "figure"),
     Output("region_ventas", "figure")],
    [Input("region_filtro", "value"),
     Input("producto_filtro", "value")]
)
def update_dashboard(seleccion_region, seleccion_producto):
    filtrado = ventas[
        (ventas["region"] == seleccion_region) &
        (ventas["producto"] == seleccion_producto)
       
    ]

    total_ventas = filtrado["total_ventas"].sum()
    total_unidades = filtrado["cantidad"].sum()
    precio_promedio = filtrado["precio"].mean()
    cantidad_ventas = len(filtrado)

    kpis = [
        html.Div([
            html.H4("💰 Ventas Totales"),
            html.H2(f"${total_ventas:,.2f}")
        ], style={"textAlign": "center", "padding": "10px", "background": "#e3f2fd", "borderRadius": "10px", "width": "22%"}),

        html.Div([
            html.H4("📦 Unidades Vendidas"),
            html.H2(f"{total_unidades:,}")
        ], style={"textAlign": "center", "padding": "10px", "background": "#e3f2fd", "borderRadius": "10px", "width": "22%"}),

        html.Div([
            html.H4("🏷️ Precio Promedio"),
            html.H2(f"${precio_promedio:,.2f}")
        ], style={"textAlign": "center", "padding": "10px", "background": "#e3f2fd", "borderRadius": "10px", "width": "22%"}),

        html.Div([
            html.H4("🧾 Transacciones"),
            html.H2(f"{cantidad_ventas}")
        ], style={"textAlign": "center", "padding": "10px", "background": "#e3f2fd", "borderRadius": "10px", "width": "22%"})
    ]

    ventas_ordenado = filtrado.sort_values(by='fecha')

    fig_tiempo = px.line(ventas_ordenado, x="fecha", y="total_ventas", title=f"Ventas en el tiempo - {seleccion_producto} ({seleccion_region})")
    fig_tiempo.update_layout(
        xaxis_title="Fecha",
        yaxis_title="Ventas"
    )

    region_agrupado = ventas.groupby("region", as_index=False)["total_ventas"].sum()
    fig_region = px.pie(region_agrupado, names="region", values="total_ventas",
                     title="Distribución de ventas por región")

    return kpis, fig_tiempo, fig_region

if __name__ == "__main__":
    app.run_server(debug=True)
