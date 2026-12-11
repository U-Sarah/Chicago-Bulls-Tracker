from datetime import date, timedelta
from basketBallgame import BasketBallGame, ScheduledGame, Player, CompletedGame
import pandas


# Load the game and roster CSVs before starting the menu
try:
     games = pandas.read_csv("chicago_bulls_games.csv")
     players_csv = pandas.read_csv("chicago_bulls_players.csv")
except FileNotFoundError as error:
     print(error.filename)
     raise SystemExit(1)


def pastGames():
    print('Here are the past games.')
    today = date.today()
    start_date = today - timedelta(days=7)

    results = []
    
    for _, row in  games.iterrows():
        game = ScheduledGame(row["home_team"], row["away_team"], row["date"], row["time"], row["venue"])
         
        if game.checkTeam("Chicago Bulls"):
            game_date = date.fromisoformat(row["date"])

# Show games from the previous seven days, excluding today.
            if start_date <= game_date < today:
                # Skip games if either team's final score is missing
                if pandas.notna(row["home_score"]) and pandas.notna(row["away_score"]) == True:
                     completed_game = CompletedGame(
                        row["home_score"],
                        row["away_score"],
                        row["home_team"],
                        row["away_team"],
                        game_date
                        )
                         
                     result = f"{game_date} - {row['home_team']} {int(row['home_score'])}, {row['away_team']} {int(row['away_score'])}"
                     winner_line = f"Winner - {completed_game.getWinner()}"
                     print(result)
                     print(winner_line)
                     results.append(result)
                     results.append(winner_line)

    # Save all results after the loop so each game is included in the file
    with open("winners.txt", "w", encoding="utf-8") as output_file:
        if results:
            output_file.write("\n".join(results) + "\n")
        else:
            output_file.write("No past games with scores in the last seven days.\n")                         
                         
def upcomingGames():
        print("Here are the upcoming games for the next seven days.")
        today = date.today()
        end_date = today + timedelta(days=7)

        for _, row in games.iterrows():
            game = ScheduledGame(row["home_team"], row["away_team"], row["date"], row["time"], row["venue"])

            game_date = date.fromisoformat(row["date"])
            # Show Bulls games for seven days, counting today as the first day
            if game.checkTeam("Chicago Bulls") and today <= game_date < end_date:
                print(game.getSchedule())

# Build the roster once so viewing it again doesn't add duplicate players.
players = []
for _, row in players_csv.iterrows():
    player = Player(row["name"], row["jersey_number"], row["position"])
    players.append(player)

def playerProfiles():
        for player in players:
            print(f"#{player._number} {player._name} - {player._position}")
        print(len(players))


# --------- TEST CASES -----
def runTests():
    # Use fixed game dates so the class tests work the same way each day
    game = BasketBallGame("Chicago Bulls", "New York Knicks", "2026-12-01")
    assert game.checkTeam("Chicago Bulls"), "The game should include the Bulls."
    assert not game.checkTeam("Boston Celtics"), "The Celtics are not in this game."

    scheduled_game = ScheduledGame(
        "Chicago Bulls", "Brooklyn Nets", "2026-12-07", "7:00 PM", "United Center"
    )
    schedule = scheduled_game.getSchedule()
    assert "7:00 PM" in schedule, "The schedule should show the tipoff time."
    assert "United Center" in schedule, "The schedule should show the venue."

    completed_game = CompletedGame(
        123, 117, "Chicago Bulls", "New York Knicks", date(2026, 12, 1)
    )
    assert completed_game.getWinner() == "Chicago Bulls", "The Bulls scored more."

    player = Player("Josh Giddey", 3, "Guard")
    assert player._name == "Josh Giddey", "The player should store the name."
    assert player._number == 3, "The player should store the jersey number."
    assert player._position == "Guard", "The player should store the position."

    print("All class tests passed.")


runTests()

# Keep Showing the menu until the user chooses Exit
while True:
    print("Welcome to the Chicago Bulls Weekly Game Tracker")
    print("Choose from the following options.\n1. Enter 1 to view upcoming games\n2. Enter 2 to view past games\n3. Enter 3 to view player profiles\n4. Enter 4 to exit")
    choice = input("Enter a choice: ")       


    if choice == "1":
        upcomingGames()
    elif choice == "2":
        pastGames()
    elif choice == "3":
        playerProfiles()
    elif choice == "4":
        print("Thank you for using the weekly tracker!. Make sure to use it again.")
        break
    else:
        print("Invalid Choice. Please enter a number from 1 to 4 and try again.")