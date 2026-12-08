# BabsonAI Labs — Database Project

## 1. Scenario

BabsonAI Labs is a 25-person AI startup that tracks its work in spreadsheets and chat threads. The founders want to answer three questions: who works on what, where the money goes, and who is overloaded. The database replaces those spreadsheets with five tables — people, projects, assignments, tasks, and expenses — so those questions can be answered with SQL instead of manual lookups across files.

## 2. Entity-Relationship Diagram

```mermaid
erDiagram
    people {
        int     id          PK
        varchar first_name
        varchar last_name
        varchar email       UK "UNIQUE"
        varchar title
        date    start_date
        int     manager_id  FK "nullable — NULL for founders"
    }

    projects {
        int        id          PK
        varchar    name
        varchar    client_name     "nullable — NULL for internal projects"
        varchar    category        "LLM app | data pipeline | internal tool"
        decimal    budget
        date       start_date
        varchar    status          "planned | active | paused | done"
    }

    assignments {
        int     person_id      PK "FK → people"
        int     project_id     PK "FK → projects"
        varchar role
        int     hours_per_week "1–40"
        date    joined_date
    }

    tasks {
        int     id             PK
        int     project_id     FK
        varchar description
        date    created_date
        int     assigned_to    FK "nullable — NULL if unassigned"
        date    due_date
        date    completed_date    "nullable — NULL until done"
    }

    expenses {
        int        id         PK
        int        project_id FK
        date       date
        decimal    amount
        varchar    category   "GPU cloud | data labeling | software | travel"
        varchar    note
    }

    people     |o--o{ people      : "reports to"
    people     ||--o{ assignments : "works on"
    projects   ||--o{ assignments : "has member"
    projects   ||--o{ tasks       : "contains"
    projects   ||--o{ expenses    : "incurs"
    people     |o--o{ tasks       : "assigned"
```

## 3. Tables

**people** — one row is one employee: their identity, title, start date, and the single person they report to (NULL for the two founders).

**projects** — one row is one engagement or internal initiative: its name, client (empty for internal work), category, approved budget, start date, and current status.

**assignments** — one row is one person working on one project: the role they play, how many hours a week they commit, and when they joined the team.

**tasks** — one row is one unit of work inside a project: a description, when it was created, who it is assigned to (if anyone), when it is due, and when it was completed (empty until then).

**expenses** — one row is one charge against a project: the date, dollar amount, spending category, and a short note explaining what it was for.

## 4. Design Choices

**Surrogate integer keys for people and projects.** The scenario says work emails change when somebody changes title. Using a surrogate `id` as the primary key means renaming a person's email is a single-column update on one row, not a cascading change through assignments and tasks.

**Composite primary key on assignments.** A person can appear on many projects and a project has many people, so the combination `(person_id, project_id)` is what makes a row unique. No surrogate key is needed.

**Self-referential foreign key on people.** `manager_id` points back to `people(id)`, which enforces the rule that a manager must already be an employee. Because DuckDB checks the constraint row-by-row during an INSERT, `build.py` loads people one at a time, ordered so every manager is inserted before the people who report to them.

One rule these tables cannot hold is that a manager must have been with the company longer than the people who report to them. The schema stores both `start_date` and `manager_id` on the same row but has no CHECK constraint connecting them — a row where `manager_id` points to someone hired later is valid SQL even though it makes no sense for the business.

When I first wrote the loading loop I tried a bulk INSERT via a registered DataFrame, following a suggestion from the agent. That failed with a foreign-key violation because DuckDB checks the self-referential constraint on every row as it is inserted, not at the end of the statement. I changed the approach to loading one row at a time, which the agent also suggested, but only after I checked the DuckDB documentation to confirm that deferred constraint checking is not supported. I also added an `assert` in `make_data.py` that verifies every manager ID appears in the CSV before the row that references it, so the file is guaranteed to be in the right order before `build.py` ever runs.

**NULL for optional fields, not empty strings.** `client_name` in projects, `assigned_to` in tasks, `completed_date` in tasks, and `manager_id` in people are all genuinely absent in some rows. Using NULL (rather than an empty string or a sentinel value like 0) lets SQL's `IS NULL` / `IS NOT NULL` work correctly and prevents those rows from being mistakenly joined or counted.

**CHECK constraints for categorical columns.** `category` and `status` in projects, `category` in expenses, and `hours_per_week` in assignments all have enumerated or bounded values. CHECK constraints enforce these at the database level so no invalid row can ever be inserted, regardless of which script or query does the writing.
