def match_players_and_trainers(players, trainers):
    players, trainers = sorted(players), sorted(trainers)
    i = 0
    for t in trainers:                            # 訓練師由弱到強；能力最低的運動員優先配對
        if i < len(players) and players[i] <= t:
            i += 1
    return i
