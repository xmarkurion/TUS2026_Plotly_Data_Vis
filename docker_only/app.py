# Import the main libraries used in this dashboard.
import pandas as pd
import numpy as np
import dash
from dash import dcc, html
import dash_bootstrap_components as dbc
from dash.dependencies import Input, Output
import plotly.express as px
import plotly.graph_objects as go

# 1. Load and prepare data
# Read the CSV file into a pandas DataFrame.
data = pd.read_csv("cleaned_data.csv").copy()

# Make sure Year is stored as a number.
data["Year"] = pd.to_numeric(data["Year"], errors="coerce").astype("Int64")

# Make sure Value is also stored as a number.
data["Value"] = pd.to_numeric(data["Value"], errors="coerce")

# Remove rows where Year or Value could not be read properly.
data = data.dropna(subset=["Year", "Value"])

# Store the selected development topics and a short explanation for each one.
TOPIC_METADATA = {
    "GDP per capita (current US$)": {
        "label": "Economic progress — GDP per capita",
        "why": "Tracks income growth and broad economic capacity."
    },
    "Access to electricity (% of population)": {
        "label": "Infrastructure — Access to electricity",
        "why": "Electricity supports households, business activity, health care, and learning."
    },
    "Individuals using the Internet (% of population)": {
        "label": "Digital inclusion — Internet use",
        "why": "Digital access matters for jobs, services, communication, and innovation."
    },
    "Life expectancy at birth, total (years)": {
        "label": "Health outcomes — Life expectancy",
        "why": "Summarizes progress in survival, health systems, and living conditions."
    },
    "School enrollment, secondary (% gross)": {
        "label": "Human capital — Secondary school enrollment",
        "why": "A practical signal of education access and future workforce readiness."
    },
    "People using at least basic sanitation services (% of population)": {
        "label": "Basic services — Sanitation access",
        "why": "Sanitation is essential for health, dignity, and everyday quality of life."
    }
}

# Take the topic names from the dictionary above.
SELECTED_INDICATORS = list(TOPIC_METADATA.keys())

# Keep only indicators that actually exist in the dataset.
available_indicators = [ind for ind in SELECTED_INDICATORS if ind in data["Series Name"].unique()]

# Stop the app early if none of the chosen indicators are found.
if not available_indicators:
    raise ValueError("None of the selected indicators found in the dataset.")

# Find the year range available in the data.
min_year = int(data["Year"].min())
max_year = int(data["Year"].max())

# Set default values used when the dashboard first opens.
default_main_indicator = "GDP per capita (current US$)" if "GDP per capita (current US$)" in available_indicators else available_indicators[0]
default_radar_indicators = available_indicators[:]
comparison_countries = ["Bangladesh", "India", "Myanmar"]

# 2. Create dashboard app

# Create the Dash app and apply a ready-made visual theme.
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.PULSE])
server = app.server

# Build the bullet list that explains why each topic was selected.
topic_items = []
for indicator in available_indicators:
    topic_items.append(
        html.Li([
            html.Strong(TOPIC_METADATA[indicator]["label"] + ": "),
            html.Span(TOPIC_METADATA[indicator]["why"])
        ])
    )

# Define the full page layout of the dashboard.
app.layout = dbc.Container([
    dbc.Row([
        dbc.Col([
            # Main dashboard title and short description.
            html.H2("Bangladesh Development Dashboard", className="text-center mt-4 mb-2"),
            html.P(
                "Development topics for Bangladesh's & neighboring countries progress."
                "Done by a00300334",
                className="text-center text-muted mb-4"
            ),
        ], width=12)
    ]),

    dbc.Row([
        dbc.Col([
            # Card showing why the chosen topics matter.
            dbc.Card([
                dbc.CardHeader("Why these topics were selected"),
                dbc.CardBody([
                    html.Ul(topic_items, style={"marginBottom": "0"})
                ])
            ], className="mb-4")
        ], width=12)
    ]),

    dbc.Row([
        dbc.Col([
            # Controls card for dropdowns and the year slider.
            dbc.Card([
                dbc.CardHeader("Dashboard controls"),
                dbc.CardBody([
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Main indicator for map and Bangladesh time pattern"),
                            dcc.Dropdown(
                                id="main-indicator-dropdown",
                                options=[
                                    {"label": TOPIC_METADATA[ind]["label"], "value": ind}
                                    for ind in available_indicators
                                ],
                                value=default_main_indicator,
                                clearable=False,
                                style={"color": "black"}
                            )
                        ], md=6),
                        dbc.Col([
                            dbc.Label("Indicators for Bangladesh-India-Myanmar - Radar comparison"),
                            dcc.Dropdown(
                                id="radar-indicators-dropdown",
                                options=[
                                    {"label": TOPIC_METADATA[ind]["label"], "value": ind}
                                    for ind in available_indicators
                                ],
                                value=default_radar_indicators,
                                multi=True,
                                style={"color": "black"}
                            )
                        ], md=6),
                    ], className="g-3"),
                    html.Br(),
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Year"),
                            dcc.Slider(
                                id="year-slider",
                                min=min_year,
                                max=max_year,
                                step=1,
                                value=max_year,
                                # Labels every 4 years to keep the slider cleaner.
                                marks={str(year): str(year) for year in range(min_year, max_year + 1, 4)},
                                tooltip={
                                    "placement": "bottom",
                                    "always_visible": True,
                                    "style": {"color": "black"},
                                    "allow_direct_input": True
                                }
                            )
                        ], width=12)
                    ])
                ])
            ], className="mb-4")
        ], width=12)
    ]),

    # Each graph is placed in its own row so the dashboard reads from top to bottom.
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("1) Regional context map"),
                dbc.CardBody([
                    dcc.Graph(id="geo-map", style={"height": "650px"})
                ])
            ], className="mb-4")
        ], width=12)
    ]),

    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("2) Bangladesh vs India vs Myanmar radar comparison"),
                dbc.CardBody([
                    dcc.Graph(id="radar-plot", style={"height": "650px"})
                ])
            ], className="mb-4")
        ], width=12)
    ]),

    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("3) Bangladesh time-based development pattern"),
                dbc.CardBody([
                    dcc.Graph(id="spiral-graph", style={"height": "700px"})
                ])
            ], className="mb-4")
        ], width=12)
    ]),
], fluid=True, style={"maxWidth": "1400px", "paddingBottom": "24px"})

# 3. Callbacks
# Updates the map whenever the selected indicator or year changes.
@app.callback(
    Output("geo-map", "figure"),
    [Input("main-indicator-dropdown", "value"),
     Input("year-slider", "value")]
)
def update_map(indicator, year):
    # Keep only rows for the chosen year and indicator.
    df_filtered = data[
        (data["Year"] == year) &
        (data["Series Name"] == indicator)
    ].copy()

    # Create the map figure.
    fig = px.choropleth(
        df_filtered,
        locations="Country Code",
        color="Value",
        hover_name="Country Name",
        color_continuous_scale=px.colors.sequential.Plasma,
        title=f"{indicator} ({year})"
    )

    # Focus the map on Asia.
    fig.update_geos(
        scope="asia",
        fitbounds="locations",
        visible=True,
        showcountries=True
    )

    # Clean up spacing and background style.
    fig.update_layout(
        margin={"r": 0, "t": 50, "l": 0, "b": 0},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="black")
    )
    return fig


# Radar chart update when topics or year changes.
@app.callback(
    Output("radar-plot", "figure"),
    [Input("radar-indicators-dropdown", "value"),
     Input("year-slider", "value")]
)
def update_radar(selected_indicators, year):
    # Use a few default indicators if the user clears the selection.
    if not selected_indicators:
        selected_indicators = available_indicators[:3]

    # Keep only the needed rows for the chosen year, indicators, and countries.
    df_yr = data[
        (data["Year"] == year) &
        (data["Series Name"].isin(selected_indicators)) &
        (data["Country Name"].isin(comparison_countries))
    ].copy()

    # Return a simple empty figure if no data is available.
    if df_yr.empty:
        fig = go.Figure()
        fig.update_layout(title="No data available for the selected year and indicators.")
        return fig

    # Scale each indicator so countries can be compared on the same radar chart.
    df_yr["Scaled_Value"] = np.nan
    for ind in selected_indicators:
        mask = df_yr["Series Name"] == ind
        max_val = df_yr.loc[mask, "Value"].max()
        if pd.notna(max_val) and max_val > 0:
            df_yr.loc[mask, "Scaled_Value"] = df_yr.loc[mask, "Value"] / max_val
        else:
            df_yr.loc[mask, "Scaled_Value"] = 0

    # Keep the radar chart categories in the same order as the dropdown selection.
    ordered_theta = selected_indicators

    # Set a fixed color for each country.
    color_map = {
        "Bangladesh": "#00B894",
        "India": "#6C5CE7",
        "Myanmar": "#E17055"
    }

    fig = go.Figure()

    # Add one radar shape per country.
    for country in comparison_countries:
        d_c = df_yr[df_yr["Country Name"] == country].copy()
        d_c = d_c.set_index("Series Name").reindex(ordered_theta).reset_index()
        d_c["Scaled_Value"] = d_c["Scaled_Value"].fillna(0)

        fig.add_trace(go.Scatterpolar(
            r=d_c["Scaled_Value"].tolist() + [d_c["Scaled_Value"].tolist()[0]],
            theta=ordered_theta + [ordered_theta[0]],
            fill="toself",
            name=country,
            line=dict(color=color_map.get(country)),
            hovertemplate="%{theta}<br>Scaled score: %{r:.2f}<extra>" + country + "</extra>"
        ))

    # Final styling for the radar chart.
    fig.update_layout(
        title=f"Normalized comparison across selected development topics ({year})",
        polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="black"),
        showlegend=True
    )
    return fig


# Upadtes Bangladesh chart when the main indicator changes.
@app.callback(
    Output("spiral-graph", "figure"),
    [Input("main-indicator-dropdown", "value")]
)
def update_spiral(indicator):
    # Keep only Bangladesh rows for the selected indicator.
    d_b = data[
        (data["Country Name"] == "Bangladesh") &
        (data["Series Name"] == indicator)
    ].copy()

    # Sort by year so the line is drawn in the correct order.
    d_b = d_b.sort_values("Year")

    # Convert year progression into angles for the polar chart.
    d_b["Angle"] = (d_b["Year"] - d_b["Year"].min()) * 36

    # Create the polar line chart.
    fig = go.Figure(go.Scatterpolar(
        r=d_b["Value"],
        theta=d_b["Angle"],
        mode="lines+markers+text",
        text=d_b["Year"].astype(str),
        textposition="top center",
        name="Bangladesh",
        line=dict(color="#299952", width=3),
        marker=dict(size=7),
        hovertemplate="Year: %{text}<br>Value: %{r:,.2f}<extra>Bangladesh</extra>"
    ))

    # Final styling for the trend chart.
    fig.update_layout(
        title=f"Bangladesh trend over time: {indicator}",
        polar=dict(
            angularaxis=dict(showticklabels=False, ticks=""),
            radialaxis=dict(visible=True, title="Indicator value")
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="black")
    )
    return fig

# 4. Run app
if __name__ == "__main__":
    app.run_server(host="0.0.0.0", port=8050, debug=False)
