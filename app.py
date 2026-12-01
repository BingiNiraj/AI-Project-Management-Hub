
from flask import Flask, render_template, request, redirect, url_for
from database import get_connection, initialize_database

app = Flask(__name__)

# Initialize SQLite database
initialize_database()

STATUSES = ["To-do", "On Progress", "In Review", "Completed"]
PRIORITIES = ["High", "Medium", "Low"]


# ==============================
# HOME / DASHBOARD
# ==============================

@app.route("/")
def home():
    connection = get_connection()

    selected_project = request.args.get("project_id", "").strip()

    # Get all projects with their task progress
    project_rows = connection.execute("""
        SELECT
            projects.*,
            COUNT(tasks.id) AS total_tasks,
            SUM(
                CASE
                    WHEN tasks.status = 'Completed' THEN 1
                    ELSE 0
                END
            ) AS completed_tasks
        FROM projects
        LEFT JOIN tasks ON projects.id = tasks.project_id
        GROUP BY projects.id
        ORDER BY projects.id DESC
    """).fetchall()

    projects = []

    for row in project_rows:
        project = dict(row)

        total = project["total_tasks"]
        completed = project["completed_tasks"] or 0

        project["progress"] = (
            round((completed / total) * 100)
            if total > 0 else 0
        )

        projects.append(project)

    # Get tasks and their project names
    query = """
        SELECT
            tasks.*,
            projects.name AS project_name
        FROM tasks
        LEFT JOIN projects ON tasks.project_id = projects.id
    """

    if selected_project.isdigit():
        query += " WHERE tasks.project_id = ?"

        task_rows = connection.execute(
            query + " ORDER BY tasks.id DESC",
            (int(selected_project),)
        ).fetchall()
    else:
        selected_project = ""

        task_rows = connection.execute(
            query + " ORDER BY tasks.id DESC"
        ).fetchall()

    tasks = [dict(row) for row in task_rows]

    connection.close()

    # Dashboard statistics
    task_count = len(tasks)

    completed_count = sum(
        1 for task in tasks
        if task["status"] == "Completed"
    )

    pending_count = task_count - completed_count

    return render_template(
        "index.html",
        projects=projects,
        project_count=len(projects),
        tasks=tasks,
        task_count=task_count,
        completed_count=completed_count,
        pending_count=pending_count,
        selected_project=selected_project
    )


# ==============================
# CREATE PROJECT
# ==============================

@app.route("/create-project", methods=["POST"], endpoint="create_project")
@app.route("/add_project", methods=["POST"], endpoint="add_project")
def create_project():

    project_name = request.form.get(
        "project_name", ""
    ).strip()

    project_description = request.form.get(
        "project_description", ""
    ).strip()

    if project_name:
        connection = get_connection()

        connection.execute(
            """
            INSERT INTO projects (name, description)
            VALUES (?, ?)
            """,
            (project_name, project_description)
        )

        connection.commit()
        connection.close()

    return redirect(url_for("home"))


# ==============================
# CREATE TASK
# ==============================

@app.route("/create-task", methods=["POST"], endpoint="create_task")
@app.route("/add_task", methods=["POST"], endpoint="add_task")
def create_task():

    title = request.form.get(
        "task_title", ""
    ).strip()

    description = request.form.get(
        "task_description", ""
    ).strip()

    selected_project = request.form.get(
        "project_id", ""
    ).strip()

    priority = request.form.get(
        "priority", "Medium"
    )

    status = request.form.get(
        "status", "To-do"
    )

    if priority not in PRIORITIES:
        priority = "Medium"

    if status not in STATUSES:
        status = "To-do"

    project_id = (
        int(selected_project)
        if selected_project.isdigit()
        else None
    )

    if title:
        connection = get_connection()

        connection.execute(
            """
            INSERT INTO tasks
            (
                title,
                description,
                completed,
                project_id,
                priority,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                title,
                description,
                1 if status == "Completed" else 0,
                project_id,
                priority,
                status
            )
        )

        connection.commit()
        connection.close()

    return redirect(url_for("home"))


# ==============================
# UPDATE TASK STATUS
# ==============================

@app.route(
    "/update-status/<int:task_id>",
    methods=["POST"],
    endpoint="update_status"
)
def update_status(task_id):

    status = request.form.get("status")

    if status in STATUSES:
        connection = get_connection()

        connection.execute(
            """
            UPDATE tasks
            SET status = ?, completed = ?
            WHERE id = ?
            """,
            (
                status,
                1 if status == "Completed" else 0,
                task_id
            )
        )

        connection.commit()
        connection.close()

    return redirect(url_for("home"))


# ==============================
# COMPLETE TASK
# ==============================

@app.route("/complete-task/<int:task_id>", methods=["POST"])
def complete_task(task_id):

    connection = get_connection()

    connection.execute(
        """
        UPDATE tasks
        SET completed = 1,
            status = 'Completed'
        WHERE id = ?
        """,
        (task_id,)
    )

    connection.commit()
    connection.close()

    return redirect(url_for("home"))


# ==============================
# EDIT TASK
# ==============================


# EDIT TASK
@app.route("/edit-task/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id):

    connection = get_connection()

    task_row = connection.execute(
        "SELECT * FROM tasks WHERE id = ?",
        (task_id,)
    ).fetchone()

    if task_row is None:
        connection.close()
        return redirect(url_for("home"))

    if request.method == "POST":

        title = request.form.get("task_title", "").strip()
        description = request.form.get(
            "task_description", ""
        ).strip()

        priority = request.form.get("priority", "Medium")
        status = request.form.get("status", "To-do")

        if priority not in PRIORITIES:
            priority = "Medium"

        if status not in STATUSES:
            status = "To-do"

        if title:

            connection.execute("""
                UPDATE tasks
                SET title = ?,
                    description = ?,
                    priority = ?,
                    status = ?,
                    completed = ?
                WHERE id = ?
            """, (
                title,
                description,
                priority,
                status,
                1 if status == "Completed" else 0,
                task_id
            ))

            connection.commit()

        connection.close()
        return redirect(url_for("home"))

    task = dict(task_row)
    connection.close()

    return render_template("edit_task.html", task=task)



# ==============================
# DELETE TASK
# ==============================

@app.route(
    "/delete-task/<int:task_id>",
    methods=["POST"],
    endpoint="delete_task"
)
@app.route("/delete_task/<int:task_id>", methods=["POST"])
def delete_task(task_id):

    connection = get_connection()

    connection.execute(
        "DELETE FROM tasks WHERE id = ?",
        (task_id,)
    )

    connection.commit()
    connection.close()

    return redirect(url_for("home"))


# ==============================
# RUN APPLICATION
# ==============================

# DELETE PROJECT
@app.route("/delete-project/<int:project_id>", methods=["POST"])
def delete_project(project_id):

    connection = get_connection()

    # Keep tasks, but remove their project association
    connection.execute(
        "UPDATE tasks SET project_id = NULL WHERE project_id = ?",
        (project_id,)
    )

    # Delete the project
    connection.execute(
        "DELETE FROM projects WHERE id = ?",
        (project_id,)
    )

    connection.commit()
    connection.close()

    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)
