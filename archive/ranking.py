import result_formatter
import pandas as pd
import numpy as np
import seaborn as sns
from matplotlib import pyplot as plt
import os

pd.set_option('display.max_columns', None)

def calculate_ranking(path: str) -> pd.DataFrame:
    '''
    Calculates scores for all players and sorts results into dataframe
    
    :param path: path of the event results 
    :type path: str
    :return: sorted ranking with scores
    :rtype: DataFrame
    '''

    # Put results into a parseable format
    formatted_results = result_formatter.format_results(path)

    # Create new Dataframe for ranking
    ranking = pd.DataFrame()

    # Create Player Column
    unique_players = formatted_results['Player'].unique()
    unique_opponents = formatted_results['Opponent'].unique()
    all_unique_names = list(set(unique_players).union(set(unique_opponents)))

    ranking['Player'] = all_unique_names
    ranking.sort_values(by='Player', inplace=True)

    # Create Columns for Score
    keys = ['match wins', 
            'match_losses', 
            'match_ties', 
            'bo3_wins', 
            'bo3_losses', 
            'bo3_ties', 
            'Points', 
            'match_wr', 
            'bo3_wr', 
            'op_wr'
            ]
    
    for key in keys:
        ranking[key] = 0
    '''
    ranking['match_wins'] = 0
    ranking['match_losses'] = 0
    ranking['match_ties'] = 0
    ranking['bo3_wins'] = 0
    ranking['bo3_losses'] = 0
    ranking['bo3_ties'] = 0
    ranking['Points'] = 0
    ranking['match_wr'] = 0
    ranking['bo3_wr'] = 0
    ranking['op_wr'] = 0
    '''

    # Extract Score for every Player, format 'W:L:T'
    for player in ranking['Player']:
        player_results = [0, 0, 0] # [Wins, Losses, Ties]
        bo3_results = [0, 0, 0]
        for index, row in formatted_results.iterrows():
            if row['Player'] == player:
                # score = W:L:T
                player_results[0] += int(row['Score'][0])
                player_results[1] += int(row['Score'][2])
                player_results[2] += int(row['Score'][4])

                if int(row['Score'][0]) > int(row['Score'][2]): bo3_results[0] += 1 #win
                elif int(row['Score'][0]) < int(row['Score'][2]): bo3_results[1] += 1 #loss
                else: bo3_results[2] += 1 #tie

            # score = L:W:T
            if row['Opponent'] == player:
                player_results[0] += int(row['Score'][2])
                player_results[1] += int(row['Score'][0])
                player_results[2] += int(row['Score'][4])

                if int(row['Score'][0]) < int(row['Score'][2]): bo3_results[0] += 1 #win
                elif int(row['Score'][0]) > int(row['Score'][2]): bo3_results[1] += 1 #loss
                else: bo3_results[2] += 1 #tie

        # Paste Results in Dataframe
        ranking.loc[ranking['Player'] == player, 'match_wins'] = player_results[0]
        ranking.loc[ranking['Player'] == player, 'match_losses'] = player_results[1]
        ranking.loc[ranking['Player'] == player, 'match_ties'] = player_results[2]
        ranking.loc[ranking['Player'] == player, 'bo3_wins'] = bo3_results[0]
        ranking.loc[ranking['Player'] == player, 'bo3_losses'] = bo3_results[1]
        ranking.loc[ranking['Player'] == player, 'bo3_ties'] = bo3_results[2]

    # Calculate Winrates
    ranking['match_wr'] = round(ranking['match_wins'] / (ranking['match_wins'] + ranking['match_losses'] + ranking['match_ties']), 2)
    ranking['bo3_wr'] = round(ranking['bo3_wins'] / (ranking['bo3_wins'] + ranking['bo3_losses'] + ranking['bo3_ties']), 2)

    # Calculate Points (win:3, tie:1, loss:0)
    ranking['Points'] = ranking['bo3_wins'] * 3 + ranking['bo3_ties'] * 1

    # Calculate Opponent Winrate
    opponent_winrate = []
    for player in ranking['Player']:
        player_opponents = []
        for index, row in formatted_results.iterrows():
            if row['Player'] == player:
                player_opponents.append(row['Opponent'])
            if row['Opponent'] == player:
                player_opponents.append(row['Player'])
        opponent_winrate.append(round(sum(ranking['bo3_wr'][ranking['Player'].isin(player_opponents)]) / len(player_opponents), 2))

    ranking['op_wr'] = opponent_winrate

    # Reset Index and Return
    ranking.reset_index(drop=True, inplace=True)
    
    return(ranking)


if __name__ =="__main__":
    # das müsste man noch scalable machen
    no_of_drafts = 6

    ranking1 = calculate_ranking(path='./Raw_data/Magic_Draft_Turnier_Stats_1.xlsm')
    ranking2 = calculate_ranking(path='./Raw_data/Magic_Draft_Turnier_Stats_2.xlsm')
    ranking3 = calculate_ranking(path='./Raw_data/Magic_Draft_Turnier_Stats_3.xlsm')
    ranking4 = calculate_ranking(path='./Raw_data/Magic_Draft_Turnier_Stats_4.xlsm')
    ranking5 = calculate_ranking(path='./Raw_data/Magic_Draft_Turnier_Stats_5.xlsm')
    ranking6 = calculate_ranking(path='./Raw_data/Magic_Draft_Turnier_Stats_6.xlsx')

    # add rankings for alltime ranking
    alltime_ranking = ranking1.copy()
    alltime_ranking.iloc[:, 1:] = (ranking1.iloc[:, 1:]
                                    + ranking2.iloc[:, 1:]
                                    + ranking3.iloc[:, 1:]
                                    + ranking4.iloc[:, 1:]
                                    + ranking5.iloc[:, 1:]
                                    + ranking6.iloc[:, 1:]
                                     )
    alltime_ranking.iloc[:, -3:] = alltime_ranking.iloc[:, -3:] / no_of_drafts

    # Determine Player Order Depending on Points > bo3_wr > match_wr > op_wr
    alltime_ranking = alltime_ranking.round(3)
    alltime_ranking.sort_values(by=['Points', 'bo3_wr', 'op_wr', 'match_wr' ], ascending=False, inplace=True)
    alltime_ranking.reset_index(drop=True, inplace=True)
    alltime_ranking.to_csv('./Edited/alltime_ranking_' + str(no_of_drafts) + '.csv', index=False)

    # Export single draft ranking
    ranking6 = ranking6.round(3)
    ranking6.sort_values(by=['Points', 'bo3_wr', 'op_wr', 'match_wr'], ascending=False, inplace=True)
    ranking6.reset_index(drop=True, inplace=True)
    ranking6.to_csv('./Edited/ranking' + str(no_of_drafts) + '.csv', index=False)

    print(ranking6)

