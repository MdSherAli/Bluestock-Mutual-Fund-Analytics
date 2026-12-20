
import sqlite3
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "outputs" / "bluestock_mf.db"
SQL_PATH = BASE_DIR / "sql" / "queries.sql"

def split_sql_statements(sql_text):
    """Split SQL file into complete executable statements."""
    statements = []
    current = ""

    for line in sql_text.splitlines():
        current += line + "\n"

        if sqlite3.complete_statement(current):
            statement = current.strip()
            if statement and any(
                not item.lstrip().startswith("--")
                for item in statement.splitlines()
            ):
                statements.append(statement)
            current = ""

    return statements


def main():
    print("=" * 60)
    print("BLUESTOCK SQL QUERY VALIDATION")
    print("=" * 60)

    if not DB_PATH.exists():
        print("ERROR: Database file not found.")
        return

    if not SQL_PATH.exists():
        print("ERROR: SQL queries file not found.")
        return

    sql_text = SQL_PATH.read_text(encoding="utf-8")
    statements = split_sql_statements(sql_text)

    print(f"\nQueries detected: {len(statements)}")

    connection = sqlite3.connect(DB_PATH)

    try:
        for number, query in enumerate(statements, start=1):
            print(f"\n{'-' * 60}")
            print(f"QUERY {number}")
            print("-" * 60)

            try:
                cursor = connection.execute(query)
                rows = cursor.fetchall()
                columns = (
                    [description[0] for description in cursor.description]
                    if cursor.description else []
                )

                print("STATUS: SUCCESS")
                print("Columns:", columns)
                print("Rows returned:", len(rows))

                for row in rows[:5]:
                    print(row)

                if len(rows) > 5:
                    print("... additional rows omitted")

            except sqlite3.Error as error:
                print("STATUS: FAILED")
                print("Error:", error)

    finally:
        connection.close()

    print("\n" + "=" * 60)
    print("SQL QUERY VALIDATION FINISHED")
    print("=" * 60)


if __name__ == "__main__":
    main()
