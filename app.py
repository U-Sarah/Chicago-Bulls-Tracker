from datetime import date, timedelta
from pathlib import Path
from html import escape
import pandas as pd
import plotly.express as px
import streamlit as st
from basketBallgame import ScheduledGame, CompletedGame, Player

st.set_page_config(page_title="Bulls Weekly | Sarah Ubiebi", page_icon="🏀", layout="wide")
root = Path(__file__).parent
team = "Chicago Bulls"
games = pd.read_csv(root / "chicago_bulls_games.csv").sort_values("date")
roster = pd.read_csv(root / "chicago_bulls_players.csv", dtype=str)
games = games[(games.home_team == team) | (games.away_team == team)]
games["date"] = pd.to_datetime(games.date).dt.date

# Team names match the CSV. Only these fixed codes are used in image URLs.
codes = dict(zip(
    "Hawks Celtics Nets Hornets Bulls Cavaliers Mavericks Pistons Warriors Rockets Pacers Lakers Heat Bucks Timberwolves Knicks Thunder Magic 76ers Suns Kings Spurs Raptors Jazz".split(),
    "atl bos bkn cha chi cle dal det gs hou ind lal mia mil min ny okc orl phi phx sac sa tor uta".split(),
    strict=True,
))

def logo(name):
    code = codes.get(name.split()[-1])
    if not code:
        return ""
    return (f'<img class="badge" alt="{escape(name.split()[-1])}" '
            f'src="https://a.espncdn.com/i/teamlogos/nba/500/{code}.png">')

# Streamlit handles the inputs and tabs. CSS styles the custom scoreboard.
style = """<style>
.bw{font-family:Arial,sans-serif;color:#f7f6f4;background:#101115;border-radius:20px;padding:clamp(18px,3vw,44px);margin-bottom:12px}
.bw *{box-sizing:border-box}
.bw .label{font:bold 11px monospace;letter-spacing:1.6px;text-transform:uppercase;color:#ff6479}
.bw .title{font:bold clamp(32px,5vw,70px)/1 Arial;letter-spacing:-.05em;margin:18px 0}
.bw .hero{background:linear-gradient(114deg,#aa0020,#da163b 72%,#bd082b 72%,#bd082b 77%,#da163b 77%);padding:26px;border-radius:14px;margin-top:22px}
.bw .hero .label,.bw .hero .small{color:white}
.bw .small{color:#bec0cc;font-size:14px;line-height:1.6}
.bw .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,195px),1fr));gap:12px;margin-top:16px}
.bw .tile{background:#202127;border:1px solid #33343c;border-radius:12px;padding:18px}
.bw .big{font-size:30px;font-weight:750;letter-spacing:-1px;margin:8px 0}
.bw .name{font-weight:bold;font-size:20px;margin:10px 0}
.bw .strip{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
.bw .number{color:#ff526d;font:bold 40px monospace}
.stApp,header[data-testid="stHeader"]{background:#101115;color:#f7f6f4}
[data-testid="stMainBlockContainer"]{padding-top:4rem}
.bw{padding:0;margin:0}
.bw .brand,.bw .duel,.bw .hero{display:flex;align-items:center;gap:16px}
.bw .hero{justify-content:space-between;flex-wrap:wrap}
.bw .title{margin:6px 0;font-size:clamp(30px,4.6vw,62px)}
.bw .badge{width:clamp(52px,7vw,94px);height:auto;aspect-ratio:1;object-fit:contain;color:#101115;font-size:11px}
.bw .duel .badge{background:#fff;border-radius:50%;padding:8px}
.bw .duel{font:bold 14px monospace;color:white}
@media(max-width:650px){.bw .hero{padding:18px}.bw .big{font-size:23px}.bw .grid{grid-template-columns:repeat(2,minmax(0,1fr))}.bw .tile{padding:12px}.bw .name{font-size:16px;overflow-wrap:anywhere}}
</style>"""

def tile(label, value, note=""):
    return f'<div class="tile"><div class="label">{label}</div><div class="big">{value}</div><div class="small">{note}</div></div>'

def panel(content):
    st.html(style + '<div class="bw">' + content + '</div>')

def result(row):
    game = CompletedGame(int(row.home_score), int(row.away_score),
                         row.home_team, row.away_team, row.date)
    home = game.getHomeTeam() == team
    ours, theirs = game.getHomeScore(), game.getAwayScore()
    if not home:
        ours, theirs = theirs, ours
    winner = game.getWinner()
    return dict(Date=row.date, Opponent=row.away_team if home else row.home_team,
                Bulls=ours, Opp=theirs, Winner=winner,
                Margin=game.getPointDifference() * (1 if winner == team else -1))

start = games.date.min()
end = games.date.max()
today = date.today()
default = today if start <= today <= end else start
# Changing the date reruns the script, so all panels use the same cutoff.
heading, picker = st.columns([3, 1], vertical_alignment="center")
with heading:
    panel(f"""<div class="brand">{logo(team)}<div>
    <div class="label">Weekly tracker &nbsp; / &nbsp; Sarah Ubiebi</div>
    <div class="title">Chicago Bulls<span style="color:#ff3858">.</span></div>
    </div></div>""")
with picker:
    day = st.date_input("View schedule from", default, min_value=start, max_value=end)

# Include the selected day and the next six days. Only earlier games can count as results.
week = games[(games.date >= day) & (games.date < day + timedelta(days=7))]
past = games[games.date < day]
finals = past.dropna(subset=["home_score", "away_score"])
results = pd.DataFrame([result(r) for r in finals.itertuples()])
n = len(results)
wins = int((results.Winner == team).sum()) if n else 0
losses = int((results.Margin < 0).sum()) if n else 0
pct = f"{wins / n:.0%}" if n else "—"
hero = ""
cards = ""
for i, r in enumerate(week.itertuples()):
    game = ScheduledGame(r.home_team, r.away_team, r.date, r.time, r.venue)
    home = game.getHomeTeam() == team
    opponent = escape(game.getAwayTeam() if home else game.getHomeTeam())
    label = f'{game.getDate():%a, %b %d} · {"Home" if home else "Away"}'
    detail = f'{escape(game.getGameTime())} · {escape(game.getGameVenue())}'
    if i == 0:
        other = game.getAwayTeam() if home else game.getHomeTeam()
        matchup = f'<div class="duel">{logo(team)}{"VS" if home else "AT"}{logo(other)}</div>'
        hero = f'<div class="hero"><div><div class="label">Next tipoff &nbsp; / &nbsp; {label}</div><div class="big">Bulls {"vs." if home else "at"} {opponent}</div><div class="small">{detail}</div></div>{matchup}</div>'
    cards += f'<div class="tile"><div class="label">{label}</div><div class="name">{opponent}</div><div class="small">{detail}</div></div>'
stats = tile("Games played",n) + tile("Wins",wins) + tile("Losses",losses) + tile("Win rate",pct)
panel(f"""<div class="small">Recorded results before {day:%B %d, %Y} · {len(past)-n} games without scores excluded</div>
<div class="grid">{stats}</div>{hero}""")
st.caption(f"CSV snapshot · {start:%b %d, %Y} – {end:%b %d, %Y} · Independent student project. Scores are not live.")
schedule, history, profiles = st.tabs(["Upcoming games", "Past games", "Player profiles"])
with schedule:
    st.subheader(f"{day:%b %d} – {min(end, day + timedelta(days=6)):%b %d, %Y}")
    if cards:
        panel('<div class="grid">' + cards + '</div>')
    else:
        st.info("No games listed for these dates. Try another start date.")
with history:
    recent = st.checkbox("Only show the previous seven days")
    cutoff = day - timedelta(days=7) if recent else start
    shown = results[results.Date >= cutoff] if n else results
    if not shown.empty:
        fig = px.bar(shown, x="Opponent", y="Margin", hover_data=["Date","Bulls","Opp"],
                     title="Bulls point differential by game", color_discrete_sequence=["#eb2349"])
        fig.update_xaxes(type="category")
        fig.update_traces(x=[f"{d:%b %d} · {o}" for d,o in zip(shown.Date, shown.Opponent)])
        st.plotly_chart(fig, width="stretch")
        st.dataframe(shown.iloc[::-1], hide_index=True)
        st.download_button("Download results", shown.to_csv(index=False), "bulls-results.csv", "text/csv")
    else:
        st.info("No final scores in this period. Try a later date or a wider range.")
    missing = past[(past.date >= cutoff) & past[["home_score","away_score"]].isna().any(axis=1)]
    if len(missing):
        with st.expander(f"Score unavailable ({len(missing)})"):
            st.dataframe(missing[["date","away_team","home_team"]], hide_index=True)
with profiles:
    query = st.text_input("Search by name, position or jersey number").strip().lower()
    people = ""
    for r in roster.itertuples():
        p = Player(r.name, r.jersey_number, r.position)
        if query in f"{p._name} #{p._number} {p._position}".lower():
            people += f'<div class="tile"><div class="number">#{escape(p._number)}</div><div class="name">{escape(p._name)}</div><div class="small">{escape(p._position)}</div></div>'
    if people:
        panel('<div class="grid">' + people + '</div>')
    else:
        st.info("No matching players.")
