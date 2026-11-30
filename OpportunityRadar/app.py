import base64
import hashlib
import html
import os

import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BG_IMAGE_PATH = os.path.join(BASE_DIR, "assets", "bg_for_nav_bar.jpg")
API_URL = "https://api.olostep.com/v1/searches"

st.set_page_config(
    page_title="Opportunity Radar",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- PAGE REGISTRY ----------
# key -> (label, category sent to the search, short description)
PAGES = {
    "dashboard": ("Dashboard", None, "Your starting point."),
    "opportunities": ("Opportunities", "All Opportunities", "Search across every category."),
    "internships": ("Internships", "Internships", "Student and early-career internships."),
    "hackathons": ("Hackathons", "Hackathons", "Competitions, build weekends and challenges."),
    "opensource": ("Open Source", "Open Source Programs", "Mentorship and contribution programs."),
    "jobs": ("Entry-level Jobs", "Entry-level Jobs", "Graduate and junior roles."),
    "saved": ("Saved", None, "Opportunities you bookmarked."),
    "about": ("About", None, "How Opportunity Radar works."),
}

CATEGORY_OPTIONS = [
    "All Opportunities",
    "Internships",
    "Hackathons",
    "Open Source Programs",
    "Entry-level Jobs",
]

# ---------- SESSION STATE ----------
st.session_state.setdefault("page", "dashboard")
st.session_state.setdefault("saved", {})
st.session_state.setdefault("results", {})
st.session_state.setdefault("recent", [])


def go(page_key: str):
    st.session_state["page"] = page_key


# ---------- ASSETS ----------
@st.cache_resource
def load_bg_image() -> str:
    """Return the banner image as a base64 data URI, or '' if it is missing."""
    try:
        with open(BG_IMAGE_PATH, "rb") as f:
            encoded = base64.b64encode(f.read()).decode()
        return f"data:image/jpeg;base64,{encoded}"
    except OSError:
        return ""


BG_URI = load_bg_image()
BANNER_BG = (
    f"url('{BG_URI}')"
    if BG_URI
    else "linear-gradient(120deg, #f08bb4, #b06be0, #7a4df2)"
)

# ---------- DESIGN ----------
st.markdown(
    f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Dancing+Script:wght@600;700&display=swap');

:root {{
    --navy: #14102b;
    --navy-2: #1d1840;
    --violet: #6d3df5;
    --magenta: #c545d8;
    --ink: #1a1633;
    --muted: #6b6785;
    --line: #e7e5f2;
    --surface: #ffffff;
    --canvas: #f4f4fa;
}}

html, body, [class*="css"] {{
    font-family: 'Inter', sans-serif;
}}

.stApp {{
    background: var(--canvas);
    color: var(--ink);
}}

header[data-testid="stHeader"] {{ background: transparent; }}
footer {{ visibility: hidden; }}
#MainMenu {{ visibility: hidden; }}

.block-container {{
    max-width: 1180px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}}

/* ----- Sidebar ----- */
section[data-testid="stSidebar"] {{
    background:
        linear-gradient(180deg, rgba(20, 16, 43, 0.55) 0%, rgba(20, 16, 43, 0.94) 38%, #14102b 100%),
        {BANNER_BG};
    background-size: cover;
    background-position: center top;
    border-right: none;
}}
section[data-testid="stSidebar"] * {{
    color: #e9e7f7;
}}
.brand {{
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 18px 16px;
    margin-bottom: 14px;
    border-radius: 16px;
    background: linear-gradient(rgba(20, 16, 43, 0.25), rgba(20, 16, 43, 0.45)), {BANNER_BG};
    background-size: cover;
    background-position: center;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.25);
}}
.brand-name {{
    font-family: 'Dancing Script', cursive;
    font-size: 30px;
    font-weight: 700;
    line-height: 1;
    color: #ffffff;
}}
.nav-label {{
    font-size: 12px;
    font-weight: 600;
    letter-spacing: .04em;
    color: #8c88ad !important;
    margin: 18px 0 6px 6px;
}}

section[data-testid="stSidebar"] div.stButton > button {{
    width: 100%;
    justify-content: flex-start;
    text-align: left;
    background: transparent;
    border: none;
    border-radius: 12px;
    padding: 0.62rem 0.9rem;
    font-weight: 600;
    font-size: 15px;
    color: #e9e7f7;
    box-shadow: none;
}}
section[data-testid="stSidebar"] div.stButton > button:hover {{
    background: rgba(255, 255, 255, 0.08);
    color: #ffffff;
}}
section[data-testid="stSidebar"] div.stButton > button[kind="primary"],
section[data-testid="stSidebar"] div.stButton > button[data-testid="stBaseButton-primary"] {{
    background: linear-gradient(90deg, var(--violet), var(--magenta));
    color: #ffffff;
}}
section[data-testid="stSidebar"] div.stButton > button p {{
    text-align: left;
}}

/* ----- Top bar ----- */
.topbar {{
    background: {BANNER_BG};
    background-size: cover;
    background-position: center;
    border-radius: 16px;
    padding: 16px 24px;
    margin-bottom: 18px;
    display: flex;
    align-items: center;
    justify-content: space-between;
}}
.topbar-title {{
    font-size: 22px;
    font-weight: 700;
    color: #ffffff;
    text-shadow: 0 1px 8px rgba(40, 10, 80, 0.35);
}}
.topbar-sub {{
    font-size: 13px;
    color: rgba(255, 255, 255, 0.92);
}}

/* ----- Hero ----- */
.hero {{
    background: {BANNER_BG};
    background-size: cover;
    background-position: center;
    border-radius: 22px;
    padding: 54px 48px 44px 48px;
    margin-bottom: 22px;
    position: relative;
    overflow: hidden;
}}
.hero h1 {{
    font-family: 'Dancing Script', cursive;
    font-size: 66px;
    font-weight: 700;
    line-height: 1.05;
    color: #ffffff;
    margin: 0 0 14px 0;
    padding: 0;
    text-shadow: 0 2px 14px rgba(60, 20, 110, 0.35);
}}
.hero p {{
    color: #ffffff;
    font-size: 17px;
    line-height: 1.55;
    max-width: 620px;
    margin: 0;
    text-shadow: 0 1px 8px rgba(60, 20, 110, 0.35);
}}

/* ----- Search panel ----- */
div[data-testid="stForm"] {{
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 18px;
    padding: 22px 24px 8px 24px;
    box-shadow: 0 8px 28px rgba(40, 20, 90, 0.08);
}}
.stTextInput input, .stSelectbox div[data-baseweb="select"] > div {{
    border-radius: 10px;
}}
.stTextInput label, .stSelectbox label {{
    font-weight: 600;
    color: var(--muted);
}}

/* ----- Buttons in main area ----- */
[data-testid="stMain"] div.stButton > button,
div[data-testid="stFormSubmitButton"] > button {{
    border-radius: 12px;
    font-weight: 700;
    min-height: 46px;
    border: 1px solid var(--line);
    background: #ffffff !important;
    color: var(--ink) !important;
}}
[data-testid="stMain"] div.stButton > button p,
[data-testid="stMain"] div.stButton > button span,
div[data-testid="stFormSubmitButton"] > button p {{
    color: inherit !important;
    font-weight: 700;
}}
[data-testid="stMain"] div.stButton > button:hover {{
    border-color: var(--violet);
    background: #f1ecff !important;
    color: var(--violet) !important;
}}
div[data-testid="stFormSubmitButton"] > button,
[data-testid="stMain"] div.stButton > button[kind="primary"],
[data-testid="stMain"] div.stButton > button[data-testid="stBaseButton-primary"] {{
    background: linear-gradient(90deg, var(--violet), var(--magenta)) !important;
    color: #ffffff !important;
    border: none;
}}
div[data-testid="stFormSubmitButton"] > button:hover {{
    filter: brightness(1.08);
    color: #ffffff !important;
}}

/* ----- Cards ----- */
.card {{
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 20px 22px;
    margin: 12px 0 8px 0;
}}
.card h3 {{
    font-size: 18px;
    font-weight: 700;
    color: var(--ink);
    margin: 0 0 8px 0;
    padding: 0;
}}
.card p {{
    color: var(--muted);
    font-size: 14.5px;
    line-height: 1.55;
    margin: 0 0 12px 0;
}}
.card a {{
    color: var(--violet);
    font-weight: 600;
    text-decoration: none;
}}
.card a:hover {{ text-decoration: underline; }}
.domain {{
    display: inline-block;
    background: #efeafe;
    color: var(--violet);
    border-radius: 8px;
    padding: 3px 10px;
    font-size: 12px;
    font-weight: 600;
    margin-bottom: 10px;
}}

.tile {{
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 20px 22px 14px 22px;
    margin-bottom: 10px;
    height: 128px;
    box-sizing: border-box;
    overflow: hidden;
}}
.tile h4 {{
    margin: 0 0 6px 0;
    font-size: 17px;
    font-weight: 700;
    color: var(--ink);
}}
.tile p {{
    margin: 0;
    font-size: 14px;
    color: var(--muted);
}}

.section-title {{
    font-size: 22px;
    font-weight: 700;
    color: var(--ink);
    margin: 26px 0 6px 0;
}}
.stat {{
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 14px;
    padding: 16px 20px;
}}
.stat b {{ font-size: 26px; display: block; color: var(--ink); }}
.stat span {{ font-size: 13px; color: var(--muted); }}

.site-footer {{
    text-align: center;
    color: #9a96b5;
    font-size: 13px;
    padding: 28px 0 4px 0;
}}
</style>
""",
    unsafe_allow_html=True,
)


# ---------- SIDEBAR (navigation) ----------
RADAR_SVG = """
<svg width="40" height="40" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
  <circle cx="20" cy="20" r="18" stroke="#8b6cf6" stroke-width="2"/>
  <circle cx="20" cy="20" r="11" stroke="#c545d8" stroke-width="2"/>
  <circle cx="20" cy="20" r="3.5" fill="#ffffff"/>
  <path d="M20 20 L33 9" stroke="#ffffff" stroke-width="2" stroke-linecap="round"/>
</svg>
"""

with st.sidebar:
    st.markdown(
        f'<div class="brand">{RADAR_SVG}<div class="brand-name">Opportunity Radar</div></div>',
        unsafe_allow_html=True,
    )

    def nav_button(key: str):
        label = PAGES[key][0]
        if key == "saved":
            label = f"Saved ({len(st.session_state['saved'])})"
        st.button(
            label,
            key=f"nav_{key}",
            use_container_width=True,
            type="primary" if st.session_state["page"] == key else "secondary",
            on_click=go,
            args=(key,),
        )

    nav_button("dashboard")

    st.markdown('<div class="nav-label">Discover</div>', unsafe_allow_html=True)
    for k in ("opportunities", "internships", "hackathons", "opensource", "jobs"):
        nav_button(k)

    st.markdown('<div class="nav-label">Library</div>', unsafe_allow_html=True)
    nav_button("saved")
    nav_button("about")

    st.markdown("<br>", unsafe_allow_html=True)
    st.caption("Powered by Olostep")


# ---------- SHARED HELPERS ----------
def topbar(page_key: str):
    label, _, desc = PAGES[page_key]
    st.markdown(
        f"""
        <div class="topbar">
            <div>
                <div class="topbar-title">{html.escape(label)}</div>
                <div class="topbar-sub">{html.escape(desc)}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def footer():
    st.markdown(
        '<div class="site-footer">Opportunity Radar &middot; Discover. Explore. Apply.'
        "<br>Powered by Olostep</div>",
        unsafe_allow_html=True,
    )


def fetch_opportunities(query: str, category: str, location: str):
    """Call the Olostep Search API and return a list of result dicts."""
    api_key = os.getenv("OLOSTEP_API_KEY")
    if not api_key:
        raise RuntimeError("API key missing. Add OLOSTEP_API_KEY to your .env file.")

    category_text = "" if category == "All Opportunities" else category
    search_query = (
        f"{query} {category_text} in {location}. "
        "Find current opportunities and prioritize official application pages. "
        "Include eligibility, deadlines and direct application links where available."
    )

    response = requests.post(
        API_URL,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={"query": search_query, "limit": 10},
        timeout=60,
    )
    try:
        response.raise_for_status()
    except requests.exceptions.HTTPError as error:
        raise RuntimeError(f"Olostep API error: {error}\n{response.text[:500]}")

    data = response.json()
    return data.get("result", {}).get("links", [])


def domain_of(url: str) -> str:
    try:
        return url.split("//", 1)[1].split("/", 1)[0].replace("www.", "")
    except IndexError:
        return ""


def result_id(item: dict) -> str:
    raw = item.get("url") or item.get("title") or ""
    return hashlib.md5(raw.encode()).hexdigest()[:12]


def render_result_card(item: dict, scope: str):
    title = html.escape(item.get("title") or "Untitled")
    description = html.escape(
        item.get("description") or "Visit the original source for details."
    )
    url = item.get("url", "")
    rid = result_id(item)
    is_saved = url in st.session_state["saved"]

    link_html = ""
    domain_html = ""
    if url.startswith(("https://", "http://")):
        safe_url = html.escape(url, quote=True)
        link_html = (
            f'<a href="{safe_url}" target="_blank" rel="noopener noreferrer">'
            "View original source</a>"
        )
        domain_html = f'<span class="domain">{html.escape(domain_of(url))}</span><br>'

    st.markdown(
        f'<div class="card">{domain_html}<h3>{title}</h3><p>{description}</p>{link_html}</div>',
        unsafe_allow_html=True,
    )

    def toggle():
        if url in st.session_state["saved"]:
            del st.session_state["saved"][url]
        else:
            st.session_state["saved"][url] = item

    st.button(
        "Remove from saved" if is_saved else "Save",
        key=f"save_{scope}_{rid}",
        on_click=toggle,
    )


# ---------- PAGES ----------
def page_dashboard():
    st.markdown(
        """
        <div class="hero">
            <h1>Find your next big opportunity.</h1>
            <p>Discover internships, hackathons, open-source programs and entry-level
            jobs using live web search powered by Olostep.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(
            f'<div class="stat"><b>{len(st.session_state["saved"])}</b><span>Saved opportunities</span></div>',
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f'<div class="stat"><b>{len(st.session_state["recent"])}</b><span>Searches this session</span></div>',
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            '<div class="stat"><b>Live</b><span>Results from the open web</span></div>',
            unsafe_allow_html=True,
        )

    st.markdown('<div class="section-title">Browse by category</div>', unsafe_allow_html=True)

    tiles = ["internships", "hackathons", "opensource", "jobs"]
    cols = st.columns(len(tiles))
    for col, key in zip(cols, tiles):
        label, _, desc = PAGES[key]
        with col:
            st.markdown(
                f'<div class="tile"><h4>{html.escape(label)}</h4><p>{html.escape(desc)}</p></div>',
                unsafe_allow_html=True,
            )
            st.button(
                f"Open {label}",
                key=f"tile_{key}",
                use_container_width=True,
                on_click=go,
                args=(key,),
            )

    st.markdown('<div class="section-title">Recent searches</div>', unsafe_allow_html=True)
    if not st.session_state["recent"]:
        st.caption("No searches yet. Open a category above to get started.")
    else:
        for entry in reversed(st.session_state["recent"][-5:]):
            st.markdown(
                f'<div class="card" style="margin:6px 0"><p style="margin:0">'
                f'<b>{html.escape(entry["label"])}</b> &middot; '
                f'{html.escape(entry["location"])}</p></div>',
                unsafe_allow_html=True,
            )

    footer()


def page_search(page_key: str):
    label, preset_category, _ = PAGES[page_key]
    topbar(page_key)

    with st.form(key=f"form_{page_key}"):
        query = st.text_input(
            "What are you looking for?",
            placeholder="e.g. Python internships for students in India 2026",
            key=f"query_{page_key}",
        )

        col_a, col_b = st.columns(2)
        with col_a:
            if page_key == "opportunities":
                category = st.selectbox(
                    "Category", CATEGORY_OPTIONS, key=f"cat_{page_key}"
                )
            else:
                category = preset_category
                st.selectbox(
                    "Category",
                    [preset_category],
                    disabled=True,
                    key=f"cat_{page_key}",
                )
        with col_b:
            location = st.text_input(
                "Preferred location", value="India", key=f"loc_{page_key}"
            )

        submitted = st.form_submit_button(
            "Search Live Opportunities", use_container_width=True
        )

    if submitted:
        if page_key == "opportunities" and not query.strip():
            st.warning("Enter what you want to discover.")
        else:
            effective_query = query.strip() or "current opportunities"
            with st.spinner("Olostep is researching the live web..."):
                try:
                    results = fetch_opportunities(effective_query, category, location)
                    st.session_state["results"][page_key] = results
                    st.session_state["recent"].append(
                        {
                            "label": query.strip() or label,
                            "location": location,
                        }
                    )
                except RuntimeError as error:
                    st.error(str(error))
                except requests.exceptions.RequestException as error:
                    st.error(f"Connection error: {error}")
                except ValueError:
                    st.error("Could not understand the API response.")

    results = st.session_state["results"].get(page_key)
    if results is not None:
        if not results:
            st.info("No results found. Try a different search query.")
        else:
            st.markdown(
                f'<div class="section-title">{len(results)} results</div>',
                unsafe_allow_html=True,
            )
            for item in results:
                render_result_card(item, scope=page_key)
            st.caption(
                "Results discovered using the Olostep Search API. "
                "Verify deadlines and eligibility on the original websites."
            )
    else:
        st.caption("Run a search to see live results here.")

    footer()


def page_saved():
    topbar("saved")
    saved = list(st.session_state["saved"].values())
    if not saved:
        st.info("Nothing saved yet. Use the Save button on any result to keep it here.")
        st.button(
            "Find opportunities",
            type="primary",
            on_click=go,
            args=("opportunities",),
        )
    else:
        for item in saved:
            render_result_card(item, scope="saved")
    footer()


def page_about():
    topbar("about")
    st.markdown(
        """
        <div class="card">
            <h3>What Opportunity Radar does</h3>
            <p>Opportunity Radar searches the live web for internships, hackathons,
            open-source programs and entry-level jobs, and prioritizes official
            application pages, eligibility details and deadlines.</p>
        </div>
        <div class="card">
            <h3>How to use it</h3>
            <p>Pick a category from the sidebar, describe what you want, set a location
            and run the search. Save the results you like and review them any time
            from the Saved page.</p>
        </div>
        <div class="card">
            <h3>Good to know</h3>
            <p>Results come from the Olostep Search API. Always confirm deadlines and
            eligibility on the original website before applying.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    footer()


# ---------- ROUTER ----------
current = st.session_state["page"]

if current == "dashboard":
    page_dashboard()
elif current == "saved":
    page_saved()
elif current == "about":
    page_about()
else:
    page_search(current)