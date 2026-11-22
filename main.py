import csv

with open("games.csv", "r") as file:
    # file.readFile()
    # print(file.read())
    reader  = csv.DictReader(file)
    # read = csv.reader(file)
    # print(read)
    # for row2 in read:
    #     print(row2)
    # print(reader)

    for row in reader:
        print(row["home_team"], "vs.", row["away_team"])
