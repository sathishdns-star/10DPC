import ast
import html
import operator

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Arithmetic Prism", page_icon="🔷", layout="centered")

# ---------- Fonts ----------
# Load Google Fonts into the page head directly. A <style>@import</style> inside
# st.markdown is often ignored by Streamlit, which is why the fonts did not appear.
components.html(
    """
    <script>
    (function () {
      var doc = window.parent.document;
      if (doc.getElementById("arith-fonts")) return;
      var link = doc.createElement("link");
      link.id = "arith-fonts";
      link.rel = "stylesheet";
      link.href = "https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap";
      doc.head.appendChild(link);
    })();
    </script>
    """,
    height=0,
)

# ---------- Look and feel ----------
# Lighter palette: soft lilac to peach background, frosted white glass cards,
# deep ink text for strong contrast. Fraunces for the title and answers,
# Inter for the interface, JetBrains Mono for the questions.
INK = "#201c3f"
INK_SOFT = "#4d4875"

STYLE = f"""
<style>
.stApp {{
    background:
        radial-gradient(900px 560px at 0% 0%, #c9bdff 0%, transparent 60%),
        radial-gradient(860px 560px at 100% 15%, #ffd3e6 0%, transparent 55%),
        linear-gradient(165deg, #e9e4ff 0%, #f6e9f3 55%, #fde8dc 100%);
    background-attachment: fixed;
}}

/* Text: keep every interface string in Inter with ink colour */
.stApp p, .stApp label, .stApp h2, .stApp h3,
[data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] p,
[data-testid="stMarkdownContainer"] p {{
    font-family: 'Inter', system-ui, -apple-system, sans-serif;
    color: {INK} !important;
}}
[data-testid="stCaptionContainer"] {{ color: {INK_SOFT} !important; }}

/* Title block */
.stApp h1.hero {{
    font-family: 'Fraunces', Georgia, 'Times New Roman', serif !important;
    font-weight: 600 !important;
    font-size: 3.1rem !important;
    line-height: 1.05 !important;
    letter-spacing: -0.02em !important;
    color: {INK} !important;
    margin: 0.75rem 0 0.35rem 0 !important;
}}
.lede {{
    font-family: 'Inter', system-ui, sans-serif;
    font-size: 1.02rem;
    color: {INK_SOFT} !important;
    margin: 0 0 1.75rem 0;
}}

/* Glass cards */
[data-testid="stVerticalBlockBorderWrapper"] {{
    background: rgba(255, 255, 255, 0.42);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid rgba(255, 255, 255, 0.8) !important;
    border-radius: 24px !important;
    box-shadow: 0 18px 50px rgba(74, 56, 140, 0.14);
    padding: 0.6rem 0.9rem;
    margin-bottom: 1.1rem;
}}

/* Number and text boxes: bright panels with ink text */
[data-baseweb="input"], [data-baseweb="textarea"] {{
    background-color: rgba(255, 255, 255, 0.95) !important;
    border-radius: 14px !important;
}}
input, textarea {{
    background: transparent !important;
    color: {INK} !important;
    -webkit-text-fill-color: {INK} !important;
    font-family: 'Inter', system-ui, sans-serif !important;
}}

/* Topic chips */
[data-testid^="stBaseButton-pills"] {{
    background: rgba(255, 255, 255, 0.7) !important;
    border: 1px solid rgba(74, 56, 140, 0.22) !important;
    border-radius: 999px !important;
    padding: 0.35rem 1rem !important;
}}
[data-testid^="stBaseButton-pills"] p,
[data-testid^="stBaseButton-pills"] span {{
    color: {INK} !important;
    font-family: 'Inter', system-ui, sans-serif !important;
    font-weight: 500 !important;
}}
[data-testid="stBaseButton-pillsActive"] {{
    background: {INK} !important;
    border-color: {INK} !important;
}}
[data-testid="stBaseButton-pillsActive"] p,
[data-testid="stBaseButton-pillsActive"] span {{
    color: #ffffff !important;
}}

/* Multiselect tags */
[data-baseweb="tag"] {{
    background-color: {INK} !important;
    border-radius: 999px !important;
}}
[data-baseweb="tag"] span {{
    color: #ffffff !important;
}}

/* Expander: glass header, ink text */
[data-testid="stExpander"] details {{
    background: rgba(255, 255, 255, 0.55) !important;
    border: 1px solid rgba(255, 255, 255, 0.85) !important;
    border-radius: 16px !important;
}}
[data-testid="stExpander"] summary {{
    background: transparent !important;
}}
[data-testid="stExpander"] summary p {{
    color: {INK} !important;
    font-weight: 500;
}}

/* Results table: expression | answer */
.table-head, .row {{
    display: grid;
    grid-template-columns: 3fr 2fr;
    gap: 16px;
    align-items: center;
    padding: 14px 6px;
}}
.table-head {{
    font-family: 'Inter', system-ui, sans-serif;
    color: {INK_SOFT};
    font-size: 0.85rem;
    font-weight: 500;
    border-bottom: 1px solid rgba(74, 56, 140, 0.18);
}}
.row {{
    border-bottom: 1px solid rgba(74, 56, 140, 0.1);
}}
.row:last-child {{ border-bottom: none; }}
.expr {{
    font-family: 'JetBrains Mono', ui-monospace, monospace;
    font-size: 0.95rem;
    color: {INK};
    overflow-wrap: anywhere;
}}
.res {{
    font-family: 'Fraunces', Georgia, serif;
    font-size: 1.6rem;
    font-weight: 600;
    font-variant-numeric: lining-nums tabular-nums;
    text-align: right;
    color: {INK};
    overflow-wrap: anywhere;
}}
.res.err {{
    font-family: 'Inter', system-ui, sans-serif;
    font-size: 0.92rem;
    font-weight: 500;
    text-align: right;
    color: #9b2c4a;
}}
.empty {{
    font-family: 'Inter', system-ui, sans-serif;
    color: {INK_SOFT};
    padding: 1rem 0.5rem;
}}
</style>
"""
st.markdown(STYLE, unsafe_allow_html=True)

# ---------- Maths engine (safe: only numbers, X/Y/Z, operators, comparisons, and/or/not, if/else) ----------
BINARY_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

COMPARE_OPS = {
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
}

MAX_EXPONENT = 1000  # stops huge powers such as 9 ** 9 ** 9 from freezing the page


def evaluate(node, values):
    """Evaluate a parsed equation. Allowed: numbers, text, X/Y/Z, arithmetic,
    comparisons, and, or, not, if/else and brackets."""
    if isinstance(node, ast.Expression):
        return evaluate(node.body, values)

    if isinstance(node, ast.BinOp) and type(node.op) in BINARY_OPS:
        left = evaluate(node.left, values)
        right = evaluate(node.right, values)
        if isinstance(node.op, ast.Pow) and abs(right) > MAX_EXPONENT:
            raise ValueError("Exponent is too large.")
        return BINARY_OPS[type(node.op)](left, right)

    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        return not evaluate(node.operand, values)

    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        sign = 1 if isinstance(node.op, ast.UAdd) else -1
        return sign * evaluate(node.operand, values)

    if isinstance(node, ast.Compare):
        left = evaluate(node.left, values)
        for op, comparator in zip(node.ops, node.comparators):
            if type(op) not in COMPARE_OPS:
                raise ValueError("That comparison is not allowed.")
            right = evaluate(comparator, values)
            if not COMPARE_OPS[type(op)](left, right):
                return False
            left = right
        return True

    if isinstance(node, ast.BoolOp):
        result = None
        for part in node.values:
            result = evaluate(part, values)
            if isinstance(node.op, ast.And) and not result:
                return result
            if isinstance(node.op, ast.Or) and result:
                return result
        return result

    if isinstance(node, ast.IfExp):
        if evaluate(node.test, values):
            return evaluate(node.body, values)
        return evaluate(node.orelse, values)

    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float, bool, str)):
        return node.value

    if isinstance(node, ast.Name) and node.id in values:
        return values[node.id]

    raise ValueError("Use only X, Y, Z, numbers, text, + - * / // % **, comparisons, and/or/not, if/else, and ( ).")


# ---------- Preset questions, grouped by topic ----------
PRESETS = {
    "Basics": ["X + Y", "X - Y", "X * Y", "X / Y", "X // Y", "X % Y", "X ** 2"],
    "Combined": ["(X + Y) * Z", "X + Y * Z", "(X + Y) // Z", "(X + Y) % Z"],
    "Logic": ["X > Y and Z != 0", "X > 10 or Y > 10", "not (X > Y)"],
    "If / else": [
        "'big' if X > 10 else 'small'",
        "'big' if X > 10 else 'medium' if X > 5 else 'small'",
    ],
}

# ---------- Page ----------
st.markdown('<h1 class="hero">Arithmetic Prism</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="lede">Pick a question. The answer appears on the right.</p>',
    unsafe_allow_html=True,
)

with st.container(border=True):
    col_x, col_y, col_z = st.columns(3)
    with col_x:
        x = st.number_input("X", value=5)
    with col_y:
        y = st.number_input("Y", value=7)
    with col_z:
        z = st.number_input("Z", value=3)

with st.container(border=True):
    topic = st.pills("Topic", list(PRESETS.keys()), default="Basics") or "Basics"
    options = PRESETS[topic]
    chosen = st.multiselect(
        "Questions",
        options,
        default=options[:3],
        key=f"picked_{topic}",
    )
    with st.expander("Write your own question"):
        custom_text = st.text_area(
            "One question per line",
            placeholder="e.g. X > Y and Z != 0",
            height=100,
            label_visibility="collapsed",
        )

custom = [line.strip() for line in custom_text.splitlines() if line.strip()]
expressions = chosen + custom
values = {"X": x, "Y": y, "Z": z}


def result_row(expr, text, is_error=False):
    cls = "res err" if is_error else "res"
    return (
        f'<div class="row">'
        f'<div class="expr">{html.escape(expr)}</div>'
        f'<div class="{cls}">{html.escape(text)}</div>'
        f"</div>"
    )


rows_html = []
for expr in expressions:
    try:
        tree = ast.parse(expr, mode="eval")
        value = evaluate(tree, values)
        if isinstance(value, bool):
            text = str(value)  # True / False stay as they are
        elif isinstance(value, (int, float)):
            text = f"{value:.2f}"  # numbers shown with 2 decimal places
        else:
            text = repr(value)  # text answers keep their quotes
        rows_html.append(result_row(expr, text))
    except ZeroDivisionError:
        rows_html.append(result_row(expr, "Cannot divide by zero", is_error=True))
    except (ValueError, SyntaxError, TypeError) as error:
        rows_html.append(result_row(expr, str(error), is_error=True))

with st.container(border=True):
    if not rows_html:
        st.markdown(
            '<div class="empty">Pick a question above to see its answer.</div>',
            unsafe_allow_html=True,
        )
    else:
        table = (
            '<div class="table-head"><div>Question</div><div style="text-align:right">Answer</div></div>'
            + "".join(rows_html)
        )
        st.markdown(table, unsafe_allow_html=True)