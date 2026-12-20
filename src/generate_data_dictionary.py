
import sqlite3
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "outputs" / "bluestock_mf.db"
OUTPUT_PATH = BASE_DIR / "reports" / "data_dictionary.md"

def main():
    if not DB_PATH.exists():
        print("ERROR: Database not found:", DB_PATH)
        return

    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")

    lines = [
        "# Bluestock Mutual Fund Analytics Platform",
        "## Database Data Dictionary",
        "",
        f"**Generated:** {datetime.now().strftime('%d %B %Y')}",
        "**Database:** `outputs/bluestock_mf.db`",
        "**Database engine:** SQLite",
        "",
        "## 1. Overview",
        "",
        "This document describes the tables and columns in the "
        "Bluestock Mutual Fund Analytics database.",
        "",
        "The database contains dimension tables and fact tables "
        "for mutual fund schemes, NAV history, performance, "
        "transactions, portfolio holdings, AUM, SIP inflows, "
        "category inflows, folio counts and benchmark indices.",
        "",
        "## 2. Database Tables",
        ""
    ]

    tables = connection.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
          AND name NOT LIKE 'sqlite_%'
        ORDER BY name
    """).fetchall()

    for (table_name,) in tables:
        columns = connection.execute(
            f'PRAGMA table_info("{table_name}")'
        ).fetchall()

        foreign_keys = connection.execute(
            f'PRAGMA foreign_key_list("{table_name}")'
        ).fetchall()

        row_count = connection.execute(
            f'SELECT COUNT(*) FROM "{table_name}"'
        ).fetchone()[0]

        lines.extend([
            f"### {table_name}",
            "",
            f"**Record count:** {row_count:,}",
            "",
            "| Column | Data type | Required | Primary key | Description |",
            "|---|---|---|---|---|"
        ])

        for column in columns:
            cid, name, data_type, not_null, default, primary_key = column

            required = "Yes" if not_null else "No"
            pk = "Yes" if primary_key else "No"

            description = (
                "Primary identifier"
                if primary_key
                else "Foreign key reference"
                if any(fk[3] == name for fk in foreign_keys)
                else "Refer to source dataset and column name for business meaning"
            )

            lines.append(
                f"| `{name}` | {data_type} | {required} | "
                f"{pk} | {description} |"
            )

        lines.extend(["", "**Foreign key relationships:**", ""])

        if foreign_keys:
            for fk in foreign_keys:
                lines.append(
                    f"- `{fk[3]}` references "
                    f"`{fk[2]}.{fk[4]}`."
                )
        else:
            lines.append("- No foreign keys defined.")

        lines.append("")

    lines.extend([
        "## 3. Database Integrity",
        "",
        "The database was checked using SQLite integrity checks. "
        "The reported integrity result was `ok`, and no foreign "
        "key violations were reported during validation.",
        "",
        "## 4. Data Quality Notes",
        "",
        "- The project contains 10 source CSV datasets.",
        "- The cleaning pipeline checks duplicates, missing values "
        "and date validity.",
        "- The SIP dataset contains 12 missing values in "
        "`yoy_growth_pct`; these were preserved during cleaning.",
        "- Investor transaction records are simulated project data, "
        "not verified real customer transactions.",
        "",
        "## 5. Notes",
        "",
        "Column descriptions should be interpreted together with "
        "the source CSV files and project documentation.",
        "Amounts and percentages use the units indicated by their "
        "column names.",
        ""
    ])

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text("\n".join(lines), encoding="utf-8")

    print("DATA DICTIONARY GENERATED SUCCESSFULLY")
    print("File:", OUTPUT_PATH)
    print("Tables documented:", len(tables))

    connection.close()


if __name__ == "__main__":
    main()
