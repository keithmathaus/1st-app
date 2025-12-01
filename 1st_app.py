# Simple Streamlit Calculator
# File: app.py
# -----------------
# This single-file Streamlit app implements a simple calculator UI, session-history,
# and includes embedded README and requirements at the bottom as multiline strings.
# Copy this file to app.py in a new folder. Then run:
#   python -m pip install -r requirements.txt
#   streamlit run app.py

import streamlit as st
import math
from typing import List

st.set_page_config(page_title="Simple Calculator", page_icon="🧮", layout="centered")

# --- helpers ---

def calculate(op: str, a: float, b: float) -> float:
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if op == "/":
        if b == 0:
            raise ZeroDivisionError("Division by zero")
        return a / b
    if op == "^":
        return a ** b
    if op == "%":
        # interpret as a percent of b -> a% of b
        return (a / 100.0) * b
    raise ValueError("Unsupported operation")


def format_result(a: float) -> str:
    # Display ints without decimal when possible
    if abs(a - int(a)) < 1e-12:
        return str(int(a))
    return str(a)


# --- Session state for history ---
if "history" not in st.session_state:
    st.session_state.history: List[str] = []

if "last_result" not in st.session_state:
    st.session_state.last_result = None

# --- UI ---
st.title("🧮 Simple Calculator — Streamlit")
st.caption("Basic operations, history, and expression mode — ready for GitHub & deployment")

col1, col2 = st.columns([2, 1])

with col1:
    mode = st.radio("Mode:", ["Two-number", "Expression"], index=0)

with col2:
    st.markdown("\n")
    clear_hist = st.button("Clear history")

if clear_hist:
    st.session_state.history.clear()
    st.success("History cleared")

result_display = ""

if mode == "Two-number":
    st.subheader("Two-number calculator")
    a = st.number_input("First number (a)", value=0.0, format="%f")
    b = st.number_input("Second number (b)", value=0.0, format="%f")
    op = st.selectbox("Operation", ["+", "-", "*", "/", "^", "%"], index=0)

    if st.button("Calculate"):
        try:
            res = calculate(op, a, b)
            s = f"{format_result(a)} {op} {format_result(b)} = {format_result(res)}"
            st.session_state.history.insert(0, s)
            st.session_state.last_result = res
            st.success(s)
        except Exception as e:
            st.error(f"Error: {e}")

else:
    st.subheader("Expression mode")
    expr = st.text_input("Enter a Python expression (use 'ans' for last result)", value="")
    st.markdown("**Allowed:** + - * / ** (power) % , math.sqrt(), math.sin(), math.cos(), etc.\nUse `ans` to reference last result.")
    if st.button("Eval"):
        # Safe-ish eval: expose only math module and ans
        safe_globals = {"math": math}
        safe_locals = {"ans": st.session_state.last_result}
        try:
            # disallow double-underscores in input to prevent weird access
            if "__" in expr:
                raise ValueError("Invalid expression")
            res = eval(expr, safe_globals, safe_locals)
            s = f"{expr} = {format_result(res) if isinstance(res, (int, float)) else res}"
            st.session_state.history.insert(0, s)
            st.session_state.last_result = res
            st.success(s)
        except Exception as e:
            st.error(f"Error evaluating expression: {e}")

# History display
st.write("---")
st.subheader("History")
if st.session_state.history:
    for i, item in enumerate(st.session_state.history[:20]):
        st.write(f"{i+1}. {item}")
else:
    st.info("No calculations yet — do one!")

# Quick operations
st.write("---")
colA, colB, colC = st.columns(3)
with colA:
    if st.button("Use last result as a") and st.session_state.last_result is not None:
        # sets the first number in two-number mode to last result using query params is complex;
        # we just show a toast and user can copy-paste
        st.info("Copy the last result from history and paste into input — web apps can't autofocus inputs reliably.")
with colB:
    if st.button("Swap last two history items"):
        if len(st.session_state.history) >= 2:
            st.session_state.history[0], st.session_state.history[1] = st.session_state.history[1], st.session_state.history[0]
            st.success("Swapped top two history items")
        else:
            st.warning("Need at least two history items to swap")
with colC:
    if st.button("Export history to file"):
        txt = "\n".join(st.session_state.history)
        st.download_button("Download .txt", txt, file_name="calc_history.txt")

st.write("---")
st.caption("Tip: to make this repo on GitHub, create a new repo and add app.py + requirements.txt + README.md. See embedded README below.")

# Embedded README and requirements
README = r'''
# Simple Streamlit Calculator

This repo contains a minimal Streamlit calculator app.

## Run locally

1. Create a virtualenv (recommended):

```bash
python -m venv .venv
source .venv/bin/activate   # mac / linux
.venv\Scripts\activate     # windows
```

2. Install requirements:
```bash
pip install -r requirements.txt
```

3. Run:
```bash
streamlit run app.py
```

## Files
- `app.py` — the Streamlit application
- `requirements.txt` — python deps

## Notes
- Expression mode uses a limited `eval` with access only to `math` and `ans` (last result).
- This is a simple example intended for learning and quick demos.
'''

REQUIREMENTS = "streamlit\n"

# Helper to show README and requirements in the app (not writing to disk automatically to keep this single file)
with st.expander("Show README & requirements"):
    st.code(README, language="markdown")
    st.code(REQUIREMENTS, language="text")

# Optional: write README and requirements when the user clicks a button
if st.button("Create README & requirements files (in the server's working dir)"):
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(README)
    with open("requirements.txt", "w", encoding="utf-8") as f:
        f.write(REQUIREMENTS)
    st.success("Created README.md and requirements.txt in the current working directory")

# End of file
