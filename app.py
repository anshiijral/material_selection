"""Aerospace Material Selector - Streamlit app.

Run with:  streamlit run app.py
"""

import inspect
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.selector import (
    COMPONENT_PLAIN,
    COMPONENT_PRESETS,
    CRITERIA,
    component_matrix,
    prepare,
    score_materials,
)
from src.theme import PALETTES, css, hero_plane, plane_map

st.set_page_config(page_title="Aerospace Material Selector", page_icon="✈️", layout="wide")

DATA_PATH = Path(__file__).parent / "dataset" / "aerospace_structural_design_dataset 2.csv"

# Newer Streamlit uses width="stretch"; older versions use use_container_width.
STRETCH = (
    {"width": "stretch"}
    if "stretch" in str(inspect.signature(st.dataframe))
    else {"use_container_width": True}
)

FRIENDLY = {
    "E (GPa)": "Stiffness (E)",
    "ν": "Poisson's ratio (ν)",
    "ρ (kg/m³)": "Density (weight for its size)",
    "Tensile Strength (MPa)": "Strength",
    "Young’s Modulus": "Stiffness (Young's modulus)",
    "Altitude (m)": "Test altitude",
    "Temperature (°C)": "Test temperature",
    "Pressure (Pa)": "Test air pressure",
    "Operational Life (years)": "Service life (years)",
    "Wing Span (m)": "Wing span",
    "Fuselage Length (m)": "Body length",
    "Structural Thickness (mm)": "Wall thickness",
    "Number of Iterations": "Optimiser iterations",
    "Optimization Time (sec)": "Optimiser time (sec)",
    "Durability": "Durability (1 = High)",
    "Weight Efficiency": "Weight efficiency (1 = Excellent)",
    "Vibration Damping": "Vibration damping (1 = High)",
}

# General background knowledge (not from the dataset), shown on the material cards.
MATERIAL_BLURB = {
    "Aluminum": "Light, affordable and easy to shape. The classic airframe metal.",
    "Titanium": "Very strong and heat tolerant, but costly and hard to machine.",
    "Carbon Fiber": "Carbon threads set in resin. Very light and stiff, harder to repair.",
}


@st.cache_data
def load_data() -> pd.DataFrame:
    return pd.read_csv(DATA_PATH)


df = load_data()
num_df = prepare(df)
materials = sorted(df["Material Type"].unique())

# ------------------------------------------------------------ top bar
_, bar_theme, bar_mode = st.columns([3, 2.6, 1.7], vertical_alignment="center")
with bar_theme:
    theme = st.radio("Theme", list(PALETTES), horizontal=True, key="theme", label_visibility="collapsed")
with bar_mode:
    simple = st.toggle(
        "Explain it simply", value=True,
        help="On: plain-English explanations. Off: engineer view with formulas and raw values.",
    )
P = PALETTES[theme]
MC = P["mats"]
st.markdown(css(theme), unsafe_allow_html=True)


def T(plain, technical):
    return plain if simple else technical


def style(fig, height=380):
    fig.update_layout(
        template=P["plotly"], height=height,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="system-ui, sans-serif", color=P["text"], size=13),
        margin=dict(l=10, r=10, t=40, b=10),
        legend=dict(orientation="h", y=-0.18),
    )
    fig.update_xaxes(gridcolor=P["grid"], zerolinecolor=P["grid"])
    fig.update_yaxes(gridcolor=P["grid"], zerolinecolor=P["grid"])
    return fig


def table(frame: pd.DataFrame, fmt="%.2f"):
    html = frame.to_html(index=False, float_format=lambda v: fmt % v, border=0)
    st.markdown(f'<div class="tablewrap">{html}</div>', unsafe_allow_html=True)


# ------------------------------------------------------------ hero
headline = "Machine Learning-Based Material Selection for Aerospace Components"
lede = T(
    "Every part of an aeroplane has a different job. Compare aluminium, titanium and carbon fibre against real test data and see which one fits each part best, and why.",
    "Weighted scoring of Aluminum, Titanium and Carbon Fiber across 300 simulated structural test records, with adjustable priorities per component.",
)
st.markdown(
    f"""<div class="hero"><div class="trail"></div>{hero_plane(theme)}
    <div class="eyebrow">Materials engineering · 300 test records</div>
    <h1>{headline}</h1><p>{lede}</p></div>""",
    unsafe_allow_html=True,
)

for col, val, lab in zip(
    st.columns(4),
    [len(df), len(materials), len(CRITERIA), len(COMPONENT_PRESETS)],
    ["test records", "materials compared", "things we score", "aircraft parts"],
):
    col.markdown(f'<div class="stat"><div class="v">{val}</div><div class="l">{lab}</div></div>', unsafe_allow_html=True)

st.write("")
for col, m in zip(st.columns(3), materials):
    sub = df[df["Material Type"] == m]
    col.markdown(
        f"""<div class="mat" style="--c:{MC[m]}"><div class="n">{m}</div>
        <div class="d">{MATERIAL_BLURB[m] if simple else f"{len(sub)} records"}</div>
        <div class="f"><span><b>{sub['Tensile Strength (MPa)'].mean():.0f}</b>strength MPa</span>
        <span><b>{sub['ρ (kg/m³)'].mean():.0f}</b>density kg/m³</span>
        <span><b>{sub['Operational Life (years)'].mean():.1f}</b>life yrs</span></div></div>""",
        unsafe_allow_html=True,
    )

st.write("")
tab_pick, tab_compare, tab_explore, tab_heat, tab_data = st.tabs(
    ["Find the best material", "Compare", "Explore", "Heatmaps", "The data"]
)

default_best = component_matrix(df).idxmax(axis=1).to_dict()

# ================================================================= TAB 1
with tab_pick:
    component = st.radio("Which part are you choosing a material for?", list(COMPONENT_PRESETS), horizontal=True)
    if simple:
        st.caption(COMPONENT_PLAIN[component])

    preset = COMPONENT_PRESETS[component]
    with st.expander(T("What matters most to you? (optional, drag to change)", "Criterion weights (0-10)")):
        st.caption(T(
            "Higher = more important. We start with sensible settings for this part, but you can change them and watch the answer update.",
            "Weights are normalised to sum to 1. Starting values mirror the original per-component weighting.",
        ))
        wcols = st.columns(4)
        weights = {}
        for i, (key, (col, _, label, plain)) in enumerate(CRITERIA.items()):
            with wcols[i % 4]:
                weights[key] = st.slider(label, 0, 10, preset.get(key, 0), key=f"{component}_{key}", help=plain)

    try:
        scores, contrib, profile = score_materials(df, weights)
    except ValueError as e:
        st.warning(str(e))
        st.stop()

    best, runner = scores.index[0], scores.index[1]
    gap = scores.iloc[0] - scores.iloc[1]
    top_reasons = contrib.loc[best].sort_values(ascending=False).index[:2]
    r1, r2 = (CRITERIA[k][2].lower() for k in top_reasons)
    why = T(
        f"It does best on {r1} and {r2}, which matter most for this part.",
        f"Largest weighted contributions: {r1} ({contrib.loc[best, top_reasons[0]]:.1f} pts) and {r2} ({contrib.loc[best, top_reasons[1]]:.1f} pts).",
    )

    winners = dict(default_best)
    winners[component] = best

    left, right = st.columns([3, 2], vertical_alignment="center")
    with left:
        st.markdown(
            f"""<div class="pick" style="--c:{MC[best]}">
              <div class="ring" style="--p:{scores.iloc[0]:.0f}"><span>{scores.iloc[0]:.0f}</span></div>
              <div class="small">Best fit for {component.lower()}</div>
              <div class="name">{best}</div><div class="why">{why}</div></div>""",
            unsafe_allow_html=True,
        )
        if gap < 3:
            st.markdown(
                f'<div class="note"><b>Close call.</b> {best} beats {runner} by only {gap:.1f} points. '
                f'{T("Either would work. Try changing the priorities above to see what tips it.", "Difference is small relative to the spread in the data; treat as a tie and weigh non-modelled factors (cost, manufacturability).")}</div>',
                unsafe_allow_html=True,
            )
    with right:
        legend = "".join(f'<span class="chip" style="--c:{MC[m]}"><i></i>{m}</span>' for m in materials)
        st.markdown(
            f'<div class="panel">{plane_map(winners, MC, component, theme)}<div class="legend">{legend}</div></div>',
            unsafe_allow_html=True,
        )
        st.caption(T("Each part is coloured by its best material. The glowing one is the part you picked.", "Parts coloured by top-scoring material; highlighted = selected component."))

    a, b = st.columns(2)
    with a:
        st.markdown(f"**{T('Overall scores', 'Weighted scores')}**")
        sdf = scores.reset_index()
        sdf.columns = ["Material", "Score"]
        fig = px.bar(sdf, x="Score", y="Material", orientation="h", color="Material",
                     color_discrete_map=MC, text=sdf["Score"].round(1))
        fig.update_layout(showlegend=False, xaxis_range=[0, 100], yaxis=dict(autorange="reversed", title=None))
        fig.update_traces(textposition="outside", marker_cornerradius=6)
        st.plotly_chart(style(fig, 300), theme=None, **STRETCH)
    with b:
        st.markdown(f"**{T('Where the points come from', 'Score decomposition by criterion')}**")
        long = contrib.reset_index().melt(id_vars="Material Type", var_name="k", value_name="pts")
        long["Criterion"] = long["k"].map(lambda k: CRITERIA[k][2])
        fig = px.bar(long, x="pts", y="Material Type", color="Criterion", orientation="h",
                     color_discrete_sequence=P["seq"])
        fig.update_layout(xaxis_title="points", yaxis=dict(autorange="reversed", title=None))
        st.plotly_chart(style(fig, 300), theme=None, **STRETCH)

    c, d = st.columns(2)
    with c:
        st.markdown(f"**{T('Strengths and weaknesses at a glance', 'Normalised criterion profile (0-100)')}**")
        cats = [CRITERIA[k][2] for k in CRITERIA]
        fig = go.Figure()
        for m in profile.index:
            vals = [profile.loc[m, k] for k in CRITERIA]
            fig.add_trace(go.Scatterpolar(r=vals + vals[:1], theta=cats + cats[:1], name=m,
                                          line=dict(color=MC[m], width=3), fill="toself", opacity=0.4))
        fig.update_layout(polar=dict(bgcolor="rgba(0,0,0,0)",
                                     radialaxis=dict(range=[30, 70], showticklabels=False, gridcolor=P["grid"]),
                                     angularaxis=dict(gridcolor=P["grid"])))
        st.plotly_chart(style(fig, 400), theme=None, **STRETCH)
        st.caption(T("The chart zooms in on the 30 to 70 range because the materials are close.", "Radial axis zoomed to 30-70."))
    with d:
        st.markdown(f"**{T('Head to head: how far apart are they?', 'Score distribution per material (per-record weighted goodness)')}**")
        from src.selector import goodness_table
        g = goodness_table(df)
        act = {k: w for k, w in weights.items() if w > 0}
        g["Score"] = sum(g[k] * w for k, w in act.items()) / sum(act.values()) * 100
        fig = px.violin(g, x="Material Type", y="Score", color="Material Type", color_discrete_map=MC,
                        box=True, points=False)
        fig.update_layout(showlegend=False, xaxis_title=None, yaxis_title="score of individual test records")
        st.plotly_chart(style(fig, 400), theme=None, **STRETCH)
        st.caption(T("Each shape shows the spread of results. Big overlap means the materials are hard to separate.", "Overlap between violins quantifies how little the means differ relative to variance."))

    if not simple:
        st.markdown("**Method**")
        st.code("goodness_c = (x - min) / (max - min)        # inverted for density\n"
                "score_m    = Σ_c  w_c/Σw · mean_over_records(goodness_c) × 100", language="text")
        st.caption("Text ratings mapped Low/Poor=0, Medium/Good/Moderate=0.5, High/Excellent=1. "
                   "Per-record normalisation keeps small real differences from being stretched to 0 and 1.")

# ================================================================= TAB 2
with tab_compare:
    st.markdown(T("Pick something to measure and see how the materials stack up.", "Distribution of a single property by material."))
    opts = list(num_df.select_dtypes("number").columns)
    label_of = {c: (FRIENDLY.get(c, c) if simple else c) for c in opts}
    cc1, cc2 = st.columns(2)
    with cc1:
        prop = st.selectbox("What do you want to compare?", opts, format_func=lambda c: label_of[c],
                            index=opts.index("Tensile Strength (MPa)"))
    with cc2:
        chosen = st.multiselect("Materials", materials, default=materials)
    if not chosen:
        st.info("Choose at least one material.")
    else:
        sub = num_df[num_df["Material Type"].isin(chosen)]
        means = sub.groupby("Material Type")[prop].mean().reset_index()
        if simple:
            fig = px.bar(means, x="Material Type", y=prop, color="Material Type", color_discrete_map=MC,
                         text=means[prop].round(1))
            fig.update_traces(textposition="outside", marker_cornerradius=8)
            fig.update_layout(showlegend=False, xaxis_title=None, yaxis_title=f"Average {label_of[prop]}")
            st.caption("Average across all test records for each material.")
        else:
            fig = px.box(sub, x="Material Type", y=prop, color="Material Type", points="all", color_discrete_map=MC)
            fig.update_layout(showlegend=False, xaxis_title=None)
        st.plotly_chart(style(fig, 420), theme=None, **STRETCH)

        rows = []
        for key, (col, direction, label, plain) in CRITERIA.items():
            m = num_df[num_df["Material Type"].isin(chosen)].groupby("Material Type")[col].mean()
            rows.append({"Category": label, "Winner": m.idxmax() if direction == 1 else m.idxmin(), "What it means": plain})
        st.markdown(f"**{T('Who wins each category?', 'Best average per criterion')}**")
        win = pd.DataFrame(rows)
        table(win if simple else win[["Category", "Winner"]])
        st.markdown(
            f'<div class="note">{T("Heads up: in this dataset the three materials score fairly close on most things. That is a real finding, so no material is a runaway winner.", "Between-material differences are small relative to within-material variance for most properties.")}</div>',
            unsafe_allow_html=True,
        )

# ================================================================= TAB 3
with tab_explore:
    kind = st.radio("View", ["Scatter", "Parallel lines", "Distribution", "Ratings mix", "Design mix"],
                    horizontal=True, label_visibility="collapsed")
    plain_opts = [c for c in df.select_dtypes("number").columns]
    nm = lambda c: FRIENDLY.get(c, c) if simple else c

    if kind == "Scatter":
        st.markdown(T("**Two properties at once.** Each dot is one test record. Look for clusters or trends.", "Pairwise scatter with marginal distributions."))
        s1, s2, s3 = st.columns(3)
        xk = s1.selectbox("Across", plain_opts, index=plain_opts.index("ρ (kg/m³)"), format_func=nm)
        yk = s2.selectbox("Up", plain_opts, index=plain_opts.index("Tensile Strength (MPa)"), format_func=nm)
        sz = s3.selectbox("Dot size", ["None"] + plain_opts, format_func=lambda c: c if c == "None" else nm(c))
        fig = px.scatter(df, x=xk, y=yk, color="Material Type", color_discrete_map=MC,
                         size=None if sz == "None" else sz, opacity=0.75,
                         marginal_x="box" if not simple else None, marginal_y="box" if not simple else None,
                         labels={xk: nm(xk), yk: nm(yk)})
        st.plotly_chart(style(fig, 520), theme=None, **STRETCH)

    elif kind == "Parallel lines":
        st.markdown(T("**Follow a line from left to right** to see one test record across many properties. Drag along an axis to filter.", "Parallel coordinates; brush any axis to filter."))
        cols = ["Tensile Strength (MPa)", "ρ (kg/m³)", "E (GPa)", "Operational Life (years)", "Structural Thickness (mm)", "Altitude (m)"]
        codes = df["Material Type"].map({m: i for i, m in enumerate(materials)})
        scale = []
        for i, m in enumerate(materials):
            scale += [[i / 3, MC[m]], [(i + 1) / 3, MC[m]]]
        fig = go.Figure(go.Parcoords(
            line=dict(color=codes, colorscale=scale, cmin=-0.5, cmax=len(materials) - 0.5),
            dimensions=[dict(label=nm(c), values=df[c]) for c in cols],
            labelfont=dict(color=P["text"]), tickfont=dict(color=P["text"]), rangefont=dict(color=P["muted"]),
        ))
        st.plotly_chart(style(fig, 460).update_layout(margin=dict(l=60, r=40, t=60, b=20)), theme=None, **STRETCH)
        chips = "".join(f'<span class="chip" style="--c:{MC[m]}"><i></i>{m}</span>' for m in materials)
        st.markdown(f'<div class="legend">{chips}</div>', unsafe_allow_html=True)

    elif kind == "Distribution":
        pk = st.selectbox("Property", plain_opts, index=plain_opts.index("Tensile Strength (MPa)"), format_func=nm)
        e1, e2 = st.columns(2)
        with e1:
            fig = px.histogram(df, x=pk, color="Material Type", color_discrete_map=MC, barmode="overlay",
                               opacity=0.6, nbins=25, labels={pk: nm(pk)})
            fig.update_layout(title=T("How often each value shows up", "Histogram"))
            st.plotly_chart(style(fig, 400), theme=None, **STRETCH)
        with e2:
            fig = px.violin(df, x="Material Type", y=pk, color="Material Type", color_discrete_map=MC, box=True,
                            labels={pk: nm(pk)})
            fig.update_layout(showlegend=False, title=T("Shape of the spread", "Violin + box"), xaxis_title=None)
            st.plotly_chart(style(fig, 400), theme=None, **STRETCH)

    elif kind == "Ratings mix":
        st.markdown(T("**How the Low / Medium / High ratings split** for each material.", "Share of each rating level per material."))
        rk = st.selectbox("Rating", ["Durability", "Weight Efficiency", "Vibration Damping"])
        order = {"Durability": ["Low", "Medium", "High"], "Weight Efficiency": ["Poor", "Good", "Excellent"],
                 "Vibration Damping": ["Low", "Moderate", "High"]}[rk]
        ct = pd.crosstab(df["Material Type"], df[rk], normalize="index")[order] * 100
        long = ct.reset_index().melt(id_vars="Material Type", var_name="Rating", value_name="%")
        fig = px.bar(long, x="%", y="Material Type", color="Rating", orientation="h", text=long["%"].round(0).astype(int),
                     category_orders={"Rating": order}, color_discrete_sequence=[P["mats"]["Carbon Fiber"], P["mats"]["Aluminum"], P["mats"]["Titanium"]])
        fig.update_traces(texttemplate="%{text}%", marker_cornerradius=4)
        fig.update_layout(xaxis_title="% of test records", yaxis_title=None, barmode="stack")
        st.plotly_chart(style(fig, 360), theme=None, **STRETCH)

    else:
        st.markdown(T("**Click a slice to zoom in.** Material, then the shape of the part, then how the load is spread.", "Sunburst: material → structural shape → load distribution."))
        fig = px.sunburst(df, path=["Material Type", "Structural Shape", "Load Distribution"], color="Material Type",
                          color_discrete_map=MC)
        fig.update_traces(insidetextorientation="radial")
        st.plotly_chart(style(fig, 560), theme=None, **STRETCH)

# ================================================================= TAB 4
with tab_heat:
    view = st.radio("Heatmap", ["Material profile", "Best material per part", "How properties relate", "Aircraft map"],
                    horizontal=True, label_visibility="collapsed")

    if view == "Material profile":
        _, _, prof = score_materials(df, {"strength": 1})
        z = prof[list(CRITERIA)].copy()
        z.columns = [CRITERIA[k][2] for k in z.columns]
        st.markdown(T("**Darker = better.** Each box shows how a material does on one quality, where 0 is the worst result in the dataset and 100 is the best.",
                      "Mean normalised criterion value per material (0-100)."))
        fig = px.imshow(z, text_auto=".0f", aspect="auto", color_continuous_scale=P["heat"],
                        zmin=float(z.min().min()) - 3, zmax=float(z.max().max()) + 3)
        fig.update_layout(coloraxis_colorbar=dict(title="score"), xaxis_title=None, yaxis_title=None)
        fig.update_xaxes(side="top")
        st.plotly_chart(style(fig, 330), theme=None, **STRETCH)
        st.caption(T("Colours are stretched to the actual spread so small differences are easy to see. Check the numbers: the materials are closer than the colours suggest.",
                     "Colour scale spans the observed range, not 0-100."))

    elif view == "Best material per part":
        mat = component_matrix(df)
        st.markdown(T("**Read across a row** to see which material suits that aircraft part. The darkest box wins. Uses the default priorities.",
                      "Weighted score per (component, material) with default weights."))
        fig = px.imshow(mat, text_auto=".1f", aspect="auto", color_continuous_scale=P["heat"])
        fig.update_layout(coloraxis_colorbar=dict(title="score"), xaxis_title=None, yaxis_title=None)
        fig.update_xaxes(side="top")
        st.plotly_chart(style(fig, 330), theme=None, **STRETCH)
        st.caption("Winners: " + " · ".join(f"{c}: {m}" for c, m in mat.idxmax(axis=1).items()))

    elif view == "How properties relate":
        cols = list(num_df.select_dtypes("number").columns)
        corr = num_df[cols].corr()
        corr.index = [nm(c) for c in corr.index]
        corr.columns = corr.index
        st.markdown(T("**Blue = move together, orange = move in opposite directions.** Pale means little connection. Useful for spotting trade-offs.",
                      "Pearson correlation matrix of numeric (and ordinal-encoded) columns."))
        fig = px.imshow(corr, zmin=-1, zmax=1, aspect="auto", color_continuous_scale=P["div"],
                        text_auto=".1f" if not simple else False)
        fig.update_layout(coloraxis_colorbar=dict(title="r"))
        st.plotly_chart(style(fig, 640), theme=None, **STRETCH)

    else:
        mat = component_matrix(df)
        win_map = mat.idxmax(axis=1).to_dict()
        st.markdown(T("**The whole aircraft at a glance.** Each part is coloured by the material that scores best for it.",
                      "Top-scoring material per component (default weights)."))
        c1, c2 = st.columns([3, 2], vertical_alignment="center")
        with c1:
            st.markdown(f'<div class="panel">{plane_map(win_map, MC, "", theme)}</div>', unsafe_allow_html=True)
        with c2:
            for comp, m in win_map.items():
                st.markdown(f'<div class="chip" style="--c:{MC[m]};margin-bottom:.4rem"><i></i><b>{comp}</b> → {m} ({mat.loc[comp, m]:.1f})</div>', unsafe_allow_html=True)

# ================================================================= TAB 5
with tab_data:
    st.markdown(T("Browse the raw test records behind every chart.", "Filter and export the underlying dataset."))
    d1, d2 = st.columns(2)
    with d1:
        pick = st.multiselect("Material", materials, default=materials, key="data_mat")
    with d2:
        lo, hi = float(df["Altitude (m)"].min()), float(df["Altitude (m)"].max())
        alt = st.slider("Test altitude (m)", lo, hi, (lo, hi))
    view_df = df[df["Material Type"].isin(pick) & df["Altitude (m)"].between(*alt)]
    st.caption(f"{len(view_df)} of {len(df)} records shown")
    if theme == "Dark":
        table(view_df)
    else:
        st.dataframe(view_df, hide_index=True, height=420, **STRETCH)
    st.download_button("Download these rows (CSV)", view_df.to_csv(index=False), "filtered_materials.csv", "text/csv")
    if not simple:
        st.markdown("**Summary statistics**")
        st.dataframe(view_df.describe().T, **STRETCH)
