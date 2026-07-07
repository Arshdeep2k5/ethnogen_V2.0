import sqlite3
import pandas as pd
import numpy as np

def main():
    conn = sqlite3.connect("drugbank.db")
    df = pd.read_sql_query("SELECT predicted_pkd, vina_docking_score FROM discovery_ledger WHERE vina_docking_score IS NOT NULL", conn)
    conn.close()
    
    df["true_pkd"] = -df["vina_docking_score"] / 1.37
    
    print("predicted_pkd stats:")
    print(df["predicted_pkd"].describe())
    print("\ntrue_pkd stats:")
    print(df["true_pkd"].describe())
    print("\nvina_docking_score stats:")
    print(df["vina_docking_score"].describe())

if __name__ == "__main__":
    main()
