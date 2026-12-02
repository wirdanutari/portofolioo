
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from functools import wraps

app = Flask(__name__)

# =========================
# KONFIGURASI
# =========================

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
    return render_template(
        "index.html",
        profile=Profile.query.first(),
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
# DASHBOARD + CRUD
# =========================

@app.route("/dashboard", methods=["GET", "POST"])
@login_required
def dashboard():

    if request.method == "POST":
        action = request.form.get("action")

        # UPDATE PROFIL
        if action == "update_profile":
            profile = Profile.query.first()
            name = request.form.get("name", "").strip()

            if name:
                if profile is None:
                    profile = Profile(name=name)

                profile.name = name
                profile.title = request.form.get("title", "").strip()
                profile.about = request.form.get("about", "").strip()
                profile.email = request.form.get("email", "").strip()

                db.session.add(profile)
                flash("Profil berhasil diperbarui!")
            else:
                flash("Nama profil tidak boleh kosong!")

        # TAMBAH SKILL
        elif action == "add_skill":
            name = request.form.get("name", "").strip()

            if name:
                db.session.add(Skill(name=name))
                flash("Skill berhasil ditambahkan!")
            else:
                flash("Nama skill tidak boleh kosong!")

        # EDIT SKILL
        elif action == "edit_skill":
            item = db.get_or_404(Skill, int(request.form.get("id")))
            name = request.form.get("name", "").strip()

            if name:
                item.name = name
                flash("Skill berhasil diperbarui!")
            else:
                flash("Nama skill tidak boleh kosong!")

        # HAPUS SKILL
        elif action == "delete_skill":
            item = db.get_or_404(Skill, int(request.form.get("id")))
            db.session.delete(item)
            flash("Skill berhasil dihapus!")

        # TAMBAH PENDIDIKAN
        elif action == "add_education":
            school = request.form.get("school", "").strip()

            if school:
                db.session.add(Education(
                    school=school,
                    major=request.form.get("major", "").strip(),
                    year=request.form.get("year", "").strip()
                ))
                flash("Pendidikan berhasil ditambahkan!")
            else:
                flash("Nama sekolah tidak boleh kosong!")

        # EDIT PENDIDIKAN
        elif action == "edit_education":
            item = db.get_or_404(
                Education, int(request.form.get("id"))
            )
            school = request.form.get("school", "").strip()

            if school:
                item.school = school
                item.major = request.form.get("major", "").strip()
                item.year = request.form.get("year", "").strip()
                flash("Pendidikan berhasil diperbarui!")
            else:
                flash("Nama sekolah tidak boleh kosong!")

        # HAPUS PENDIDIKAN
        elif action == "delete_education":
            item = db.get_or_404(
                Education, int(request.form.get("id"))
            )
            db.session.delete(item)
            flash("Pendidikan berhasil dihapus!")

        # TAMBAH PENGALAMAN
        elif action == "add_experience":
            position = request.form.get("position", "").strip()

            if position:
                db.session.add(Experience(
                    position=position,
                    company=request.form.get("company", "").strip(),
                    description=request.form.get("description", "").strip()
                ))
                flash("Pengalaman berhasil ditambahkan!")
            else:
                flash("Posisi tidak boleh kosong!")

        # EDIT PENGALAMAN
        elif action == "edit_experience":
            item = db.get_or_404(
                Experience, int(request.form.get("id"))
            )
            position = request.form.get("position", "").strip()

            if position:
                item.position = position
                item.company = request.form.get("company", "").strip()
                item.description = request.form.get(
                    "description", ""
                ).strip()
                flash("Pengalaman berhasil diperbarui!")
            else:
                flash("Posisi tidak boleh kosong!")

        # HAPUS PENGALAMAN
        elif action == "delete_experience":
            item = db.get_or_404(
                Experience, int(request.form.get("id"))
            )
            db.session.delete(item)
            flash("Pengalaman berhasil dihapus!")

        # TAMBAH PROYEK
        elif action == "add_project":
            name = request.form.get("name", "").strip()

            if name:
                db.session.add(Project(
                    name=name,
                    description=request.form.get(
                        "description", ""
                    ).strip(),
                    link=request.form.get("link", "").strip()
                ))
                flash("Proyek berhasil ditambahkan!")
            else:
                flash("Nama proyek tidak boleh kosong!")

        # EDIT PROYEK
        elif action == "edit_project":
            item = db.get_or_404(
                Project, int(request.form.get("id"))
            )
            name = request.form.get("name", "").strip()

            if name:
                item.name = name
                item.description = request.form.get(
                    "description", ""
                ).strip()
                item.link = request.form.get("link", "").strip()
                flash("Proyek berhasil diperbarui!")
            else:
                flash("Nama proyek tidak boleh kosong!")

        # HAPUS PROYEK
        elif action == "delete_project":
            item = db.get_or_404(
                Project, int(request.form.get("id"))
            )
            db.session.delete(item)
            flash("Proyek berhasil dihapus!")

        db.session.commit()
        return redirect(url_for("dashboard"))

    # MENAMPILKAN SEMUA DATA LAMA
    return render_template(
        "dashboard.html",
        profile=Profile.query.first(),
        skills=Skill.query.all(),
        educations=Education.query.all(),
        experiences=Experience.query.all(),
        projects=Project.query.all(),
        total_skill=Skill.query.count(),
        total_education=Education.query.count(),
        total_experience=Experience.query.count(),
        total_project=Project.query.count()
    )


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
