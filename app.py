# app.py
import streamlit as st
import random
import time
from datetime import datetime

# ---------------- Page config (must be first Streamlit call) ----------------
st.set_page_config(
    page_title="Number Guessing Game - Dilwinder Singh",
    page_icon="🎯",
    layout="centered"
)

# ---------------- Custom CSS (light theme, clean look) ----------------
st.markdown(
    """
    <style>
        :root {
            --cu-red: #d90429;
            --muted: #555555;
        }
        html, body, [class*="st-"]  {
            background: #ffffff;
            color: #000000;
            font-family: 'Helvetica Neue', Arial, sans-serif;
        }
        .app-header {
            display: flex;
            align-items: center;
            gap: 18px;
            margin-bottom: 8px;
        }
        .title {
            font-size: 34px;
            font-weight: 800;
            color: #000000;
            margin: 0;
        }
        .subtitle {
            color: var(--muted);
            margin-top: -6px;
            margin-bottom: 12px;
        }
        .card {
            background: #fbfbfb;
            border: 1px solid #eeeeee;
            padding: 20px;
            border-radius: 12px;
            box-shadow: 0 6px 22px rgba(0,0,0,0.04);
        }
        .info-box {
            background: #f5f5f5;
            padding: 10px;
            border-radius: 8px;
            color: #111111;
        }
        .btn-red button {
            background: var(--cu-red);
            color: #fff;
            border-radius: 10px;
            padding: 8px 14px;
            font-weight: 700;
        }
        .small-muted { color: #666666; font-size: 13px; }
        table.dataframe td, table.dataframe th { color: #000; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------- Difficulty settings ----------------
difficulty_config = {
    "Easy": {"range": (1, 50), "hints": 2, "max_attempts": 10},
    "Medium": {"range": (1, 100), "hints": 3, "max_attempts": 12},
    "Hard": {"range": (1, 200), "hints": 5, "max_attempts": 15}
}

# ---------------- Session state init ----------------
def init_session():
    if "difficulty" not in st.session_state:
        st.session_state.difficulty = "Medium"
    if "secret_number" not in st.session_state:
        # will call reset_game to set full state
        st.session_state.secret_number = None
    if "attempts" not in st.session_state:
        st.session_state.attempts = 0
    if "guess_history" not in st.session_state:
        st.session_state.guess_history = []
    if "message" not in st.session_state:
        st.session_state.message = ""
    if "game_over" not in st.session_state:
        st.session_state.game_over = False
    if "hints_left" not in st.session_state:
        st.session_state.hints_left = difficulty_config[st.session_state.difficulty]["hints"]
    if "max_attempts" not in st.session_state:
        st.session_state.max_attempts = difficulty_config[st.session_state.difficulty]["max_attempts"]
    if "best_scores" not in st.session_state:
        st.session_state.best_scores = {"Easy": "N/A", "Medium": "N/A", "Hard": "N/A"}
    if "leaderboard" not in st.session_state:
        st.session_state.leaderboard = []  # list of dicts {'attempts', 'time', 'range'}
    if "wins" not in st.session_state:
        st.session_state.wins = 0
    if "losses" not in st.session_state:
        st.session_state.losses = 0
    if "guess_input" not in st.session_state:
        st.session_state.guess_input = 1
    # Ensure secret number exists for current difficulty
    if st.session_state.secret_number is None:
        reset_game(initial=True)

# ---------------- Reset / Start game ----------------
def reset_game(initial=False):
    difficulty = st.session_state.get("difficulty", "Medium")
    min_val, max_val = difficulty_config[difficulty]["range"]
    st.session_state.secret_number = random.randint(min_val, max_val)
    st.session_state.attempts = 0
    st.session_state.guess_history = []
    st.session_state.message = ""
    st.session_state.game_over = False
    st.session_state.hints_left = difficulty_config[difficulty]["hints"]
    st.session_state.max_attempts = difficulty_config[difficulty]["max_attempts"]
    st.session_state.guess_input = 1
    # initial flag prevents success message on first load
    if not initial:
        st.success("✅ New game started — all set!")

# ---------------- Hint generator ----------------
def give_hint():
    if st.session_state.game_over:
        return "Game already finished — start new game to get hints."
    if st.session_state.hints_left <= 0:
        return "❌ No hints left!"
    st.session_state.hints_left -= 1
    secret = st.session_state.secret_number
    min_val, max_val = difficulty_config[st.session_state.difficulty]["range"]
    # narrow using +/- margin based on difficulty range
    span = max_val - min_val
    margin = max(1, span // 6)  # reasonable margin
    low = max(min_val, secret - margin)
    high = min(max_val, secret + margin)
    # additional hint types: parity or divisible by small number sometimes
    extra = ""
    if secret % 2 == 0:
        extra = " It's an even number."
    else:
        extra = " It's an odd number."
    return f"💡 Hint: The number is between {low} and {high}.{extra} (Hints left: {st.session_state.hints_left})"

# ---------------- Initialize ----------------
init_session()

# ---------------- Header (logo via SVG link) ----------------
svg_url = "https://vectorseek.com/wp-content/uploads/2023/09/Chandigarh-University-CU-Logo-Vector.svg-.png"
# using HTML img tag to ensure SVG/PNG loads reliably
st.markdown(
    f"""
    <div class="app-header">
        <img src="{svg_url}" width="110" />
        <div>
            <h1 class="title">🎯 Number Guessing Game</h1>
            <div class="subtitle">Made by <b>Dilwinder Singh</b> • Chandigarh University</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("<div class='card'>", unsafe_allow_html=True)

# ---------------- Controls: difficulty, start/reset, hint ----------------
col_a, col_b, col_c = st.columns([3,2,2])
with col_a:
    # difficulty selection updates session state but does not auto-reset secret
    new_diff = st.selectbox("🎚️ Select difficulty", list(difficulty_config.keys()), index=list(difficulty_config.keys()).index(st.session_state.difficulty))
    if new_diff != st.session_state.difficulty:
        st.session_state.difficulty = new_diff
        # when difficulty changes, reset to that difficulty
        reset_game()
with col_b:
    if st.button("🔄 Start New Game", key="start_btn"):
        reset_game()
with col_c:
    if st.button("💡 Get Hint"):
        hint_text = give_hint()
        st.info(hint_text)

# ---------------- Info box ----------------
min_val, max_val = difficulty_config[st.session_state.difficulty]["range"]
st.markdown(f"<div class='info-box'>Guess a number between <b>{min_val}</b> and <b>{max_val}</b>.</div>", unsafe_allow_html=True)

# ---------------- Input (use key tied to session so we can reset) ----------------
guess = st.number_input("📝 Enter your guess:", min_value=min_val, max_value=max_val, value=st.session_state.guess_input, step=1, key="guess_input")

# Buttons: submit and reveal (dev)
col1, col2 = st.columns([2,1])
with col1:
    submit = st.button("✅ Check Guess")
with col2:
    reveal = st.button("🔎 Reveal (dev)")

if reveal:
    st.info(f"🔍 (Dev) Secret number is: {st.session_state.secret_number}")

# ---------------- Game logic ----------------
if submit and not st.session_state.game_over:
    st.session_state.attempts += 1
    st.session_state.guess_history.append(guess)
    # comparison
    if guess < st.session_state.secret_number:
        st.session_state.message = "📉 Try a higher number!"
    elif guess > st.session_state.secret_number:
        st.session_state.message = "📈 Try a lower number!"
    else:
        st.session_state.message = f"🎉 Correct! You guessed it in {st.session_state.attempts} attempts."
        st.session_state.game_over = True
        st.session_state.wins += 1
        # update best score
        current_best = st.session_state.best_scores.get(st.session_state.difficulty, "N/A")
        if current_best == "N/A" or st.session_state.attempts < current_best:
            st.session_state.best_scores[st.session_state.difficulty] = st.session_state.attempts
        # update leaderboard
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        st.session_state.leaderboard.append({"attempts": st.session_state.attempts, "time": now, "range": st.session_state.max_attempts})
        st.session_state.leaderboard = sorted(st.session_state.leaderboard, key=lambda x: x["attempts"])[:10]

    # check max attempts loss
    if (not st.session_state.game_over) and (st.session_state.attempts >= st.session_state.max_attempts):
        st.session_state.message = f"❌ Game Over! You used {st.session_state.attempts} attempts. The number was {st.session_state.secret_number}."
        st.session_state.game_over = True
        st.session_state.losses += 1

# ---------------- Feedback display ----------------
if st.session_state.message:
    if st.session_state.game_over and "Correct" in st.session_state.message:
        st.success(st.session_state.message)
        st.balloons()
        # celebration progress (single progress bar)
        prog = st.progress(0)
        for i in range(0, 101, 10):
            time.sleep(0.03)
            prog.progress(i)
    elif st.session_state.game_over:
        st.error(st.session_state.message)
    else:
        st.warning(st.session_state.message)

# ---------------- Stats and UI elements ----------------
st.markdown("<hr/>", unsafe_allow_html=True)
st.write("📊 Previous guesses:", st.session_state.guess_history if st.session_state.guess_history else "—")
st.write(f"💡 Hints left: **{st.session_state.hints_left}**")
st.write(f"🎯 Attempts: **{st.session_state.attempts}/{st.session_state.max_attempts}**")
st.write(f"✅ Wins: **{st.session_state.wins}** | ❌ Losses: **{st.session_state.losses}**")

# Best scores
st.markdown("### 🏆 Best Scores")
st.write(st.session_state.best_scores)

# Leaderboard (if any)
if st.session_state.leaderboard:
    st.markdown("### 🥇 Leaderboard (top attempts)")
    # show as simple table
    lb_rows = []
    for idx, item in enumerate(st.session_state.leaderboard, start=1):
        lb_rows.append({"Rank": idx, "Attempts": item["attempts"], "When": item["time"], "RangeMax": item["range"]})
    st.table(lb_rows)

st.markdown("</div>", unsafe_allow_html=True)

# ---------------- Footer ----------------
st.markdown("---")
st.markdown("<div style='text-align:center; color:#222;'>Made with ❤️ by <b>Dilwinder Singh</b> • Chandigarh University</div>", unsafe_allow_html=True)
