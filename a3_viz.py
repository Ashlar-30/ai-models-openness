import numpy as np
import pandas as pd
import altair as alt

full=pd.read_csv("data/notable_ai_models_2026-11-08.csv")
full=full[["Model", "Organization", "Publication date", "Model accessibility", "Domain", "Training compute (FLOP)", "Parameters"]]
full["Publication date"] = pd.to_datetime(full["Publication date"])
full["Year"]= full["Publication date"].dt.year

models=full[full["Year"] >= 2010].copy()
old_count= len(full) - len(models)

print("all models:", len(full))
print("models from 2010 on:", len(models))
print("older models left out:", old_count)

access_lvl = ["Open weights", "API access", "Hosted or limited", "Unreleased", "Unknown"]
access_clrs = ["#2E9E44", "#F1B6DA", "#DE77AE", "#C51B7D", "#A6A6A6"]
d_order = ["Language", "Vision", "Multimodal", "Biology", "Games", "Other"]
d_shapes = ["circle", "square", "diamond", "triangle-up", "cross", "triangle-down"]

openness = []
for val in models["Model accessibility"]:
    if pd.isna(val):
        openness.append("Unknown")
    elif val.startswith("Open weights"):
        openness.append("Open weights")
    elif val=="API access":
        openness.append("API access")
    elif val=="Hosted access (no API)" or val == "Limited access":
        openness.append("Hosted or limited")
    elif val=="Unreleased":
        openness.append("Unreleased")
    else:
        openness.append("Unknown")
models["Openness"]=openness

open_rank = []
for value in models["Openness"]:
    open_rank.append(access_lvl.index(value))
models["Openness rank"]=open_rank

main_d=["Language", "Vision", "Biology", "Games"]
domain_grp=[]
for value in models["Domain"]:
    if pd.isna(value):
        domain_grp.append("Other")
    elif "Multimodal" in value:
        domain_grp.append("Multimodal")
    else:
        first=value.split(",")[0]
        if first in main_d:
            domain_grp.append(first)
        else:
            domain_grp.append("Other")
models["Domain group"]=domain_grp

cpy_map={
    "Google": "Google",
    "Google Brain": "Google",
    "Google Research": "Google",
    "Google Cloud": "Google",
    "Google DeepMind": "Google",
    "DeepMind": "Google",
    "Meta AI": "Meta",
    "Facebook": "Meta",
    "Facebook AI": "Meta",
    "Facebook AI Research": "Meta",
    "Microsoft": "Microsoft",
    "Microsoft Research": "Microsoft",
    "Microsoft Research Asia": "Microsoft",
}

short={
    "Carnegie Mellon University (CMU)": "CMU",
    "Stanford University": "Stanford",
    "Tsinghua University": "Tsinghua",
}

main_cpy = []
for value in models["Organization"]:
    if pd.isna(value):
        main_cpy.append("Unknown")
    else:
        first = value.split(",")[0].strip()
        if first in cpy_map:
            first =cpy_map[first]
        if first in short:
            first =short[first]
        main_cpy.append(first)
models["Lead organisation"]=main_cpy

params_text=[]
for value in models["Parameters"]:
    if pd.isna(value):
        params_text.append("unknown")
    else:
        if value >= 1000000000000:
            params_text.append(str(round(value / 1000000000000, 2)) + "T")
        elif value >= 1000000000:
            params_text.append(str(round(value / 1000000000, 2)) + "B")
        elif value >= 1000000:
            params_text.append(str(round(value / 1000000, 2)) + "M")
        else:
            params_text.append(str(round(value / 1000, 2)) + "K")
models["Parameters text"]= params_text

compute_text=[]
for value in models["Training compute (FLOP)"]:
    if pd.isna(value):
        compute_text.append("unknown")
    else:
        compute_text.append(np.format_float_scientific(value, precision=2, unique=False).replace("e+", " x 10^"))
models["Compute text"]=compute_text

models["Model accessibility"]=models["Model accessibility"].fillna("unknown")
models["Domain"]=models["Domain"].fillna("unknown")

models =models.sort_values(["Year", "Openness rank", "Publication date"])
dot_row=5
positions =[]
rows =[]
last_yr =None
count = 0
for year in models["Year"]:
    if year !=last_yr:
        count =0
        last_yr =year
    column =count % dot_row
    row =count // dot_row
    positions.append(year + (column - 2) * 0.17)
    rows.append(row + 0.5)
    count =count + 1
models["Position"] =positions
models["Row"] =rows

print(models["Openness"].value_counts())

counts =models["Lead organisation"].value_counts()
top_ten =[]
for name in counts.index:
    if name != "Unknown" and len(top_ten) < 10:
        top_ten.append(name)
print("top 10 organisations:", top_ten)

heat =[]
for org in top_ten:
    for year in range(2010, 2027):
        part = models[(models["Lead organisation"]==org) &(models["Year"]==year)]
        if len(part) == 0:
            continue
        known = part[part["Openness"] !="Unknown"]
        open_count = len(known[known["Openness"] =="Open weights"])
        row = {"Lead organisation": org, "Year": year, "Position": year, "Models": len(part), "Known": len(known)}
        row["Note"] ="Fewer than 3 models with known openness"
        if len(known) >= 3:
            share =open_count / len(known)
            row["Share open"] =share
            if share < 0.25 or share > 0.75:
                row["Text colour"] ="white"
            else:
                row["Text colour"] ="black"
        else:
            row["Share open"] = None
            row["Text colour"] ="black"
        heat.append(row)
heat_tab =pd.DataFrame(heat)
heat_knw =heat_tab.dropna(subset=["Share open"])

print("heatmap squares:", len(heat_tab), "with a colour:", len(heat_knw))

yr_drg =alt.selection_interval(encodings=["x"])
company_clk =alt.selection_point(fields=["Lead organisation"])

open_clr =alt.Color("Openness:N", scale=alt.Scale(domain=access_lvl, range=access_clrs), title="Openness")
domain_shape =alt.Shape("Domain group:N", scale=alt.Scale(domain=d_order, range=d_shapes), title="Domain")

model_tooltip = [
    alt.Tooltip("Model:N"),
    alt.Tooltip("Lead organisation:N", title="Organisation"),
    alt.Tooltip("Publication date:T", title="Published", format="%d %b %Y"),
    alt.Tooltip("Model accessibility:N", title="Access"),
    alt.Tooltip("Domain:N"),
    alt.Tooltip("Compute text:N", title="Compute (FLOP)"),
    alt.Tooltip("Parameters text:N", title="Parameters"),
]

chart1 = alt.Chart(models).mark_circle(size=60).encode(
    x=alt.X("Position:Q", title=None, scale=alt.Scale(domain=[2009.5, 2026.5]), axis=alt.Axis(format="d", tickMinStep=1, grid=False)),
    y=alt.Y("Row:Q", title="Number of models", axis=alt.Axis(labelExpr="datum.value * 5")),
    color=alt.when(company_clk).then(open_clr).otherwise(alt.value("#EBEBEB")),
    tooltip=model_tooltip,
).add_params(yr_drg).properties(
    width=1050, height=270, title="1. Every notable AI model since 2010, one dot each, stacked by year"
)

params_x = alt.X("Parameters:Q", scale=alt.Scale(type="log"), axis=alt.Axis(labelExpr="replace(replace(format(datum.value, '~s'), 'G', 'B'), 'k', 'K')"), title="Parameters (K = thousand, M = million, B = billion, T = trillion)")
compute_y = alt.Y("Training compute (FLOP):Q", scale=alt.Scale(type="log"), axis=alt.Axis(labelExpr="replace(format(datum.value, '.0e'), '1e+', '10^')"), title="Training compute (FLOP)")

bubble_base = alt.Chart(models).mark_circle(size=30, color="#E6E6E6").encode(
    x=params_x,
    y=compute_y,
)

bubble_top = alt.Chart(models).mark_point(filled=True, size=65, opacity=0.9).encode(
    x=params_x,
    y=compute_y,
    color=open_clr,
    shape=domain_shape,
    tooltip=model_tooltip,
).transform_filter(yr_drg).transform_filter(company_clk)

both = models.dropna(subset=["Training compute (FLOP)", "Parameters"])
b_title = alt.TitleParams(
    text="2. Bigger models: compute against size",
    subtitle=str(len(both)) + " of " + str(len(models)) + " models (only those with both values known). Light grey = not selected.",
)

chart2 = alt.layer(bubble_base, bubble_top).properties(
    width=430, height=300, title=b_title
)

heat_x = alt.X("Year:O", title=None, axis=alt.Axis(labelAngle=0, labelExpr="'' + (datum.value % 100)"))
heat_y =alt.Y("Lead organisation:N", sort=top_ten, title=None)

heat_cells = alt.Chart(heat_tab).mark_rect().encode(
    x=heat_x,
    y=heat_y,
    fill=alt.Fill("Note:N", scale=alt.Scale(domain=["Fewer than 3 models with known openness"], range=["#D9D9D9"]), legend=alt.Legend(title=None, labelLimit=400, orient="bottom")),
    tooltip=[
        alt.Tooltip("Lead organisation:N", title="Organisation"),
        alt.Tooltip("Year:O"),
        alt.Tooltip("Models:Q"),
        alt.Tooltip("Known:Q", title="Openness known"),
    ],
).add_params(company_clk)

heat_colour =alt.Chart(heat_knw).mark_rect().encode(
    x=heat_x,
    y=heat_y,
    fill=alt.Fill("Share open:Q", title="Share with open weights", scale=alt.Scale(domain=[0, 0.5, 1], range=["#C51B7D", "#F7F7F7", "#2E9E44"]), legend=alt.Legend(orient="bottom", format=".0%", values=[0, 0.5, 1])),
    opacity=alt.when(yr_drg).then(alt.value(1)).otherwise(alt.value(0.25)),
    tooltip=[
        alt.Tooltip("Lead organisation:N", title="Organisation"),
        alt.Tooltip("Year:O"),
        alt.Tooltip("Models:Q"),
        alt.Tooltip("Share open:Q", title="Share with open weights", format=".0%"),
    ],
)

heat_white =heat_tab[heat_tab["Text colour"] == "white"]
heat_black =heat_tab[heat_tab["Text colour"] == "black"]

white_text =alt.Chart(heat_white).mark_text(fontSize=11, color="white").encode(
    x=heat_x,
    y=heat_y,
    text=alt.Text("Models:Q"),
)

black_text =alt.Chart(heat_black).mark_text(fontSize=11, color="black").encode(
    x=heat_x,
    y=heat_y,
    text=alt.Text("Models:Q"),
)

chart3 =alt.layer(heat_cells, heat_colour, white_text, black_text).resolve_scale(fill="independent").properties(
    width=470, height=300, title="3. How open each organisation was, year by year"
)

title =alt.TitleParams(
    text="Is bigger AI also becoming more closed?",
    subtitle=[
        str(len(models)) + " notable AI models from 2010 to 2026 (" + str(old_count) + " older models left out). 2026 is only part of a year: the data runs to 28 Oct 2026. Data: Epoch AI.",
        "Drag across years in chart 1 to pick a time range. Click an organisation in chart 3 to follow it. Click an empty spot in a chart to reset it. Hover for details.",
    ],
    anchor="start",
    fontSize=20,
    subtitleFontSize=13,
)

final =alt.vconcat(chart1, alt.hconcat(chart2, chart3), title=title)
final =final.configure_axis(labelFontSize=13, titleFontSize=13).configure_legend(labelFontSize=13, titleFontSize=13).configure_title(anchor="start")

final.save("a3_viz.html")
print("saved a3_viz.html")
