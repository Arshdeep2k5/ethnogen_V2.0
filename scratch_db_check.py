import sqlite3, json

def main():
    conn = sqlite3.connect('D:/Ethnogen_V2/drugbank.db')
    tables = conn.execute("SELECT name, sql FROM sqlite_master WHERE type='table'").fetchall()
    res = {}
    for name, sql in tables:
        try:
            count = conn.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
            res[name] = {'count': count, 'sql': sql}
        except:
            res[name] = {'count': 'error', 'sql': sql}
    print(json.dumps(res, indent=2))

if __name__ == '__main__':
    main()
