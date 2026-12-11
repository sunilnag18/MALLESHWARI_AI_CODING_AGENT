import json
import os
import requests

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

APP_NAME = "Malleshwari Civil AI Studio"

st.set_page_config(
    page_title=f"{APP_NAME} | Ground Engineering",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Comprehensive default syllabus.
# Replace this with your university's official 2022 Regulation syllabus if different.
DEFAULT_SYLLABUS = {
    "Unit I — Soil Properties, Clay Mineralogy and Classification": [
        "Soil formation; residual and transported soils; soil as a three-phase system",
        "Phase relationships: water content, void ratio, porosity, degree of saturation, density and specific gravity",
        "Relative density and density index of coarse-grained soils; numerical problems",
        "Particle-size distribution: sieve analysis, sedimentation analysis and gradation curves",
        "Uniformity coefficient, coefficient of curvature and particle-shape characteristics",
        "Atterberg limits: liquid, plastic and shrinkage limits; plasticity, liquidity and toughness indices",
        "Clay mineralogy: kaolinite, illite and montmorillonite; adsorbed water and diffuse double layer",
        "Soil structure: single-grained, flocculated and dispersed structures",
        "Soil classification: Indian Standard and Unified Soil Classification systems; plasticity chart",
        "Field identification of soils, index properties and engineering behaviour",
    ],
    "Unit II — Soil Hydraulics, Compaction and Soil Stabilization": [
        "Soil water, capillarity, capillary rise and shrinkage phenomena",
        "Permeability and Darcy's law; coefficient of permeability and its determination",
        "Constant-head and falling-head permeability tests; numerical problems",
        "Permeability of stratified soil deposits; factors affecting permeability",
        "Two-dimensional flow through soils, flow nets, equipotential lines and flow lines",
        "Seepage quantity, seepage pressure, uplift pressure and exit gradient",
        "Critical hydraulic gradient, quicksand condition, piping and protective filters",
        "Effective stress principle; pore-water pressure and effective-stress calculations",
        "Compaction: laboratory Proctor tests, optimum moisture content and maximum dry density",
        "Factors affecting compaction; field compaction equipment and compaction control",
        "California Bearing Ratio test and interpretation; compaction versus consolidation",
        "Mechanical stabilization and stabilization using lime, cement and other admixtures",
    ],
    "Unit III — Stress Distribution and Consolidation": [
        "Geostatic stresses and stress distribution in soil masses",
        "Boussinesq theory for vertical stress due to a concentrated point load",
        "Vertical stress below line loads, strip loads and uniformly loaded areas",
        "Stress below circular and rectangular loaded areas; influence factors",
        "Newmark's influence chart and its applications",
        "Westergaard analysis and comparison with Boussinesq analysis",
        "Pressure isobars, vertical stress diagrams and approximate load-spread methods",
        "Immediate elastic settlement and an introduction to settlement calculations",
        "Consolidation principles, oedometer test and Terzaghi's assumptions",
        "Void ratio–pressure and e-log p relationships; compression and recompression indices",
        "Normally consolidated, overconsolidated and underconsolidated soils",
        "Preconsolidation pressure and its determination",
        "Time rate of consolidation: coefficient of consolidation and time factor",
        "Degree of consolidation and settlement calculations at different times",
        "Laboratory determination of Cv using curve-fitting methods",
        "Secondary consolidation, radial drainage and field consolidation considerations",
    ],
    "Unit IV — Shear Strength of Soils": [
        "Shear strength fundamentals; Mohr–Coulomb failure criterion",
        "Cohesion, angle of internal friction and Mohr's circle of stress",
        "Direct shear test: apparatus, procedure, advantages and limitations",
        "Triaxial compression test and interpretation of UU, CU and CD tests",
        "Total and effective stress parameters; pore-pressure measurements",
        "Skempton's pore-pressure parameters and their applications",
        "Unconfined compression test, unconfined compressive strength and sensitivity",
        "Vane shear test and field determination of undrained strength",
        "Shear strength of sands: loose and dense states, dilatancy and critical void ratio",
        "Drained and undrained behaviour of cohesive soils",
        "Stress–strain behaviour, failure envelopes and effective stress paths",
        "Selection of shear-strength parameters for geotechnical design",
    ],
    "Unit V — Earth Pressure and Slope Stability": [
        "Lateral earth pressure: at-rest, active and passive states",
        "Rankine's earth-pressure theory for cohesionless and cohesive soils",
        "Active and passive pressure distributions; tension cracks and critical depth",
        "Earth pressure with surcharge, inclined backfill and submerged backfill",
        "Coulomb's wedge theory and the effect of wall friction",
        "Earth-pressure numerical problems and interpretation of pressure diagrams",
        "Introduction to lateral earth support and braced excavations",
        "Slope stability: types of slopes, failure modes and causes of failure",
        "Infinite slope analysis for dry, submerged and seepage conditions",
        "Finite slopes, planar failure surfaces and method of slices",
        "Circular failure surfaces and Swedish slip-circle method",
        "Ordinary method of slices and introduction to Bishop's simplified method",
        "Taylor's stability number and stability charts",
        "Factor of safety, pore-pressure effects and seismic considerations",
        "Slope-stabilization methods: drainage, grading, retaining structures and reinforcement",
    ],
}


def apply_styles():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

        :root {
            --ink: #17242b;
            --muted: #aab7b9;
            --sand: #e9dfce;
            --orange: #f28c28;
            --teal: #5bc0b5;
        }
        html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
        .stApp {
            background:
                radial-gradient(ellipse at 88% 4%, rgba(91,192,181,.12), transparent 28%),
                radial-gradient(ellipse at 5% 18%, rgba(242,140,40,.12), transparent 30%),
                linear-gradient(145deg, #101b20 0%, #17262c 52%, #101a20 100%);
            color: #edf2ef;
        }
        [data-testid="stHeader"] { background: rgba(16,27,32,.72); }
        [data-testid="stToolbar"] { right: 1rem; }
        .block-container { padding-top: 1.35rem; padding-bottom: 3rem; max-width: 1450px; }

        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #1d2c31 0%, #142126 100%);
            border-right: 1px solid rgba(233,223,206,.12);
        }
        section[data-testid="stSidebar"] * { color: #e7eeea; }
        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
            color: #aebcba;
        }
        .brand-mark {
            display:flex; align-items:center; gap:10px; margin: 2px 0 4px;
            font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:1.18rem;
            color:#f7f1e7;
        }
        .brand-icon {
            display:inline-flex; align-items:center; justify-content:center;
            width:38px; height:38px; border-radius:12px;
            background:linear-gradient(135deg,#f28c28,#d96824);
            box-shadow:0 7px 22px rgba(242,140,40,.24); font-size:1.25rem;
        }
        .hero {
            position:relative; overflow:hidden; padding:2.35rem 2.55rem;
            border:1px solid rgba(233,223,206,.17); border-radius:25px;
            background:
                linear-gradient(105deg, rgba(18,34,39,.97) 0%, rgba(27,48,51,.92) 57%, rgba(35,65,65,.88) 100%);
            box-shadow:0 22px 60px rgba(0,0,0,.24); margin: .25rem 0 1.35rem;
        }
        .hero:before {
            content:""; position:absolute; inset:0; opacity:.24; pointer-events:none;
            background-image:linear-gradient(rgba(233,223,206,.10) 1px, transparent 1px),
                             linear-gradient(90deg, rgba(233,223,206,.10) 1px, transparent 1px);
            background-size:34px 34px;
            mask-image:linear-gradient(90deg,black,transparent 88%);
        }
        .hero:after {
            content:""; position:absolute; width:390px; height:390px; right:-90px; top:-205px;
            border:1px solid rgba(91,192,181,.25); border-radius:50%;
            box-shadow:0 0 0 32px rgba(91,192,181,.035), 0 0 0 66px rgba(91,192,181,.025);
        }
        .hero-content { position:relative; z-index:1; max-width:800px; }
        .eyebrow {
            color:#f3a653; font-size:.72rem; font-weight:800; letter-spacing:.19rem;
            text-transform:uppercase; margin-bottom:.85rem;
        }
        .hero h1 {
            color:#f7f1e7; font-family:'Space Grotesk',sans-serif;
            font-size:clamp(2.15rem,4.5vw,3.7rem); line-height:1.04; margin:0;
            letter-spacing:-.045em;
        }
        .hero h1 span { color:#70d0c3; }
        .hero p { color:#c3d0cb; font-size:1.02rem; max-width:720px; line-height:1.7; margin:1rem 0 0; }
        .hero-tags { display:flex; flex-wrap:wrap; gap:8px; margin-top:1.25rem; }
        .hero-tag {
            color:#dce8e2; border:1px solid rgba(233,223,206,.18);
            background:rgba(255,255,255,.055); border-radius:30px;
            padding:6px 11px; font-size:.75rem; font-weight:600;
        }
        .section-kicker {
            color:#70d0c3; font-size:.72rem; font-weight:800;
            letter-spacing:.16rem; text-transform:uppercase; margin:1.1rem 0 .25rem;
        }
        .section-title {
            color:#f4eee3; font-family:'Space Grotesk',sans-serif;
            font-size:1.45rem; font-weight:700; margin:0 0 .9rem;
        }
        [data-testid="stMetric"] {
            background:linear-gradient(145deg,rgba(35,54,58,.95),rgba(25,42,47,.95));
            border:1px solid rgba(233,223,206,.13); border-radius:17px;
            padding:1rem 1.15rem; box-shadow:0 8px 25px rgba(0,0,0,.12);
        }
        [data-testid="stMetricLabel"] { color:#aebfba !important; }
        [data-testid="stMetricValue"] { color:#f7f1e7 !important; font-family:'Space Grotesk',sans-serif; }
        .stButton > button, .stDownloadButton > button {
            border:1px solid rgba(255,255,255,.08); border-radius:11px;
            background:linear-gradient(110deg,#f28c28,#df7025); color:#18252a;
            font-weight:800; padding:.62rem 1.1rem; transition:all .2s ease;
        }
        .stButton > button:hover, .stDownloadButton > button:hover {
            background:linear-gradient(110deg,#ffad55,#ed8435); color:#142126;
            border-color:#ffb96e; transform:translateY(-1px);
        }
        .stTextInput input, .stSelectbox div[data-baseweb="select"],
        .stTextArea textarea, .stChatInput textarea {
            background:#1c3035 !important; color:#edf2ef !important;
            border-color:rgba(233,223,206,.18) !important; border-radius:10px !important;
        }
        [data-testid="stExpander"] {
            background:rgba(29,48,52,.78); border:1px solid rgba(233,223,206,.14);
            border-radius:14px; margin-bottom:.45rem;
        }
        [data-testid="stChatMessage"] {
            background:rgba(31,51,55,.68); border:1px solid rgba(233,223,206,.10);
            border-radius:15px; padding:.6rem .85rem;
        }
        [data-testid="stChatInput"] {
            background:#1b2d32; border:1px solid rgba(91,192,181,.35); border-radius:15px;
        }
        .info-strip {
            display:flex; align-items:center; gap:10px; padding:12px 15px;
            border:1px solid rgba(91,192,181,.22); border-radius:12px;
            background:rgba(91,192,181,.07); color:#c8d9d3; font-size:.86rem;
            margin:.7rem 0 1rem;
        }
        .soil-layers {
            height:9px; border-radius:20px; margin:1.25rem 0 .25rem;
            background:linear-gradient(90deg,#c18b55 0 19%,#9b6c48 19% 38%,#6d6655 38% 58%,#647e78 58% 78%,#477d79 78% 100%);
            box-shadow:0 4px 16px rgba(0,0,0,.18);
        }
        .small-note { color:#9fb0ad; font-size:.86rem; }
        hr { border-color:rgba(233,223,206,.12) !important; }
        footer {visibility:hidden;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def build_system_prompt(syllabus, unit, topic, answer_style):
    outline = "\n\n".join(
        f"{unit_name}\n" + "\n".join(f"- {item}" for item in topics)
        for unit_name, topics in syllabus.items()
    )

    return f"""
You are {APP_NAME}, an expert and patient Geotechnical Engineering tutor.
You teach according to the app's 2022 Regulation study map.

ACTIVE SYLLABUS:
{outline}

CURRENT SCOPE:
Unit: {unit}
Topic: {topic}
Requested answer format: {answer_style}

Teaching rules:
1. Give technically accurate, exam-ready answers using clear Markdown.
2. Begin with a direct answer, then explain the principle and important details.
3. Define every symbol and use SI units unless the user specifies otherwise.
4. Write equations in LaTeX. For numerical problems use:
   Given → Required → Assumptions → Formula → Substitution → Result → Check.
5. For descriptive answers, include diagram guidance, applications, advantages
   and limitations wherever relevant.
6. For a 2-mark answer, be concise. For a 13/15-mark answer, provide a structured
   long answer with headings, equations and a short conclusion.
7. State assumptions when data are missing. Never invent numerical data.
8. If the question is ambiguous, answer the most likely interpretation and
   mention the assumption.
9. If a question is outside Geotechnical Engineering, briefly redirect the
   student to the relevant subject.
10. Do not claim that the built-in syllabus exactly matches a particular
    university unless that official syllabus has been supplied.
"""


def call_ai(prompt, syllabus, unit, topic, style, ollama_url, model, history=None):
    """Call a local Ollama model directly. No API key is required."""
    messages = [
        {
            "role": "system",
            "content": build_system_prompt(syllabus, unit, topic, style),
        }
    ]
    messages.extend(history or [])
    messages.append({"role": "user", "content": prompt})

    try:
        with st.spinner(f"Malleshwari is preparing your answer with {model}..."):
            response = requests.post(
                f"{ollama_url.rstrip('/')}/api/chat",
                json={
                    "model": model.strip(),
                    "messages": messages,
                    "stream": False,
                    "options": {"temperature": 0.2},
                },
                timeout=300,
            )
            response.raise_for_status()
            data = response.json()
            return data.get("message", {}).get("content", "")

    except requests.exceptions.ConnectionError:
        st.error(
            "Cannot connect to Ollama. Make sure Ollama is running "
            "and try: ollama serve"
        )
        return None
    except requests.exceptions.Timeout:
        st.error("The local model took too long to respond. Please try again.")
        return None
    except requests.exceptions.HTTPError as exc:
        detail = exc.response.text[:600] if exc.response is not None else str(exc)
        st.error(f"Ollama request failed: {detail}")
        return None
    except Exception as exc:
        st.error(f"AI request failed: {str(exc)[:600]}")
        return None


def validate_syllabus(data):
    return (
        isinstance(data, dict)
        and bool(data)
        and all(
            isinstance(unit, str)
            and isinstance(topics, list)
            and all(isinstance(topic, str) for topic in topics)
            for unit, topics in data.items()
        )
    )


apply_styles()
st.session_state.setdefault("chat", [])
st.session_state.setdefault("exam", "")

# ----------------------------- Sidebar -----------------------------
with st.sidebar:
    st.markdown(
        '<div class="brand-mark"><span class="brand-icon">🏗️</span>'
        '<span>MALLESHWARI<br><small style="color:#70d0c3;font-size:.68rem;letter-spacing:.12rem;">CIVIL AI STUDIO</small></span></div>',
        unsafe_allow_html=True,
    )
    st.caption("GROUND ENGINEERING • LEARNING WORKSPACE")

    page = st.radio(
        "Workspace",
        ["AI Tutor", "Syllabus Explorer", "Exam Generator"],
    )

    st.divider()
    st.markdown("### Local AI connection")
    st.caption("Runs through Ollama on your computer. No API key or cloud account.")

    ollama_url = st.text_input(
        "Ollama URL",
        value=os.getenv("OLLAMA_HOST", "http://localhost:11434"),
        help="Default Ollama address. Keep this unless Ollama uses another host.",
    )
    model = st.text_input(
        "Ollama model",
        value=os.getenv("OLLAMA_MODEL", "qwen2.5-coder:3b"),
        help="Enter the exact model name shown by the command: ollama list",
    )

    if st.button("Test Ollama connection", use_container_width=True):
        try:
            check = requests.get(f"{ollama_url.rstrip('/')}/api/tags", timeout=10)
            check.raise_for_status()
            available = [item.get("name", "") for item in check.json().get("models", [])]
            if model.strip() in available:
                st.success(f"Connected. Model '{model}' is available.")
            else:
                st.warning(
                    f"Ollama is running, but '{model}' was not found. "
                    f"Available models: {', '.join(available) or 'none'}"
                )
        except Exception as exc:
            st.error(f"Could not reach Ollama: {exc}")

    st.divider()
    st.markdown("### Official syllabus")
    uploaded_syllabus = st.file_uploader(
        "Upload syllabus JSON",
        type=["json"],
        help='Format: {"Unit name": ["Topic 1", "Topic 2"]}',
    )

    if st.button("Clear conversation", use_container_width=True):
        st.session_state.chat = []
        st.rerun()

syllabus = DEFAULT_SYLLABUS

if uploaded_syllabus is not None:
    try:
        candidate = json.loads(uploaded_syllabus.getvalue().decode("utf-8"))
        if not validate_syllabus(candidate):
            raise ValueError("Each unit must map to a list of topic strings.")
        syllabus = candidate
        st.sidebar.success("Official syllabus loaded.")
    except Exception as exc:
        st.sidebar.error(f"Invalid syllabus: {exc}")

# ----------------------------- Header -----------------------------
st.markdown(
    """
    <div class="hero">
      <div class="hero-content">
        <div class="eyebrow">CIVIL ENGINEERING • SOIL MECHANICS • FOUNDATIONS</div>
        <h1>Build your knowledge.<br><span>Ground it in engineering.</span></h1>
        <p>
          Meet Malleshwari — your local AI study companion for geotechnical concepts,
          worked numericals, exam preparation and clear engineering explanations.
        </p>
        <div class="hero-tags">
          <span class="hero-tag">⌁ Soil mechanics</span>
          <span class="hero-tag">▦ Foundation engineering</span>
          <span class="hero-tag">◈ Exam-ready learning</span>
          <span class="hero-tag">● Powered by local Ollama</span>
        </div>
      </div>
    </div>
    <div class="soil-layers"></div>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="section-kicker">YOUR ENGINEERING WORKSPACE</div><div class="section-title">Learning dashboard</div>', unsafe_allow_html=True)

metric1, metric2, metric3 = st.columns(3)
metric1.metric("Study modules", len(syllabus))
metric2.metric("Engineering topics", sum(len(x) for x in syllabus.values()))
metric3.metric("Learning tools", "Tutor • Syllabus • Exams")

st.markdown(
    '<div class="info-strip">🦺 <span><b>Site note:</b> The built-in 2022 Regulation study map is a comprehensive default. '
    'Upload your official syllabus JSON to align the workspace with your university.</span></div>',
    unsafe_allow_html=True,
)

# ----------------------------- AI Tutor -----------------------------
if page == "AI Tutor":
    st.markdown('<div class="section-kicker">ASK • UNDERSTAND • APPLY</div><div class="section-title">Geotechnical AI Tutor</div>', unsafe_allow_html=True)
    st.caption("Choose your unit and answer format, then ask Malleshwari a question.")

    col1, col2, col3 = st.columns([1.2, 1.2, 0.8])

    with col1:
        unit = st.selectbox("Unit", ["All units"] + list(syllabus))

    available_topics = [] if unit == "All units" else syllabus[unit]

    with col2:
        topic = st.selectbox(
            "Inner topic",
            ["All topics in selected scope"] + available_topics,
        )

    with col3:
        style = st.selectbox(
            "Answer style",
            [
                "Automatic",
                "2-mark answer",
                "13/15-mark answer",
                "Step-by-step numerical",
                "Simple explanation",
                "Short revision notes",
                "Viva voce",
            ],
        )

    for message in st.session_state.chat:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input(
        "Example: Explain Terzaghi's consolidation theory and solve a numerical"
    )

    if question:
        st.session_state.chat.append({"role": "user", "content": question})

        with st.chat_message("user"):
            st.markdown(question)

        previous_messages = st.session_state.chat[:-1][-6:]

        with st.chat_message("assistant"):
            answer = call_ai(
                question,
                syllabus,
                unit,
                topic,
                style,
                ollama_url,
                model,
                history=previous_messages,
            )
            if answer:
                st.markdown(answer)

        if answer:
            st.session_state.chat.append(
                {"role": "assistant", "content": answer}
            )

    if st.session_state.chat:
        transcript = "\n\n".join(
            f"{m['role'].upper()}:\n{m['content']}"
            for m in st.session_state.chat
        )
        st.download_button(
            "Download conversation",
            transcript,
            file_name="malleshwari_geotech_chat.md",
            mime="text/markdown",
        )

# ----------------------------- Syllabus -----------------------------
elif page == "Syllabus Explorer":
    st.markdown('<div class="section-kicker">YOUR COURSE BLUEPRINT</div><div class="section-title">Syllabus Explorer</div>', unsafe_allow_html=True)
    st.caption("Explore the study map unit by unit and download the active syllabus.")

    st.download_button(
        "Download active syllabus",
        json.dumps(syllabus, indent=2),
        file_name="geotechnical_2022_syllabus.json",
        mime="application/json",
    )

    for index, (unit_name, topics) in enumerate(syllabus.items()):
        with st.expander(unit_name, expanded=index == 0):
            for topic_number, topic_name in enumerate(topics, start=1):
                st.markdown(f"**{topic_number:02d}.** {topic_name}")

    st.info(
        "Open AI Tutor, select a unit and inner topic, and ask for an "
        "explanation, numerical, short notes or an exam-ready answer."
    )

# ----------------------------- Exam Generator -----------------------------
else:
    st.markdown('<div class="section-kicker">TEST YOUR UNDERSTANDING</div><div class="section-title">Exam Paper Generator</div>', unsafe_allow_html=True)
    st.caption("Create a practice set with optional answers, equations and marking hints.")

    col1, col2, col3 = st.columns(3)

    with col1:
        exam_unit = st.selectbox(
            "Examination scope",
            ["Complete syllabus"] + list(syllabus),
        )

    with col2:
        marks = st.selectbox(
            "Question type",
            ["Mixed", "2 marks", "5 marks", "13/15 marks"],
        )

    with col3:
        count = st.slider("Number of questions", 3, 20, 8)

    include_answers = st.checkbox("Include answer key and marking hints", True)

    if st.button("Generate practice set", type="primary"):
        prompt = f"""
Create {count} original Geotechnical Engineering practice questions.
Scope: {exam_unit}
Question type: {marks}
Include numerical questions where appropriate.
Avoid repeating the same concept.
{"Include a concise answer key, important equations and marking hints."
 if include_answers else "Do not include answers."}
"""
        result = call_ai(
            prompt,
            syllabus,
            exam_unit,
            "All relevant inner topics",
            "University examination practice",
            ollama_url,
            model,
        )
        if result:
            st.session_state.exam = result

    if st.session_state.exam:
        st.markdown(st.session_state.exam)
        st.download_button(
            "Download practice set",
            st.session_state.exam,
            file_name="malleshwari_geotech_practice.md",
            mime="text/markdown",
        )

st.divider()
st.caption(
    f"{APP_NAME} • Verify regulation-specific syllabus details and design "
    "calculations with your prescribed textbook and official university syllabus."
)