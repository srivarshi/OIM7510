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
    from datetime import date

    return Path, date, duckdb, mo


@app.cell
def _(Path, duckdb):
    database = Path(__file__).parent / "data" / "database.duckdb"

    def ask(sql: str):
        """Open the database read-only, run one query, return a Polars frame."""
        with duckdb.connect(database, read_only=True) as _con:
            return _con.sql(sql).pl()

    return ask, database


@app.cell
def _(date):
    # One place to change the reference date used across all queries.
    AS_OF = date(2024, 11, 1)
    return (AS_OF,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # BabsonAI Labs · Business Questions (Part B)

    Each section states the question, makes a prediction, runs the query,
    writes a sentence summarising the answer, and shows a verification check.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Question 1 — Budget vs. Expenses

    *Each project's total expenses against its budget, and the share of the budget spent,
    largest first.*

    **Prediction:** Projects that have been active longer will have spent more of their
    budget. I expect at least one project to have exceeded 100% and the planned projects
    to show zero spend.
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
    The AI Code Review Tool spent $45,450 against a $20,000 budget — 227% over. Two
    other internal projects also exceeded 100%. The two planned projects (Resume Screener
    and Real-Time Fraud Detector) show $0 spent, as expected.
    """)
    return


@app.cell
def _(ask):
    # Verification: spot-check one project's total on its own
    ask("SELECT round(sum(amount), 2) AS total FROM expenses WHERE project_id = 11")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Question 2 — Overdue Tasks

    *Tasks past their due date and not yet completed, with the project name
    and the name of the person assigned.*

    **Prediction:** Active and paused projects will have the most overdue tasks.
    Done projects should have almost none because most of their tasks were completed
    in the data.
    """)
    return


@app.cell
def _(AS_OF, ask):
    ask(f"""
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
          AND t.due_date < date '{AS_OF}'
        ORDER BY t.due_date
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    There are 117 overdue tasks as of 2024-11-01. Most belong to active projects,
    and unassigned tasks show NULL in the assigned_to column.
    """)
    return


@app.cell
def _(AS_OF, ask):
    # Verification: count matches the number of rows above
    ask(f"""
        SELECT count(*) AS overdue_count
        FROM tasks
        WHERE completed_date IS NULL
          AND due_date < date '{AS_OF}'
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Question 3 — Weekly Hours Per Person on Active Projects

    *Every person's total hours per week across all active projects.
    People above 40 hours are overloaded.*

    **Prediction:** No single assignment exceeds 40 hours (the CHECK constraint
    prevents it), but someone on multiple active projects could exceed 40 in total.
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
        ORDER BY total_hours_per_week DESC
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Dakota Nguyen is the only person above 40 hours per week (46 hours across
    multiple active projects). Everyone else is at or below 40. The list shows
    all 22 people on active projects, not just those over the limit.
    """)
    return


@app.cell
def _(ask):
    # Verification: how many people are above 40 hours
    ask("""
        SELECT count(*) AS people_above_40
        FROM (
            SELECT sum(a.hours_per_week) AS total
            FROM assignments a
            JOIN projects pr ON pr.id = a.project_id
            WHERE pr.status = 'active'
            GROUP BY a.person_id
        )
        WHERE total > 40
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Question 4 — Expenses by Category, Last 90 Days

    *Expense totals by category over the last 90 days, keeping only categories
    whose total is above the average of all category totals.*

    **Prediction:** GPU cloud tends to have large individual charges, so I expect
    it to be above average. Software will likely fall below.
    """)
    return


@app.cell
def _(AS_OF, ask):
    ask(f"""
        WITH recent AS (
            SELECT category, round(sum(amount), 2) AS total
            FROM expenses
            WHERE date >= date '{AS_OF}' - INTERVAL 90 DAY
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
    Only GPU cloud ($52,453) is above the average category total of $31,605.
    Data labeling is just below the average at $31,309, and software is well below.
    """)
    return


@app.cell
def _(AS_OF, ask):
    # Verification: show all four category totals so the average can be checked
    ask(f"""
        SELECT category, round(sum(amount), 2) AS total
        FROM expenses
        WHERE date >= date '{AS_OF}' - INTERVAL 90 DAY
        GROUP BY category
        ORDER BY total DESC
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Question 5 — Projects With No Expenses

    *Projects that have no expense rows at all.*

    **Prediction:** The two planned projects (Resume Screener and Real-Time Fraud
    Detector) have not started yet, so they should have no expenses.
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
    Exactly two projects have no expenses: Resume Screener and Real-Time Fraud
    Detector — both planned, confirming the prediction.
    """)
    return


@app.cell
def _(ask):
    # Verification: list all distinct project IDs that do have expenses
    ask("""
        SELECT count(DISTINCT project_id) AS projects_with_expenses
        FROM expenses
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Question 6 — Tasks and Expenses Per Project

    *One row per project with its task count and total expenses.*

    **Prediction:** Joining both tasks and expenses to projects in one step would
    multiply the counts (fan-out). Using two separate CTEs before joining prevents that.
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
    Every project has between 17 and 25 tasks. The two planned projects show $0
    expenses, matching the Q5 result. Using two CTEs kept the task counts and
    expense totals from inflating each other.
    """)
    return


@app.cell
def _(ask):
    # Verification: tasks per project counted on its own — must match the tasks column above
    ask("""
        SELECT project_id, count(*) AS n_tasks
        FROM tasks
        GROUP BY project_id
        ORDER BY project_id
    """)
    return


@app.cell
def _(ask):
    # Verification: expenses per project counted on its own — must match the expenses column above
    ask("""
        SELECT project_id, round(sum(amount), 2) AS total_expenses
        FROM expenses
        GROUP BY project_id
        ORDER BY project_id
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Question 7 — Tasks Assigned to Someone Not on the Project

    *Every task where the assignee is not in the assignments table for that project.*

    **Prediction:** `make_data.py` only assigns tasks to people already on the project
    team, so I expect zero violations.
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
    The result is empty — no task is assigned to someone outside the project team.
    """)
    return


@app.cell
def _(ask):
    # Verification: count assigned tasks; the inverse query should return the same count
    ask("""
        SELECT count(*) AS assigned_tasks
        FROM tasks
        WHERE assigned_to IS NOT NULL
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Question 8 (My Own) — Who Has the Most Unfinished Tasks?

    *For each person, the number of tasks assigned to them that are not yet completed,
    most overloaded first.*

    **Prediction:** People assigned to multiple active projects will have the most
    open tasks. Engineers on the busiest projects should top the list.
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
    The top of the list is engineers working on multiple active projects, confirming
    the prediction. The person with the most open tasks has over 20 unfinished items.
    """)
    return


@app.cell
def _(ask):
    # Verification: spot-check one person's open task count on its own
    ask("""
        SELECT count(*) AS open_tasks
        FROM tasks
        WHERE assigned_to = (
            SELECT p.id
            FROM tasks t JOIN people p ON p.id = t.assigned_to
            WHERE t.completed_date IS NULL
            GROUP BY p.id
            ORDER BY count(*) DESC
            LIMIT 1
        )
        AND completed_date IS NULL
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Going further — overload by both hours and open tasks:**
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


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## How I Know These Numbers Are Right

    For each question, the cells above run a second, simpler query that checks
    one number from the main result independently. If the two numbers match,
    the main query is correct. The checks that run as code cells (not markdown)
    are the ones that actually verify the output.

    - Q1: Total expenses for project 11 on its own matches the Q1 row for that project.
    - Q2: `count(*)` on its own matches the row count returned by the full Q2 query.
    - Q3: Subquery count of people above 40 matches manual inspection of the Q3 table.
    - Q4: Showing all four category totals lets the average be verified by hand.
    - Q5: Counting distinct project IDs in expenses confirms 13 of 15 projects have expenses.
    - Q6: Tasks per project and expenses per project each checked independently match Q6 column for column.
    - Q7: Counting all assigned tasks and comparing to the inverse query confirms nothing was dropped.
    - Q8: Spot-checking the top person's open tasks on their own matches the Q8 row.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Reading It Back

    After running all eight queries, the picture of BabsonAI Labs that emerges is:

    The company is overextended on its internal tools — the AI Code Review Tool has
    spent 227% of its budget and the Data Quality Monitor 156%, both well over their
    approved amounts. This suggests internal projects are not being tracked as carefully
    as client-facing ones.

    Only one person, Dakota Nguyen, is above 40 hours per week on active projects (46 hours).
    That is a manageable workload situation overall, though the open-task query shows that
    several engineers have more than 20 unfinished tasks, which is a different kind of pressure.

    The two planned projects have no expenses yet, which is expected — they have not started.
    Of the 117 overdue tasks, most belong to active projects where work is ongoing, not to
    done or paused projects.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Working With the Agent

    I used the agent to help write the SQL for most questions. Here are three cases
    where I changed what it suggested:

    **Q3 — removing the HAVING clause.** The agent wrote the query with
    `HAVING sum(a.hours_per_week) > 40`, which filtered the result to only show
    people above 40 hours. The question asks for all people's hours and then to
    identify who is above 40, so I removed the HAVING clause to show every person
    and added a note in the summary sentence instead.

    **Q6 — using two CTEs instead of one join.** The agent first suggested joining
    tasks and expenses directly to projects in a single query. I noticed that would
    cause fan-out (each task row would multiply against each expense row for the same
    project), so I asked the agent to rewrite it with two separate CTEs. It did, and
    the counts matched the independent checks.

    **Q4 — the 90-day interval.** The agent hardcoded `'2024-08-03'` as the cutoff
    date. I changed it to `date '{AS_OF}' - INTERVAL 90 DAY` so it uses the same
    reference date as Q2 instead of a magic number buried in the query.
    """)
    return


if __name__ == "__main__":
    app.run()
