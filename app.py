
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from functools import wraps

app = Flask(__name__)

# KONFIGURASI
app.config["SECRET_KEY"] = "wirdan-portfolio-secret"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///portfolio.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# =========================
# DATABASE MODEL
# =========================

class Profile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    title = db.Column(db.String(150))
    about = db.Column(db.Text)
    email = db.Column(db.String(100))
    photo = db.Column(db.String(200))


class Skill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)


class Education(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    school = db.Column(db.String(150), nullable=False)
    major = db.Column(db.String(150))
    year = db.Column(db.String(50))


class Experience(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    position = db.Column(db.String(150), nullable=False)
    company = db.Column(db.String(150))
    description = db.Column(db.Text)


class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    link = db.Column(db.String(250))


# =========================
# LOGIN ADMIN
# =========================

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "wirdan123"


def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("login"))
        return function(*args, **kwargs)
    return wrapper


# =========================
# HALAMAN UTAMA
# =========================

@app.route("/")
def home():
    profile = Profile.query.first()

    return render_template(
        "index.html",
        profile=profile,
        skills=Skill.query.all(),
        education=Education.query.all(),
        experiences=Experience.query.all(),
        projects=Project.query.all()
    )


# =========================
# LOGIN
# =========================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect(url_for("dashboard"))

        flash("Username atau password salah!")

    return render_template("login.html")


# =========================
# DASHBOARD
# =========================

@app.route("/dashboard")
@login_required
def dashboard():

    return render_template(
        "dashboard.html",
        total_skill=Skill.query.count(),
        total_education=Education.query.count(),
        total_experience=Experience.query.count(),
        total_project=Project.query.count()
    )


# =========================
# CRUD SKILLS
# =========================

@app.route("/admin/skills", methods=["GET", "POST"])
@login_required
def manage_skills():

    if request.method == "POST":
        name = request.form.get("name", "").strip()

        if name:
            db.session.add(Skill(name=name))
            db.session.commit()
            flash("Skill berhasil ditambahkan!")
        else:
            flash("Nama skill tidak boleh kosong!")

        return redirect(url_for("manage_skills"))

    return render_template(
        "admin/skills.html",
        skills=Skill.query.all(),
        edit_skill=None
    )


@app.route("/admin/skills/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit_skill(id):

    skill = db.get_or_404(Skill, id)

    if request.method == "POST":
        name = request.form.get("name", "").strip()

        if name:
            skill.name = name
            db.session.commit()
            flash("Skill berhasil diperbarui!")
            return redirect(url_for("manage_skills"))

        flash("Nama skill tidak boleh kosong!")

    return render_template(
        "admin/skills.html",
        skills=Skill.query.all(),
        edit_skill=skill
    )


@app.route("/admin/skills/delete/<int:id>", methods=["POST"])
@login_required
def delete_skill(id):

    skill = db.get_or_404(Skill, id)

    db.session.delete(skill)
    db.session.commit()

    flash("Skill berhasil dihapus!")
    return redirect(url_for("manage_skills"))


# =========================
# CRUD EDUCATION
# =========================

@app.route("/admin/education", methods=["GET", "POST"])
@login_required
def manage_education():

    if request.method == "POST":
        school = request.form.get("school", "").strip()
        major = request.form.get("major", "").strip()
        year = request.form.get("year", "").strip()

        if school:
            education = Education(
                school=school,
                major=major,
                year=year
            )
            db.session.add(education)
            db.session.commit()
            flash("Pendidikan berhasil ditambahkan!")
        else:
            flash("Nama sekolah atau universitas tidak boleh kosong!")

        return redirect(url_for("manage_education"))

    return render_template(
        "admin/education.html",
        educations=Education.query.all(),
        edit_education=None
    )


@app.route("/admin/education/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit_education(id):

    education = db.get_or_404(Education, id)

    if request.method == "POST":
        school = request.form.get("school", "").strip()
        major = request.form.get("major", "").strip()
        year = request.form.get("year", "").strip()

        if school:
            education.school = school
            education.major = major
            education.year = year

            db.session.commit()
            flash("Pendidikan berhasil diperbarui!")
            return redirect(url_for("manage_education"))

        flash("Nama sekolah atau universitas tidak boleh kosong!")

    return render_template(
        "admin/education.html",
        educations=Education.query.all(),
        edit_education=education
    )


@app.route("/admin/education/delete/<int:id>", methods=["POST"])
@login_required
def delete_education(id):

    education = db.get_or_404(Education, id)

    db.session.delete(education)
    db.session.commit()

    flash("Data pendidikan berhasil dihapus!")
    return redirect(url_for("manage_education"))

# =========================
# CRUD EXPERIENCE
# =========================

@app.route("/admin/experience", methods=["GET", "POST"])
@login_required
def manage_experience():

    if request.method == "POST":
        position = request.form.get("position", "").strip()
        company = request.form.get("company", "").strip()
        description = request.form.get("description", "").strip()

        if position:
            experience = Experience(
                position=position,
                company=company,
                description=description
            )
            db.session.add(experience)
            db.session.commit()
            flash("Pengalaman berhasil ditambahkan!")
        else:
            flash("Posisi tidak boleh kosong!")

        return redirect(url_for("manage_experience"))

    return render_template(
        "admin/experience.html",
        experiences=Experience.query.all(),
        edit_experience=None
    )


@app.route("/admin/experience/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit_experience(id):

    experience = db.get_or_404(Experience, id)

    if request.method == "POST":
        position = request.form.get("position", "").strip()

        if position:
            experience.position = position
            experience.company = request.form.get("company", "").strip()
            experience.description = request.form.get("description", "").strip()

            db.session.commit()
            flash("Pengalaman berhasil diperbarui!")
            return redirect(url_for("manage_experience"))

        flash("Posisi tidak boleh kosong!")

    return render_template(
        "admin/experience.html",
        experiences=Experience.query.all(),
        edit_experience=experience
    )


@app.route("/admin/experience/delete/<int:id>", methods=["POST"])
@login_required
def delete_experience(id):

    experience = db.get_or_404(Experience, id)

    db.session.delete(experience)
    db.session.commit()

    flash("Pengalaman berhasil dihapus!")
    return redirect(url_for("manage_experience"))

# =========================
# CRUD PROJECTS
# =========================

@app.route("/admin/projects", methods=["GET", "POST"])
@login_required
def manage_projects():

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        link = request.form.get("link", "").strip()

        if name:
            project = Project(
                name=name,
                description=description,
                link=link
            )
            db.session.add(project)
            db.session.commit()
            flash("Proyek berhasil ditambahkan!")
        else:
            flash("Nama proyek tidak boleh kosong!")

        return redirect(url_for("manage_projects"))

    return render_template(
        "admin/projects.html",
        projects=Project.query.all(),
        edit_project=None
    )


@app.route("/admin/projects/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit_project(id):

    project = db.get_or_404(Project, id)

    if request.method == "POST":
        name = request.form.get("name", "").strip()

        if name:
            project.name = name
            project.description = request.form.get("description", "").strip()
            project.link = request.form.get("link", "").strip()

            db.session.commit()
            flash("Proyek berhasil diperbarui!")
            return redirect(url_for("manage_projects"))

        flash("Nama proyek tidak boleh kosong!")

    return render_template(
        "admin/projects.html",
        projects=Project.query.all(),
        edit_project=project
    )


@app.route("/admin/projects/delete/<int:id>", methods=["POST"])
@login_required
def delete_project(id):

    project = db.get_or_404(Project, id)

    db.session.delete(project)
    db.session.commit()

    flash("Proyek berhasil dihapus!")
    return redirect(url_for("manage_projects"))

@app.route("/admin/profile", methods=["GET", "POST"])
@login_required
def admin_profile():
    profile = Profile.query.first()

    if request.method == "POST":
        if profile is None:
            profile = Profile()

        profile.name = request.form.get("name")
        profile.title = request.form.get("title")
        profile.about = request.form.get("about")
        profile.email = request.form.get("email")

        db.session.add(profile)
        db.session.commit()

        flash("Profil berhasil diperbarui!", "success")
        return redirect(url_for("admin_profile"))

    return render_template("admin/profile.html", profile=profile)

# =========================
# LOGOUT
# =========================

@app.route("/logout")
@login_required
def logout():
    session.clear()
    return redirect(url_for("login"))


# =========================
# DATABASE
# =========================

with app.app_context():
    db.create_all()


# =========================
# JALANKAN APLIKASI
# =========================

if __name__ == "__main__":
    app.run(debug=True)
