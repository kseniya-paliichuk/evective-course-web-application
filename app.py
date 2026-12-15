from flask import Flask, render_template, request, redirect, url_for, session, flash
from database import create_db
from models import Student, Discipline
import os
from dotenv import load_dotenv

app = Flask(__name__)
app.secret_key = "simple-course-project-key"

create_db()


#проверка данных формы студента
def check_student_form(form):
    full_name = form.get("full_name", "").strip()
    group_name = form.get("group_name", "").strip()
    grade_text = form.get("average_grade", "").strip()

    if full_name == "" or group_name == "" or grade_text == "":
        return None, "Заполните все поля."

    try:
        grade = float(grade_text.replace(",", "."))
    except ValueError:
        return None, "Средний балл должен быть числом."

    if grade < 0 or grade > 10:
        return None, "Средний балл должен быть от 0 до 10."

    fields = [
        "mathematics", "physics", "programming", "english", "databases"
    ]

    choices = {}
    for field in fields:
        if form.get(field) == "1":
            choices[field] = 1
        else:
            choices[field] = 0

    if sum(choices.values()) == 0:
        return None, "Выберите хотя бы одну дисциплину."

    return (full_name, group_name, grade, choices), None


@app.route("/")
def index():
    statistics = Discipline.get_statistics()
    return render_template("index.html", statistics=statistics)


@app.route("/application", methods=["GET", "POST"])
def application():
    if request.method == "POST":
        data, error = check_student_form(request.form)

        if error:
            flash(error, "error")
            return render_template(
                "student_form.html",
                disciplines=Discipline.get_all(),
                form_data=request.form,
                page_title="Заявка на факультативы"
            )

        Student.add(data[0], data[1], data[2], data[3])
        flash("Заявка успешно добавлена!", "success")
        return redirect(url_for("index"))

    return render_template(
        "student_form.html",
        disciplines=Discipline.get_all(),
        form_data={},
        page_title="Заявка на факультативы"
    )


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    load_dotenv()
    passwd = os.getenv("password")
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if username == "admin" and password == passwd:
            session["admin"] = username
            return redirect(url_for("admin_panel"))

        flash("Неправильный логин или пароль.", "error")

    return render_template("login.html")


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    return redirect(url_for("index"))


@app.route("/admin")
def admin_panel():
    if "admin" not in session:
        return redirect(url_for("admin_login"))

    search = request.args.get("search", "")
    students = Student.get_all(search)
    statistics = Discipline.get_statistics()

    return render_template(
        "admin.html",
        students=students,
        statistics=statistics,
        search=search
    )

@app.route("/admin/discipline/<int:discipline_id>")
def discipline_page(discipline_id):
    if "admin" not in session:
        return redirect(url_for("admin_login"))

    discipline = Discipline.get_one(discipline_id)

    if discipline is None:
        flash("Дисциплина не найдена.", "error")
        return redirect(url_for("admin_panel"))

    students = Student.get_by_discipline(discipline["field_name"])
    selected_students = students[:15]

    return render_template(
        "discipline.html",
        discipline=discipline,
        students=students,
        selected_students=selected_students,
        total_count=len(students)
    )

@app.route("/admin/edit/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):
    if "admin" not in session:
        return redirect(url_for("admin_login"))

    student = Student.get_one(student_id)

    if student is None:
        flash("Запись не найдена.", "error")
        return redirect(url_for("admin_panel"))

    if request.method == "POST":
        data, error = check_student_form(request.form)

        if error:
            flash(error, "error")
        else:
            Student.update(student_id, data[0], data[1], data[2], data[3])
            flash("Запись успешно изменена.", "success")
            return redirect(url_for("admin_panel"))

    if request.method == "GET":
        form_data = {
            "full_name": student["full_name"],
            "group_name": student["group_name"],
            "average_grade": student["average_grade"]
        }
        choices = Student.get_choices(student_id)
        for field, selected in choices.items():
            if selected == 1:
                form_data[field] = "1"
    else:
        form_data = request.form

    return render_template(
        "student_form.html",
        disciplines=Discipline.get_all(),
        form_data=form_data,
        page_title="Изменение записи"
    )

@app.route("/admin/delete/<int:student_id>", methods=["GET", "POST"])
def delete_student(student_id):
    if "admin" not in session:
        return redirect(url_for("admin_login"))

    student = Student.get_one(student_id)

    if student is None:
        flash("Запись не найдена.", "error")
        return redirect(url_for("admin_panel"))

    if request.method == "POST":
        Student.delete(student_id)
        flash("Запись успешно удалена.", "success")
        return redirect(url_for("admin_panel"))

    return render_template("delete_confirm.html", student=student)


if __name__ == "__main__":
    app.run(debug=True)
