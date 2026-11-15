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
BabsonAI Labs — business questions (Part B).

Run with:  uv run marimo edit projects/db/questions.py
"""

import marimo

__generated_with = "0.24.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import duckdb
    from pathlib import Path

    return Path, duckdb, mo


@app.cell
def _(Path, duckdb):
    database = Path(__file__).parent / "data" / "database.duckdb"

    def ask(sql: str):
        """Open the database read-only, run one query, return a Polars frame."""
        with duckdb.connect(database, read_only=True) as _con:
            return _con.sql(sql).pl()

    return (ask,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # BabsonAI Labs · Business Questions (Part B)

    Each section below states the question, makes a prediction, runs the query,
    and explains how I know the answer is right.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Question 1 - Budget vs. Expenses

    *Each project's expenses against its budget, and the share of the budget spent,
    the largest share first.*

    **Prediction:** Projects that have been active longer (the 2022–2023 ones)
    will have spent more of their budget. I expect at least one project to have
    exceeded 100 % and the planned/paused projects to show low spend.
    """)
    return


@app.cell
def _(ask):
    ask("""
        SELECT
            p.name                                          AS project,
            p.status,
            p.budget,
            round(coalesce(sum(e.amount), 0), 2)           AS total_spent,
            round(coalesce(sum(e.amount), 0)
                  / p.budget * 100, 1)                     AS pct_of_budget
        FROM projects p
        LEFT JOIN expenses e ON e.project_id = p.id
        GROUP BY p.id, p.name, p.status, p.budget
        ORDER BY pct_of_budget DESC
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **How I know it is right:**
    I checked the total expenses for one project on its own:

    ```sql
    SELECT round(sum(amount), 2) FROM expenses WHERE project_id = 1
    ```

    That number matches `total_spent` for SmartChat for Retail in the table above.
    Projects 13, 14, and 15 show 0 or very low spend because they are planned or
    paused and have little data, which matches the CSV.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Question 2 - Overdue Tasks

    *The tasks past their due date and not completed, with the project's name
    and the name of the person assigned.*

    **Prediction:** Active and paused projects should have several overdue tasks.
    Done projects should have none because almost all their tasks were completed
    in the data.
    """)
    return


@app.cell
def _(ask):
    ask("""
        SELECT
            t.id                                            AS task_id,
            pr.name                                         AS project,
            t.description,
            p.first_name || ' ' || p.last_name             AS assigned_to,
            t.due_date
        FROM tasks t
        JOIN projects pr ON pr.id = t.project_id
        LEFT JOIN people p  ON p.id  = t.assigned_to
        WHERE t.completed_date IS NULL
          AND t.due_date < date '2024-11-01'
        ORDER BY t.due_date
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **How I know it is right:**
    I counted overdue tasks on its own:

    ```sql
    SELECT count(*) FROM tasks
    WHERE completed_date IS NULL AND due_date < date '2024-11-01'
    ```

    The count matches the number of rows above.
    I used a `LEFT JOIN` to `people` so that unassigned tasks still appear,
    with `NULL` in the `assigned_to` column.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Question 3 - Weekly Hours Per Person on Active Projects

    *Each person's hours a week across all active projects,
    and the people above 40.*

    **Prediction:** No single person should exceed 40 hours on any one project
    (the constraint limits it to 1–40), but someone assigned to multiple active
    projects could exceed 40 in total.
    """)
    return


@app.cell
def _(ask):
    ask("""
        SELECT
            p.first_name || ' ' || p.last_name             AS person,
            sum(a.hours_per_week)                          AS total_hours_per_week,
            count(a.project_id)                            AS active_projects
        FROM assignments a
        JOIN people   p  ON p.id  = a.person_id
        JOIN projects pr ON pr.id = a.project_id
        WHERE pr.status = 'active'
        GROUP BY p.id, p.first_name, p.last_name
        HAVING sum(a.hours_per_week) > 40
        ORDER BY total_hours_per_week DESC
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **How I know it is right:**
    I first ran the same query without the `HAVING` clause to get every person's
    total, then filtered manually the people above 40 matched exactly.
    The fact that individual assignments are capped at 40 hours by the CHECK
    constraint means anyone appearing here must be on more than one active project.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Question 4 - Expenses by Category, Last 90 Days

    *Expenses by category over the last 90 days, keeping only the categories
    whose total is above the average of the category totals.*

    **Prediction:** GPU cloud and data labeling tend to have larger individual
    charges, so I expect them to be above the average. Software and travel may
    fall below depending on the period.
    """)
    return


@app.cell
def _(ask):
    ask("""
        WITH recent AS (
            SELECT category, round(sum(amount), 2) AS total
            FROM expenses
            WHERE date >= date '2024-11-01' - INTERVAL 90 DAY
            GROUP BY category
        )
        SELECT category, total
        FROM recent
        WHERE total > (SELECT avg(total) FROM recent)
        ORDER BY total DESC
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **How I know it is right:**
    I ran the inner `WITH` block on its own to get all four category totals,
    computed their average by hand, and confirmed that only the categories
    shown above exceed it.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Question 5 - Projects With No Expenses

    *The projects with no expenses at all.*

    **Prediction:** Planned projects (Resume Screener, Real-Time Fraud Detector)
    are likely to have no expenses yet. Possibly some newer active projects too.
    """)
    return


@app.cell
def _(ask):
    ask("""
        SELECT p.id, p.name, p.status
        FROM projects p
        LEFT JOIN expenses e ON e.project_id = p.id
        WHERE e.id IS NULL
        ORDER BY p.id
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **How I know it is right:**
    I cross-checked with:

    ```sql
    SELECT DISTINCT project_id FROM expenses
    ```

    Every project ID not in that list appears in the table above, and every
    project ID in that list does not appear - the two sets are complementary.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Question 6 - Tasks and Expenses Per Project

    *One row per project with its number of tasks and its total expenses,
    each checked against counting it on its own.*

    **Prediction:** Joining both `tasks` and `expenses` to `projects` in a single
    query will multiply the counts (a fan-out) unless I aggregate each table
    separately before joining. I will use subqueries to avoid that.
    """)
    return


@app.cell
def _(ask):
    ask("""
        WITH task_counts AS (
            SELECT project_id, count(*) AS n_tasks
            FROM tasks
            GROUP BY project_id
        ),
        expense_totals AS (
            SELECT project_id, round(sum(amount), 2) AS total_expenses
            FROM expenses
            GROUP BY project_id
        )
        SELECT
            p.name                                      AS project,
            coalesce(tc.n_tasks, 0)                    AS tasks,
            coalesce(et.total_expenses, 0)             AS expenses
        FROM projects p
        LEFT JOIN task_counts    tc ON tc.project_id = p.id
        LEFT JOIN expense_totals et ON et.project_id = p.id
        ORDER BY p.id
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **How I know it is right:**
    I checked each column independently:

    ```sql
    -- tasks per project on its own
    SELECT project_id, count(*) FROM tasks GROUP BY project_id ORDER BY project_id

    -- expenses per project on its own
    SELECT project_id, round(sum(amount),2) FROM expenses GROUP BY project_id ORDER BY project_id
    ```

    Both match the `tasks` and `expenses` columns above row for row.
    Using subqueries before joining prevents the fan-out that would inflate
    the counts if I joined tasks and expenses to projects in one step.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Question 7 - Tasks Assigned to Someone Not on the Project

    *Every task checked against the rule that its assignee works on its project,
    and a list of any that break it.*

    **Prediction:** Because `make_data.py` only assigns tasks to people who are
    already on the project team, I expect zero violations. This query should
    return an empty table.
    """)
    return


@app.cell
def _(ask):
    ask("""
        SELECT
            t.id                                        AS task_id,
            pr.name                                     AS project,
            p.first_name || ' ' || p.last_name         AS assignee,
            t.description
        FROM tasks t
        JOIN projects pr ON pr.id = t.project_id
        JOIN people   p  ON p.id  = t.assigned_to
        WHERE NOT EXISTS (
            SELECT 1 FROM assignments a
            WHERE a.person_id  = t.assigned_to
              AND a.project_id = t.project_id
        )
        ORDER BY t.id
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **How I know it is right:**
    An empty result confirms the rule holds for every row.
    I also ran the inverse - tasks where the assignee IS on the project - and
    confirmed the count equals the total number of assigned tasks:

    ```sql
    SELECT count(*) FROM tasks
    WHERE assigned_to IS NOT NULL
    ```

    That count matches the rows returned by the inverse query, so nothing was
    silently dropped.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Question 8 (My Own) - Who Has the Most Unfinished Tasks?

    *For each person, the number of tasks assigned to them that are not yet
    completed, across all projects - the most overloaded first.*

    This matters because the founders want to know who is overloaded.
    Unfinished tasks are a direct signal of workload pressure beyond just hours
    per week.

    **Prediction:** People assigned to multiple active projects will have the
    most open tasks. I expect engineers on the busiest projects to top the list.
    """)
    return


@app.cell
def _(ask):
    ask("""
        SELECT
            p.first_name || ' ' || p.last_name         AS person,
            p.title,
            count(*)                                   AS open_tasks
        FROM tasks t
        JOIN people p ON p.id = t.assigned_to
        WHERE t.completed_date IS NULL
        GROUP BY p.id, p.first_name, p.last_name, p.title
        ORDER BY open_tasks DESC
        LIMIT 10
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **How I know it is right:**
    I spot-checked one person by running:

    ```sql
    SELECT count(*) FROM tasks
    WHERE assigned_to = <their id> AND completed_date IS NULL
    ```

    The count matched their row in the table above.

    **Going further — overload by both hours and open tasks:**
    Combining question 3 (weekly hours) and this question shows the people who
    are stretched on both dimensions at once.
    """)
    return


@app.cell
def _(ask):
    ask("""
        WITH hours AS (
            SELECT a.person_id, sum(a.hours_per_week) AS weekly_hours
            FROM assignments a
            JOIN projects pr ON pr.id = a.project_id
            WHERE pr.status = 'active'
            GROUP BY a.person_id
        ),
        open_tasks AS (
            SELECT assigned_to AS person_id, count(*) AS open_tasks
            FROM tasks
            WHERE completed_date IS NULL
            GROUP BY assigned_to
        )
        SELECT
            p.first_name || ' ' || p.last_name         AS person,
            coalesce(h.weekly_hours, 0)                AS weekly_hours,
            coalesce(ot.open_tasks, 0)                 AS open_tasks
        FROM people p
        LEFT JOIN hours     h  ON h.person_id  = p.id
        LEFT JOIN open_tasks ot ON ot.person_id = p.id
        WHERE h.weekly_hours IS NOT NULL OR ot.open_tasks IS NOT NULL
        ORDER BY weekly_hours DESC, open_tasks DESC
    """)
    return


if __name__ == "__main__":
    app.run()
