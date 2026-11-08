# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "marimo",
#     "duckdb",
#     "polars",
#     "pyarrow",
# ]
# ///
"""
BabsonAI Labs — build the database.

Run with:  uv run marimo edit projects/db/build.py
"""

import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import duckdb
    import polars as pl
    from pathlib import Path

    return Path, duckdb, mo, pl


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # BabsonAI Labs · Build Database

    This notebook deletes the old `database.duckdb`, recreates it from the CSV
    files in `data/`, and prints row counts so you can verify the load.

    Run `make_data.py` first if the CSV files are missing.
    """)
    return


@app.cell
def _(Path, duckdb, pl):
    _data = Path(__file__).parent / "data"
    _db_file = _data / "database.duckdb"

    _db_file.unlink(missing_ok=True)

    # ── Load CSVs with Polars so we control the types ────────────────────────

    _people_df = pl.read_csv(_data / "people.csv", infer_schema_length=0)

    _projects_df = pl.read_csv(_data / "projects.csv", infer_schema_length=0).with_columns(
        pl.col("id").cast(pl.Int64),
        pl.col("budget").cast(pl.Float64),
        pl.col("client_name").replace("", None),
    )

    _assignments_df = pl.read_csv(_data / "assignments.csv").with_columns(
        pl.col("joined_date").cast(pl.Utf8),
    )

    _tasks_df = pl.read_csv(_data / "tasks.csv", infer_schema_length=0).with_columns(
        pl.col("id").cast(pl.Int64),
        pl.col("project_id").cast(pl.Int64),
        pl.col("assigned_to").replace("", None).cast(pl.Int64),
        pl.col("completed_date").replace("", None),
    )

    _expenses_df = pl.read_csv(_data / "expenses.csv").with_columns(
        pl.col("date").cast(pl.Utf8),
    )

    with duckdb.connect(_db_file) as _con:

        # ── Schema ───────────────────────────────────────────────────────────

        _con.execute("""
            CREATE TABLE people (
                id         INTEGER PRIMARY KEY,
                first_name VARCHAR NOT NULL,
                last_name  VARCHAR NOT NULL,
                email      VARCHAR NOT NULL UNIQUE,
                title      VARCHAR NOT NULL,
                start_date DATE    NOT NULL,
                manager_id INTEGER REFERENCES people(id)
            )
        """)

        _con.execute("""
            CREATE TABLE projects (
                id          INTEGER PRIMARY KEY,
                name        VARCHAR       NOT NULL,
                client_name VARCHAR,
                category    VARCHAR       NOT NULL
                    CHECK (category IN ('LLM app', 'data pipeline', 'internal tool')),
                budget      DECIMAL(12,2) NOT NULL CHECK (budget > 0),
                start_date  DATE          NOT NULL,
                status      VARCHAR       NOT NULL
                    CHECK (status IN ('planned', 'active', 'paused', 'done'))
            )
        """)

        _con.execute("""
            CREATE TABLE assignments (
                person_id      INTEGER NOT NULL REFERENCES people(id),
                project_id     INTEGER NOT NULL REFERENCES projects(id),
                role           VARCHAR NOT NULL,
                hours_per_week INTEGER NOT NULL
                    CHECK (hours_per_week >= 1 AND hours_per_week <= 40),
                joined_date    DATE    NOT NULL,
                PRIMARY KEY (person_id, project_id)
            )
        """)

        _con.execute("""
            CREATE TABLE tasks (
                id             INTEGER PRIMARY KEY,
                project_id     INTEGER NOT NULL REFERENCES projects(id),
                description    VARCHAR NOT NULL,
                created_date   DATE    NOT NULL,
                assigned_to    INTEGER REFERENCES people(id),
                due_date       DATE,
                completed_date DATE,
                CHECK (completed_date IS NULL OR completed_date >= created_date)
            )
        """)

        _con.execute("""
            CREATE TABLE expenses (
                id         INTEGER PRIMARY KEY,
                project_id INTEGER NOT NULL REFERENCES projects(id),
                date       DATE          NOT NULL,
                amount     DECIMAL(12,2) NOT NULL CHECK (amount > 0),
                category   VARCHAR NOT NULL
                    CHECK (category IN ('GPU cloud', 'data labeling', 'software', 'travel')),
                note       VARCHAR NOT NULL
            )
        """)

        # ── Load people one row at a time (self-referential FK) ──────────────
        # Managers must exist before the rows that reference them.
        # make_data.py orders people so each manager appears before their reports.

        for _row in _people_df.iter_rows(named=True):
            _mgr = int(_row["manager_id"]) if _row["manager_id"] else None
            _con.execute(
                "INSERT INTO people VALUES (?, ?, ?, ?, ?, ?, ?)",
                [int(_row["id"]), _row["first_name"], _row["last_name"],
                 _row["email"], _row["title"], _row["start_date"], _mgr],
            )

        # ── Load remaining tables via registered DataFrames ──────────────────

        _con.register("projects_df",    _projects_df)
        _con.register("assignments_df", _assignments_df)
        _con.register("tasks_df",       _tasks_df)
        _con.register("expenses_df",    _expenses_df)

        _con.execute("""
            INSERT INTO projects
            SELECT id, name, client_name, category, budget, start_date, status
            FROM projects_df
        """)

        _con.execute("""
            INSERT INTO assignments
            SELECT person_id, project_id, role, hours_per_week, joined_date
            FROM assignments_df
        """)

        _con.execute("""
            INSERT INTO tasks
            SELECT id, project_id, description, created_date,
                   assigned_to, due_date, completed_date
            FROM tasks_df
        """)

        _con.execute("""
            INSERT INTO expenses
            SELECT id, project_id, date, amount, category, note
            FROM expenses_df
        """)

        # ── Row-count verification ────────────────────────────────────────────
        _counts = _con.sql("""
            SELECT
                (SELECT count(*) FROM people)      AS people,
                (SELECT count(*) FROM projects)    AS projects,
                (SELECT count(*) FROM assignments) AS assignments,
                (SELECT count(*) FROM tasks)       AS tasks,
                (SELECT count(*) FROM expenses)    AS expenses
        """).pl()

    database = _db_file
    _counts
    return (database,)


@app.cell
def _(database, duckdb):
    def ask(sql: str):
        """Open the database read-only, run one query, return a Polars frame."""
        with duckdb.connect(database, read_only=True) as _con:
            return _con.sql(sql).pl()

    return (ask,)


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ## People
    """)
    return


@app.cell
def _(ask):
    ask("SELECT * FROM people ORDER BY id")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ## Projects
    """)
    return


@app.cell
def _(ask):
    ask("SELECT * FROM projects ORDER BY id")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ## Assignments — hours per person across all active projects
    """)
    return


@app.cell
def _(ask):
    ask("""
        SELECT
            p.first_name || ' ' || p.last_name AS person,
            sum(a.hours_per_week)              AS total_hours
        FROM assignments a
        JOIN people   p ON p.id = a.person_id
        JOIN projects j ON j.id = a.project_id
        WHERE j.status = 'active'
        GROUP BY person
        ORDER BY total_hours DESC
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ## Tasks — overdue and incomplete
    """)
    return


@app.cell
def _(ask):
    ask("""
        SELECT
            t.id,
            pr.name                                      AS project,
            p.first_name || ' ' || p.last_name          AS assigned_to,
            t.due_date
        FROM tasks t
        JOIN projects pr ON pr.id = t.project_id
        LEFT JOIN people p ON p.id = t.assigned_to
        WHERE t.completed_date IS NULL
          AND t.due_date < CURRENT_DATE
        ORDER BY t.due_date
        LIMIT 10
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ## Expenses — total vs budget per project
    """)
    return


@app.cell
def _(ask):
    ask("""
        SELECT
            pr.name,
            pr.budget,
            round(sum(e.amount), 2)                              AS spent,
            round(sum(e.amount) / pr.budget * 100, 1)           AS pct_used
        FROM expenses e
        JOIN projects pr ON pr.id = e.project_id
        GROUP BY pr.id, pr.name, pr.budget
        ORDER BY pct_used DESC
    """)
    return


if __name__ == "__main__":
    app.run()
