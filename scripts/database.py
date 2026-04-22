import pandas as pd
from sqlalchemy import create_engine

def extract(file):
    raw_transactions = pd.read_csv(file)
    return raw_transactions

def transform(df):
    col_names = ['Type', 'Date', 'Title', 'Amount', 'Currency', 'Category', 'Account', 'Status']
    cleaned_df = df.loc[:, col_names]  # Select only necessary columns

    # Rename to lowercase
    new_col_names = ['type', 'date', 'item', 'amount', 'currency', 'category', 'account', 'status']
    cleaned_df.columns = new_col_names

    # Convert 'date' to datetime
    cleaned_df['date'] = pd.to_datetime(cleaned_df['date'], errors='coerce')

    return cleaned_df

def load(df, db_table, connection_uri):
    db_engine = create_engine(connection_uri)
    df.to_sql(
        name=db_table,
        con=db_engine,
        if_exists="replace",
        index=False
    )

def drop(table, connection_uri):
    db_engine = create_engine(connection_uri)
    with db_engine.connect() as connection:
        connection.execute(f"DROP TABLE IF EXISTS {table};")

