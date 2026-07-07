import sqlite3

def check_db():
    conn = sqlite3.connect('D:/Ethnogen_V2/drugbank.db')
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    print("Tables in drugbank.db:")
    for t in tables:
        table_name = t[0]
        print(f"\n--- Table: {table_name} ---")
        try:
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            print(f"  Total Rows: {count}")
            
            if count > 0:
                cursor.execute(f"SELECT * FROM {table_name} LIMIT 1")
                print(f"  Sample Data: {cursor.fetchone()}")
        except Exception as e:
            print(f"  Error: {e}")
    conn.close()

if __name__ == '__main__':
    check_db()
