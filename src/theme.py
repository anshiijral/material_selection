"""Themes, CSS and small SVG illustrations for the dashboard."""

from string import Template

PALETTES = {
    "Light": dict(
        appbg="#f7f5ef", card="#ffffff", text="#1f2a37", muted="#667085",
        border="#e3ded2", accent="#2f6f8f", soft="#f1eee7",
        hero1="#e6f0f4", hero2="#f7efe2", shadow="rgba(31,42,55,.07)",
        plotly="plotly_white", grid="#e8e4da",
        heat=["#f6f4ee", "#cfe0e6", "#6fa3b8", "#2f6f8f", "#14384a"],
        div=["#b5532f", "#e8c3a8", "#f6f4ee", "#a9c7d6", "#2f6f8f"],
        mats={"Aluminum": "#8aa1b8", "Titanium": "#2f6f8f", "Carbon Fiber": "#d08a3c"},
        seq=["#14384a", "#2f6f8f", "#6fa3b8", "#d08a3c", "#e8c38f", "#8aa1b8", "#b5532f"],
    ),
    "Dark": dict(
        appbg="#0d1520", card="#152231", text="#e6ecf3", muted="#93a1b3",
        border="#24364b", accent="#5fb3d9", soft="#101c2a",
        hero1="#12304a", hero2="#1d2740", shadow="rgba(0,0,0,.35)",
        plotly="plotly_dark", grid="#24364b",
        heat=["#101c2b", "#1d3a55", "#2f6f8f", "#5fb3d9", "#d9f1fb"],
        div=["#e8884f", "#7a4a35", "#152231", "#2f6f8f", "#8fd3ef"],
        mats={"Aluminum": "#a9bdd1", "Titanium": "#4aa3cc", "Carbon Fiber": "#f0a64f"},
        seq=["#8fd3ef", "#4aa3cc", "#2f6f8f", "#f0a64f", "#f5cd91", "#a9bdd1", "#e8884f"],
    ),
    "Sky": dict(
        appbg="#eaf4fb", card="#ffffff", text="#17324a", muted="#5b7790",
        border="#cfe2f0", accent="#1d6fa5", soft="#dcecf7",
        hero1="#bfdff5", hero2="#eaf6ff", shadow="rgba(29,111,165,.12)",
        plotly="plotly_white", grid="#dbe9f4",
        heat=["#f2f8fd", "#c9e1f3", "#7db7de", "#1d6fa5", "#0b3a5c"],
        div=["#d9663a", "#f0c4ac", "#f2f8fd", "#9cc9e8", "#1d6fa5"],
        mats={"Aluminum": "#7f9bb5", "Titanium": "#1d6fa5", "Carbon Fiber": "#e0892f"},
        seq=["#0b3a5c", "#1d6fa5", "#7db7de", "#e0892f", "#f1c48c", "#7f9bb5", "#d9663a"],
    ),
}

_CSS = Template("""
<style>
  #MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDeployButton"] {visibility: hidden;}
  .stApp, [data-testid="stAppViewContainer"] {background: $appbg; color: $text;}
  [data-testid="stHeader"] {background: transparent; pointer-events: none;}
  .block-container {padding-top: 4.4rem; max-width: 1220px;}
  .stApp p, .stApp label, .stApp li, .stApp [data-testid="stMarkdownContainer"],
  .stApp [data-testid="stWidgetLabel"] p {color: $text;}
  [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {color: $muted !important;}
  h1, h2, h3, [data-testid="stHeading"] h1 {
      font-family: Georgia, 'Times New Roman', serif !important; font-weight: 600 !important;
      letter-spacing: -0.01em; color: $text !important;}

  /* top bar + hero */
  .hero {background: linear-gradient(120deg, $hero1, $hero2); border: 1px solid $border;
         border-radius: 18px; padding: 2rem 2.2rem; position: relative; overflow: hidden;
         box-shadow: 0 8px 28px $shadow; margin-bottom: 1.2rem;}
  .hero .eyebrow {font-size: .76rem; letter-spacing: .16em; text-transform: uppercase;
                  color: $accent; font-weight: 700;}
  .hero h1 {font-family: Georgia, serif; font-size: 2.5rem; line-height: 1.12; margin: .35rem 0 .7rem;
            max-width: 34rem; color: $text;}
  .hero p {color: $muted; font-size: 1.05rem; max-width: 33rem; line-height: 1.55; margin: 0;}
  .hero .plane {position: absolute; right: 1.5rem; top: 50%; width: 330px; transform: translateY(-50%);
                animation: float 6s ease-in-out infinite; opacity: .95;}
  .hero .trail {position: absolute; right: 0; top: 0; height: 100%; width: 60%;
                background: repeating-linear-gradient(100deg, transparent 0 46px, $border 46px 47px);
                opacity: .35; mask-image: linear-gradient(90deg, transparent, #000);
                -webkit-mask-image: linear-gradient(90deg, transparent, #000);}
  @keyframes float {0%,100% {transform: translateY(-50%) rotate(-2deg);} 50% {transform: translateY(-56%) rotate(1deg);}}
  @media (max-width: 800px) {.hero .plane, .hero .trail {display: none;} .hero h1 {font-size: 1.8rem;}}

  /* cards */
  .stat, .mat, .pick, .panel {background: $card; border: 1px solid $border; border-radius: 14px;
        box-shadow: 0 2px 10px $shadow; transition: transform .18s ease, box-shadow .18s ease;}
  .stat:hover, .mat:hover {transform: translateY(-3px); box-shadow: 0 10px 22px $shadow;}
  .stat {padding: .9rem 1.1rem; border-top: 3px solid $accent;}
  .stat .v {font-family: Georgia, serif; font-size: 1.8rem; color: $text;}
  .stat .l {font-size: .8rem; color: $muted;}
  .mat {padding: 1rem 1.2rem; border-top: 5px solid var(--c);}
  .mat .n {font-family: Georgia, serif; font-size: 1.25rem; color: $text;}
  .mat .d {color: $muted; font-size: .88rem; margin: .2rem 0 .7rem; min-height: 2.6em;}
  .mat .f {display: flex; justify-content: space-between; font-size: .82rem; color: $muted;
           border-top: 1px dashed $border; padding-top: .45rem;}
  .mat .f b {color: $text; display: block; font-size: 1rem;}
  .pick {padding: 1.2rem 1.4rem; border-left: 6px solid var(--c); animation: rise .5s ease both;}
  @keyframes rise {from {opacity: 0; transform: translateY(8px);} to {opacity: 1; transform: none;}}
  .pick .small {font-size: .78rem; text-transform: uppercase; letter-spacing: .1em; color: $muted;}
  .pick .name {font-family: Georgia, serif; font-size: 2.2rem; line-height: 1.15; margin: .1rem 0 .3rem; color: $text;}
  .pick .why {color: $muted; font-size: 1.02rem;}
  .ring {float: right; width: 96px; height: 96px; border-radius: 50%;
         background: conic-gradient(var(--c) calc(var(--p) * 1%), $soft 0);
         display: grid; place-items: center;}
  .ring span {width: 76px; height: 76px; border-radius: 50%; background: $card; display: grid;
              place-items: center; font-family: Georgia, serif; font-size: 1.6rem; color: $text;}
  .note {background: $soft; border-radius: 10px; padding: .7rem 1rem; color: $muted; font-size: .93rem;
         margin: .6rem 0 1rem 0; border-left: 4px solid $accent;}
  .note b {color: $text;}
  .panel {padding: .6rem .8rem;}
  .legend {display: flex; flex-wrap: wrap; gap: .5rem; margin-top: .4rem;}
  .chip {display: inline-flex; align-items: center; gap: .4rem; font-size: .82rem; color: $text;
         background: $soft; border: 1px solid $border; border-radius: 999px; padding: .2rem .65rem;}
  .chip i {width: 10px; height: 10px; border-radius: 50%; background: var(--c); display: inline-block;}

  /* widgets */
  div[data-baseweb="tab-list"] {gap: .3rem; border-bottom: 1px solid $border;}
  button[data-baseweb="tab"] {font-size: 1rem; color: $muted !important;}
  button[data-baseweb="tab"][aria-selected="true"] {color: $accent !important; font-weight: 600;}
  [data-baseweb="select"] *, [data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="base-input"] * {
      background-color: $card !important; color: $text !important;}
  [data-baseweb="select"] > div {border-color: $border !important;}
  [data-baseweb="select"] svg {fill: $muted !important;}
  [data-baseweb="select"] [data-baseweb="tag"], [data-baseweb="select"] [data-baseweb="tag"] * {
      background-color: $soft !important;}
  [data-baseweb="popover"] ul, [data-baseweb="popover"] li, [data-baseweb="menu"] {
      background: $card !important; color: $text !important;}
  /* newer Streamlit (react-aria) dropdowns */
  [data-testid="stSelectbox"] [role="group"], [data-testid="stMultiSelect"] [role="group"],
  [data-testid="stNumberInput"] [role="group"], [data-testid="stTextInput"] [role="group"] {
      background: $card !important; border: 1px solid $border !important; border-radius: 10px;}
  [data-testid="stSelectbox"] input, [data-testid="stMultiSelect"] input {
      color: $text !important; -webkit-text-fill-color: $text !important; background: transparent !important;}
  [data-testid="stSelectbox"] svg, [data-testid="stMultiSelect"] svg {color: $muted;}
  .react-aria-Popover, [role="listbox"], [role="listbox"] [role="option"] {
      background: $card !important; color: $text !important; border-color: $border !important;}
  [role="listbox"] [role="option"][data-focused="true"], [role="listbox"] [role="option"]:hover {
      background: $soft !important;}
  [data-baseweb="tag"] {background: $soft !important;}
  [data-baseweb="tag"] span {color: $text !important;}
  [data-testid="stExpander"] {background: $card; border: 1px solid $border; border-radius: 12px;}
  [data-testid="stExpander"] summary, [data-testid="stExpander"] summary p {color: $text !important;}
  [data-testid="stDownloadButton"] button, .stButton button {background: $card; color: $text;
      border: 1px solid $border; border-radius: 10px;}
  [data-testid="stDownloadButton"] button:hover {border-color: $accent; color: $accent;}
  [data-testid="stAlert"] {background: $soft; color: $text;}
  [data-testid="stRadio"] label {color: $text;}

  /* html table (used when native grids can't follow the theme) */
  .tablewrap {max-height: 430px; overflow: auto; border: 1px solid $border; border-radius: 12px; background: $card;}
  .tablewrap table {border-collapse: collapse; width: 100%; font-size: .84rem;}
  .tablewrap th {position: sticky; top: 0; background: $soft; color: $text; text-align: left;
                 padding: .5rem .7rem; border-bottom: 1px solid $border; white-space: nowrap;}
  .tablewrap td {padding: .4rem .7rem; color: $text; border-bottom: 1px solid $border; white-space: nowrap;}
  .tablewrap tr:hover td {background: $soft;}
</style>
""")


def css(theme: str) -> str:
    return _CSS.safe_substitute(PALETTES[theme])


def hero_plane(theme: str) -> str:
    p = PALETTES[theme]
    c1, c2 = p["accent"], p["mats"]["Carbon Fiber"]
    return f"""<svg class="plane" viewBox="0 0 520 300" xmlns="http://www.w3.org/2000/svg">
  <polygon points="250,125 330,125 255,18 215,18" fill="{c1}" opacity=".85"/>
  <polygon points="250,175 330,175 255,282 215,282" fill="{c1}" opacity=".85"/>
  <polygon points="85,125 125,125 92,76 66,76" fill="{c1}" opacity=".6"/>
  <polygon points="85,175 125,175 92,224 66,224" fill="{c1}" opacity=".6"/>
  <rect x="50" y="124" width="400" height="52" rx="26" fill="{p['card']}" stroke="{c1}" stroke-width="3"/>
  <path d="M430 128 Q470 150 430 172" fill="{c2}" opacity=".9"/>
  <ellipse cx="262" cy="78" rx="30" ry="11" fill="{c2}"/>
  <ellipse cx="262" cy="222" rx="30" ry="11" fill="{c2}"/>
  <g fill="{c1}" opacity=".5"><circle cx="390" cy="150" r="5"/><circle cx="370" cy="150" r="5"/><circle cx="350" cy="150" r="5"/></g>
</svg>"""


def plane_map(winners: dict, colors: dict, highlight: str, theme: str) -> str:
    """Top-down aircraft drawing; each part is coloured by its best material."""
    p = PALETTES[theme]

    def fill(part):
        return colors.get(winners.get(part), "#999")

    def stroke(part):
        return f'stroke="{p["text"]}" stroke-width="4"' if part == highlight else f'stroke="{p["card"]}" stroke-width="2"'

    glow = lambda part: ' filter="url(#g)"' if part == highlight else ""
    return f"""<svg viewBox="0 0 520 310" xmlns="http://www.w3.org/2000/svg" style="width:100%">
  <defs><filter id="g" x="-20%" y="-20%" width="140%" height="140%">
    <feDropShadow dx="0" dy="0" stdDeviation="5" flood-color="{p['accent']}"/></filter></defs>
  <g{glow('Wing')}>
    <polygon points="250,125 335,125 258,16 214,16" fill="{fill('Wing')}" {stroke('Wing')}/>
    <polygon points="250,175 335,175 258,284 214,284" fill="{fill('Wing')}" {stroke('Wing')}/>
  </g>
  <g fill="{p['muted']}" opacity=".5" stroke="{p['card']}" stroke-width="2">
    <polygon points="85,125 125,125 92,76 66,76"/><polygon points="85,175 125,175 92,224 66,224"/></g>
  <g{glow('Fuselage')}>
    <rect x="50" y="124" width="400" height="52" rx="26" fill="{fill('Fuselage')}" {stroke('Fuselage')}/></g>
  <g{glow('Engine Component')}>
    <ellipse cx="268" cy="78" rx="30" ry="12" fill="{fill('Engine Component')}" {stroke('Engine Component')}/>
    <ellipse cx="268" cy="222" rx="30" ry="12" fill="{fill('Engine Component')}" {stroke('Engine Component')}/></g>
  <g{glow('Landing Gear')}>
    <circle cx="330" cy="150" r="11" fill="{fill('Landing Gear')}" {stroke('Landing Gear')}/>
    <circle cx="170" cy="138" r="9" fill="{fill('Landing Gear')}" {stroke('Landing Gear')}/>
    <circle cx="170" cy="162" r="9" fill="{fill('Landing Gear')}" {stroke('Landing Gear')}/></g>
  <g font-size="12" fill="{p['text']}" font-family="system-ui,sans-serif">
    <text x="288" y="38">Wing</text><text x="395" y="114" text-anchor="middle">Fuselage</text>
    <text x="312" y="66">Engine</text><text x="195" y="202" text-anchor="middle">Landing gear</text></g>
</svg>"""
