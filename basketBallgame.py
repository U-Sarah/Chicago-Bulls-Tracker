# BasketBallGame is the parent class. It stores the home team,
# away team, and game date. Both ScheduledGame and CompletedGame
# inherit these attributes and the parent class methods.
# ScheduledGame adds the game time and venue, while CompletedGame
# adds the final scores and methods to find the winner and point
# difference.
#
# My final project is Chicago Bulls Weekly Game Tracker, a Python
# web scraper that collects the date, time, opponent, and venue
# of Chicago Bulls games scheduled within the next seven days.
# I plan to use ScheduledGame objects to store each upcoming game,
# checkTeam() to identify Bulls games, and getSchedule() to display
# them. The CompletedGame class models finished games for this lab.

class BasketBallGame(object):
    def __init__(self, homeTeam, awayTeam, gameDate):
        self._home = homeTeam
        self._away = awayTeam
        self._date = gameDate
    def getHomeTeam(self):
        return self._home
    def getAwayTeam(self):
        return self._away
    def getDate(self):
        return self._date
    def setHomeTeam(self, homeName=""):
        self._home = homeName
    def setAwayTeam(self, awayName=""):
        self._away = awayName
    def setDate(self, gameDate):
        self._date = gameDate

    # additional methods
    def checkTeam(self, teamName):
        return teamName == self._home or teamName == self._away
    def getDetails(self):
        return  f"{self._home} vs {self._away} on {self._date}"


class ScheduledGame(BasketBallGame):
    def __init__(self, homeTeam, awayTeam, gameDate, gameTime, gameVenue):
        super().__init__(homeTeam, awayTeam, gameDate)
        self._time = gameTime
        self._venue = gameVenue
    def getGameTime(self):
        return self._time
    def setGameTime(self, gTime):
        self._time = gTime
    def getGameVenue(self):
        return self._venue
    def setGameVenue(self, gVenue = ""):
        self._venue = gVenue
    def getSchedule(self):
        return f"{self.getDetails()} at {self._time}, {self._venue}"


class CompletedGame(BasketBallGame):
    def __init__(self, homeScore, awayScore, homeTeam, awayTeam, gameDate):
        super().__init__(homeTeam, awayTeam, gameDate)
        self._hScore = homeScore
        self._aScore = awayScore

        # getter and setter for the new attributes
    def getHomeScore(self):
        return self._hScore
    def setHomeScore(self, home_score):
        self._hScore = home_score
    def getAwayScore(self):
        return self._aScore 
    def setAwayScore(self, away_score):
        self._aScore = away_score

        # additional methods
    def getWinner(self):
        if self._hScore > self._aScore:
            return self._home
        if self._aScore > self._hScore:
            return self._away
        return "Tie"
    def getPointDifference(self):
        return abs(self._hScore - self._aScore)

class Player:
    def __init__(self, playerName, jerseyNumber, position):
        self._name = playerName
        self._number = jerseyNumber
        # self._stats = playerStats
        self._position = position