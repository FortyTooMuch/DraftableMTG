import pandas as pd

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
    df_long.to_csv('./Edited/draft_results.csv', index=False)

    #print(df_long)
    return(df_long)