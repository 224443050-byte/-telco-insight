
import json
import sqlite3

from pathlib import Path
from datetime import datetime
from contextlib import closing


ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "prediction_history.db"


def init_db(db_path=DB_PATH):

    Path(db_path).parent.mkdir(
        parents=True, exist_ok=True
    )

    with closing(sqlite3.connect(db_path)) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS prediction_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                module TEXT NOT NULL,
                input_data TEXT NOT NULL,
                result_data TEXT NOT NULL
            )
        """)

        conn.commit()


def save_prediction(module, data, result, db_path=DB_PATH):

    init_db(db_path)

    with closing(sqlite3.connect(db_path)) as conn:

        conn.execute("""
            INSERT INTO prediction_history (
                created_at,
                module,
                input_data,
                result_data
            )
            VALUES (?, ?, ?, ?)
        """, (
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            module,
            json.dumps(data),
            json.dumps(result)
        ))

        conn.commit()


def get_history(limit=50, db_path=DB_PATH):

    init_db(db_path)

    with closing(sqlite3.connect(db_path)) as conn:

        conn.row_factory = sqlite3.Row

        rows = conn.execute("""
            SELECT *
            FROM prediction_history
            ORDER BY id DESC
            LIMIT ?
        """, (limit,)).fetchall()

        history = []

        for row in rows:

            item = dict(row)

            item["input_data"] = json.loads(
                item["input_data"]
            )

            item["result_data"] = json.loads(
                item["result_data"]
            )

            history.append(item)

    return history


def get_history_summary(db_path=DB_PATH):

    init_db(db_path)

    with closing(sqlite3.connect(db_path)) as conn:

        conn.row_factory = sqlite3.Row

        rows = conn.execute("""
            SELECT module, COUNT(*) AS total
            FROM prediction_history
            GROUP BY module
        """).fetchall()

        summary = {
            "supervised": 0,
            "unsupervised": 0
        }

        for row in rows:
            summary[row["module"]] = row["total"]

        summary["total"] = (
            summary["supervised"] +
            summary["unsupervised"]
        )

    return summary
