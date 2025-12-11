from typing import List
import pandas as pd
import os

pd.set_option('display.max_columns', None)


def format_results(file_path: str) -> pd.DataFrame:
    # Load Dataframe from .xlsm file
    #file_path = './Raw_data/Magic_Draft_Turnier_Stats.xlsm'
    df = pd.read_excel(file_path, sheet_name='Draft1', engine='openpyxl')
    df = df.rename(columns={'Unnamed: 0': 'Player'})

    # Convert to Long Format
    df_long = df.melt(
        id_vars='Player',
        var_name='Opponent',
        value_name='Score',
    )

    # Remove Rows with NaN
    df_long.dropna(inplace=True)

    # Change to Lowercase
    df_long['Player'] = df_long['Player'].str.lower()
    df_long['Opponent'] = df_long['Opponent'].str.lower()


    # Remove duplicates and pseudo-duplicates
    for index, row in df_long.iterrows():
        if row['Player'] < row['Opponent']:
            df_long.at[index, 'Player'], df_long.at[index, 'Opponent'] = row['Opponent'], row['Player']
            # Change the Score if switching of names is performed
            temp = list(row['Score'])
            temp[0], temp[2] = temp[2], temp[0]
            df_long.at[index, 'Score'] = ''.join(temp)

    # Formatting
    df_long.sort_values(by='Player', inplace=True)
    df_long.Player = df_long.Player.str.capitalize()
    df_long.Opponent = df_long.Opponent.str.capitalize()
    df_long.drop_duplicates(subset=['Player', 'Opponent'], inplace=True)
    df_long.reset_index(drop=True, inplace=True)

    # Export Edited Dataframe to a csv
    df_long.to_csv('./archive/Edited/draft_results.csv', index=False)

    #print(df_long)
    return(df_long)


def calculate_ranking(path: str) -> pd.DataFrame:
    '''
    Calculates scores for all players and sorts results into dataframe
    
    :param path: path of the event results 
    :type path: str
    :return: sorted ranking with scores
    :rtype: DataFrame
    '''

    # Put results into a parseable format
    formatted_results = format_results(path)

    # Create new Dataframe for ranking
    ranking = pd.DataFrame()

    # Create Player Column
    unique_players = formatted_results['Player'].unique()
    unique_opponents = formatted_results['Opponent'].unique()
    all_unique_names = list(set(unique_players).union(set(unique_opponents)))

    ranking['Player'] = all_unique_names
    ranking.sort_values(by='Player', inplace=True)

    # Create Columns for Score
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
    ranking['no_of_drafts'] = 1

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


def merge_all_rankings(folder_path: str) -> pd.DataFrame:
    dfs = []

    for file in os.listdir(folder_path):
        if file.endswith('.xlsx') or file.endswith('.xls') or file.endswith('.xlsm'):
            path = os.path.join(folder_path, file)
            df = calculate_ranking(path=path)
            dfs.append(df)

    if not dfs:
        raise ValueError(f'No Excel files found in folder {path}')
    
    result = pd.concat(dfs).groupby('Player', as_index=False).sum()

    # divide wr by number of drafts
    cols_to_divide = ["match_wr", "bo3_wr", "op_wr"]
    result[cols_to_divide] = (result[cols_to_divide].div(result["no_of_drafts"], axis=0))

    return result
    

def get_no_of_drafts(folder_path: str) -> int:
    excel_ext = ('.xlsx', '.xls', '.xlsm')
    return sum(1 for file in os.listdir(folder_path) if file.endswith(excel_ext))


def calculate_winrates(ranking: pd.DataFrame):
    # Calculate Winrates
    ranking['match_wr'] = round(ranking['match_wins'] / (ranking['match_wins'] + ranking['match_losses'] + ranking['match_ties']), 2)
    ranking['bo3_wr'] = round(ranking['bo3_wins'] / (ranking['bo3_wins'] + ranking['bo3_losses'] + ranking['bo3_ties']), 2)

    # Calculate Points (win:3, tie:1, loss:0)
    ranking['Points'] = ranking['bo3_wins'] * 3 + ranking['bo3_ties'] * 1

    # Calculate Opponent Winrate
    opponent_winrate = []
    for player in ranking['Player']:
        player_opponents = []
        for index, row in ranking.iterrows():
            if row['Player'] == player:
                player_opponents.append(row['Opponent'])
            if row['Opponent'] == player:
                player_opponents.append(row['Player'])
        opponent_winrate.append(round(sum(ranking['bo3_wr'][ranking['Player'].isin(player_opponents)]) / len(player_opponents), 2))

    ranking['op_wr'] = opponent_winrate


def sort_ranking(ranking: pd.DataFrame) -> pd.DataFrame:
    # Determine Player Order Depending on Points > bo3_wr > match_wr > op_wr
    ranking = ranking.round(2)
    ranking.sort_values(by=['Points', 'bo3_wr', 'op_wr', 'match_wr' ], ascending=False, inplace=True)
    ranking.reset_index(drop=True, inplace=True)

    return ranking

if __name__ =="__main__":
    RAW_DATA_PATH = './archive/Raw_data'


    no_of_drafts = get_no_of_drafts(RAW_DATA_PATH)

    alltime_ranking = merge_all_rankings(RAW_DATA_PATH)
    alltime_ranking = sort_ranking(alltime_ranking)

    alltime_ranking.to_csv('./archive/Edited/alltime_ranking_' + str(no_of_drafts) + '.csv', index=False)
