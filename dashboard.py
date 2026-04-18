import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output, dash_table

# ================= LOAD DATA =================
file_path = r"C:\Users\Kiruthika\Documents\first\innings.csv"
df = pd.read_csv(file_path)

df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

# ================= COLUMN DETECTION =================
def find_col(keys):
    for k in keys:
        for col in df.columns:
            if k in col:
                return col
    return None

runs = find_col(["run"])
batter = find_col(["batter", "batsman"])
bowler = find_col(["bowler"])
over = find_col(["over"])
ball = find_col(["ball"])
wicket = find_col(["wicket"])

# ================= CLEAN DATA =================
df[batter] = df[batter].astype(str).str.lower().str.strip()
df[bowler] = df[bowler].astype(str).str.lower().str.strip()

# ================= PLAYER IMAGES =================
player_images = {
    "virat kohli": "/assets/virat.jpg",
    "phil salt": "/assets/phil.png",
    "devdutt padikkal": "/assets/dev.jpg",
    "rajat patidar": "/assets/pattidhar.jpg",
    "krunal pandya": "/assets/krunal.jpg",
    "jitesh sharma": "/assets/jitesh.jpg",
    "tim david": "/assets/tim.jpg",
    "romario shepherd": "/assets/shepard.jpg",
    "venkatesh iyer": "/assets/venkatesh.jpg",
    "bhuvneshwar kumar": "/assets/buvanesh.jpg",
    "brijesh sharma": "/assets/brijesh.jpg",
    "jofra archer": "/assets/archer.jpg",
    "nandre burger": "/assets/burger.jpg",
    "ravi bishnoi": "/assets/bishnioi.jpg",
    "ravindra jadeja": "/assets/jadeja.jpg",
    "sandeep sharma": "/assets/sandeep.jpg"
}

# ================= IMAGE FUNCTION =================
def player_img(name):
    img = player_images.get(name, "https://via.placeholder.com/40")
    return f'<img src="{img}" width="40" height="40" style="border-radius:50%;margin-right:8px;"> {name}'

# ================= BATTING =================
bat_order = df.groupby(batter).first().reset_index()
bat_order = bat_order.sort_values([over, ball])
bat_order["Position"] = range(1, len(bat_order) + 1)

batting = df.groupby(batter).agg(
    Runs=(runs, "sum"),
    Balls=(ball, "count"),
    Fours=(runs, lambda x: (x == 4).sum()),
    Sixes=(runs, lambda x: (x == 6).sum())
).reset_index()

batting = batting.merge(bat_order[[batter, "Position"]], on=batter)
batting = batting.sort_values("Position")
batting["SR"] = ((batting["Runs"] / batting["Balls"]) * 100).round(2)

batting[batter] = batting[batter].apply(player_img)

# ================= BOWLING =================
if wicket and wicket in df.columns:
    bowling = df.groupby(bowler).agg(
        Runs=(runs, "sum"),
        Balls=(ball, "count"),
        Wickets=(wicket, "sum")
    ).reset_index()
else:
    df["is_wicket"] = df[runs].apply(lambda x: 1 if x == 0 else 0)
    bowling = df.groupby(bowler).agg(
        Runs=(runs, "sum"),
        Balls=(ball, "count"),
        Wickets=("is_wicket", "sum")
    ).reset_index()

bowling["Overs"] = (bowling["Balls"] // 6).astype(str) + "." + (bowling["Balls"] % 6).astype(str)
bowling["Econ"] = (bowling["Runs"] / (bowling["Balls"] / 6)).round(2)

bowling[bowler] = bowling[bowler].apply(player_img)

# ================= RUNS PER OVER =================
runs_over = df.groupby(over)[runs].sum().reset_index()

# ================= APP =================
app = Dash(__name__)

app.layout = html.Div(style={
    'backgroundColor': '#020617',
    'color': 'white',
    'padding': '20px'
}, children=[

    html.H1("🏏 Match Dashboard", style={'textAlign': 'center', 'color': '#38bdf8'}),

    dcc.Tabs([

        # ================= INFO =================
        dcc.Tab(label="Info", children=[
            html.Div(style={
                'backgroundColor': '#0f172a',
                'padding': '30px',
                'borderRadius': '12px',
                'textAlign': 'center'
            }, children=[

                html.Div(style={'display': 'flex', 'justifyContent': 'space-around'}, children=[

                    html.Div([
                        html.Img(src="/assets/rcb.png", height=80),
                        html.H2("RCB"),
                        html.H3(f"{df[runs].sum()}/8"),
                        html.P("Venue: ACA Stadium, Guwahati", style={'color': '#94a3b8'})
                    ]),

                    html.Div([html.H2("VS")]),

                    html.Div([
                        html.Img(src="/assets/rr.png", height=80),
                        html.H2("RR"),
                        html.H3("Yet to Bat")
                    ])
                ])
            ])
        ]),

        # ================= SCORECARD =================
        dcc.Tab(label="Scorecard", children=[

            html.H2("Batting"),

            

            dash_table.DataTable(
                id="bat_table",
                data=batting.to_dict('records'),
                columns=[
                    {"name": "Pos", "id": "Position"},
                    {"name": "Player", "id": batter, "presentation": "markdown"},
                    {"name": "R", "id": "Runs"},
                    {"name": "B", "id": "Balls"},
                    {"name": "4s", "id": "Fours"},
                    {"name": "6s", "id": "Sixes"},
                    {"name": "SR", "id": "SR"}
                ],
                markdown_options={"html": True},
                style_cell={
                    'backgroundColor': '#0f172a',
                    'color': 'white',
                    'textAlign': 'center'
                },
                style_header={
                    'backgroundColor': '#020617',
                    'color': '#38bdf8'
                }
            ),

            html.H2("Bowling"),

            dash_table.DataTable(
                data=bowling.to_dict('records'),
                columns=[
                    {"name": "Bowler", "id": bowler, "presentation": "markdown"},
                    {"name": "O", "id": "Overs"},
                    {"name": "R", "id": "Runs"},
                    {"name": "W", "id": "Wickets"},
                    {"name": "Econ", "id": "Econ"}
                ],
                markdown_options={"html": True},
                style_cell={
                    'backgroundColor': '#0f172a',
                    'color': 'white',
                    'textAlign': 'center'
                },
                style_header={
                    'backgroundColor': '#020617',
                    'color': '#38bdf8'
                }
            )
        ]),

        # ================= TOP SCORERS =================
        dcc.Tab(label="Top Scorers", children=[

            html.H2("Top Scorers"),

            dash_table.DataTable(
                data=batting.sort_values("Runs", ascending=False).to_dict('records'),
                columns=[
                    {"name": "Pos", "id": "Position"},
                    {"name": "Player", "id": batter, "presentation": "markdown"},
                    {"name": "R", "id": "Runs"},
                    {"name": "B", "id": "Balls"},
                    {"name": "4s", "id": "Fours"},
                    {"name": "6s", "id": "Sixes"},
                    {"name": "SR", "id": "SR"}
                ],
                markdown_options={"html": True},
                style_cell={
                    'backgroundColor': '#0f172a',
                    'color': 'white',
                    'textAlign': 'center'
                },
                style_header={
                    'backgroundColor': '#020617',
                    'color': '#38bdf8'
                }
            )
        ]),

        # ================= GRAPHS =================
        dcc.Tab(label="Graphs", children=[

            html.Div([
                dcc.Dropdown(
                    id='over_dd',
                    options=[{'label': i, 'value': i} for i in sorted(df[over].unique())],
                    placeholder="Select Over",
                    style={'width': '45%', 'display': 'inline-block'}
                ),

                dcc.Dropdown(
                    id='ball_dd',
                    placeholder="Select Ball",
                    style={'width': '45%', 'display': 'inline-block', 'marginLeft': '5%'}
                )
            ]),

            dcc.Graph(id='runs_graph'),
            html.Div(id='ball_info')
        ]),

        # ================= COMMENTARY =================
        dcc.Tab(label="Commentary", children=[

            html.H2("Ball-by-Ball Commentary"),

            html.Div([
                html.Div([
                    html.P(f"{r[over]}.{r[ball]}"),
                    html.P(f"{r[bowler]} to {r[batter]}"),
                    html.P(f"Runs: {r[runs]}")
                ], style={
                    'backgroundColor': '#0f172a',
                    'padding': '10px',
                    'marginBottom': '8px',
                    'borderRadius': '8px'
                })
                for _, r in df.sort_values([over, ball]).iterrows()
            ])
        ])
    ])
])

# ================= CALLBACKS =================


@app.callback(Output('ball_dd', 'options'), Input('over_dd', 'value'))
def update_ball(o):
    if o is None:
        return []
    return [{'label': i, 'value': i} for i in df[df[over] == o][ball].unique()]

@app.callback(Output('runs_graph', 'figure'), Input('over_dd', 'value'))
def graph(o):
    fig = px.bar(runs_over, x=over, y=runs)
    fig.update_layout(plot_bgcolor='#020617', paper_bgcolor='#020617', font_color='white')
    return fig

@app.callback(Output('ball_info', 'children'),
              Input('over_dd', 'value'),
              Input('ball_dd', 'value'))
def info(o, b):
    if o is None:
        return ""
    d = df[df[over] == o]
    if b:
        d = d[d[ball] == b]
        return f"{o}.{b} → {d[runs].sum()} runs"
    return f"Over {o} → {d[runs].sum()} runs"

# ================= RUN =================
if __name__ == '__main__':
    app.run(debug=True)