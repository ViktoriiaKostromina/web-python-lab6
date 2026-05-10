from datetime import datetime

from flask import abort, flash, redirect, render_template, request, session, url_for
from .extensions import db
from .forms import AppUserForm, CourseForm, EnrollmentForm, UserProfileForm
from .models import AppUser, Course, Enrollment, UserProfile


def normalize_role(role: str | None) -> str:
    return "admin" if role == "admin" else "user"


def get_role() -> str:
    role_from_query = request.args.get("role")
    if role_from_query in {"admin", "user"}:
        session["role"] = role_from_query
    return normalize_role(session.get("role"))


def admin_required():
    if get_role() != "admin":
        flash("Ця дія доступна тільки адміністратору.", "error")
        abort(403)


def redirect_to(endpoint: str, role: str | None = None, **values):
    target_role = normalize_role(role or session.get("role"))
    values["role"] = target_role
    return redirect(url_for(endpoint, **values))


def render_not_found(object_name: str, object_id: int):
    return render_template("not_found.html", object_name=object_name, object_id=object_id), 404


def register_routes(app):
    @app.context_processor
    def inject_role():
        role = get_role()
        return {"role": role}

    @app.errorhandler(403)
    def forbidden(_error):
        return render_template("not_found.html", object_name="сторінку", object_id="403"), 403

    @app.route("/set-role/<role>/")
    def set_role(role):
        session["role"] = normalize_role(role)
        flash(f"Роль змінено на {session['role']}.", "success")
        return redirect(request.referrer or url_for("index"))

    @app.route("/")
    def index():
        return render_template(
            "index.html",
            courses_count=Course.query.count(),
            users_count=AppUser.query.count(),
            profiles_count=UserProfile.query.count(),
            enrollments_count=Enrollment.query.count(),
        )

    @app.route("/courses/")
    def course_list():
        courses = Course.query.order_by(Course.id).all()
        return render_template("courses.html", courses=courses)

    @app.route("/courses/<int:course_id>/")
    def course_detail(course_id):
        course = Course.query.get(course_id)
        if course is None:
            return render_not_found("курс", course_id)
        current_user = AppUser.query.filter_by(role=AppUser.ROLE_USER).first()
        current_user_enrolled = False
        if current_user:
            current_user_enrolled = Enrollment.query.filter_by(user=current_user, course=course).first() is not None
        return render_template(
            "course_detail.html",
            course=course,
            course_enrollments=Enrollment.query.filter_by(course=course).order_by(Enrollment.id).all(),
            current_user_enrolled=current_user_enrolled,
        )

    @app.route("/courses/<int:course_id>/enroll/", methods=["POST"])
    def enroll_in_course(course_id):
        course = Course.query.get(course_id)
        if course is None:
            return render_not_found("курс", course_id)
        user = AppUser.query.filter_by(role=AppUser.ROLE_USER).first()
        if user is None:
            flash("Немає звичайного користувача для запису на курс.", "error")
            return redirect_to("course_detail", "user", course_id=course.id)

        existing = Enrollment.query.filter_by(user=user, course=course).first()
        if existing:
            flash("Ви вже записані на цей курс.", "info")
        else:
            enrollment = Enrollment(user=user, course=course, enrolled_at=datetime.utcnow())
            db.session.add(enrollment)
            db.session.commit()
            flash("Запис на курс створено.", "success")
        return redirect_to("course_detail", "user", course_id=course.id)

    @app.route("/admin/courses/new/", methods=["GET", "POST"])
    def course_create():
        admin_required()
        form = CourseForm()
        if form.validate_on_submit():
            course = Course(
                title=form.title.data.strip(),
                description=form.description.data.strip(),
                teacher=form.teacher.data.strip(),
                hours=form.hours.data,
                level=form.level.data,
                tags=", ".join(tag.strip().lower() for tag in form.tags.data.split(",") if tag.strip()),
            )
            db.session.add(course)
            db.session.commit()
            flash("Курс створено.", "success")
            return redirect_to("course_detail", "admin", course_id=course.id)
        return render_template("course_form.html", form=form, form_title="Додати курс")

    @app.route("/admin/courses/<int:course_id>/edit/", methods=["GET", "POST"])
    def course_update(course_id):
        admin_required()
        course = Course.query.get(course_id)
        if course is None:
            return render_not_found("курс", course_id)
        form = CourseForm(obj=course)
        if form.validate_on_submit():
            course.title = form.title.data.strip()
            course.description = form.description.data.strip()
            course.teacher = form.teacher.data.strip()
            course.hours = form.hours.data
            course.level = form.level.data
            course.tags = ", ".join(tag.strip().lower() for tag in form.tags.data.split(",") if tag.strip())
            db.session.commit()
            flash("Курс оновлено.", "success")
            return redirect_to("course_detail", "admin", course_id=course.id)
        return render_template("course_form.html", form=form, form_title="Змінити курс")

    @app.route("/admin/courses/<int:course_id>/delete/", methods=["POST"])
    def course_delete(course_id):
        admin_required()
        course = Course.query.get(course_id)
        if course is None:
            return render_not_found("курс", course_id)
        db.session.delete(course)
        db.session.commit()
        flash("Курс видалено.", "success")
        return redirect_to("course_list", "admin")

    @app.route("/users/")
    def user_list():
        users = AppUser.query.order_by(AppUser.id).all()
        return render_template("users.html", users=users)

    @app.route("/admin/users/new/", methods=["GET", "POST"])
    def user_create():
        admin_required()
        form = AppUserForm()
        if form.validate_on_submit():
            user = AppUser(
                username=form.username.data.strip(),
                full_name=form.full_name.data.strip(),
                role=form.role.data,
            )
            db.session.add(user)
            db.session.commit()
            flash("Користувача створено.", "success")
            return redirect_to("user_list", "admin")
        return render_template("user_form.html", form=form, form_title="Додати користувача")

    @app.route("/admin/users/<int:user_id>/edit/", methods=["GET", "POST"])
    def user_update(user_id):
        admin_required()
        user = AppUser.query.get(user_id)
        if user is None:
            return render_not_found("користувача", user_id)
        form = AppUserForm(original_user_id=user.id, obj=user)
        if form.validate_on_submit():
            user.username = form.username.data.strip()
            user.full_name = form.full_name.data.strip()
            user.role = form.role.data
            db.session.commit()
            flash("Користувача оновлено.", "success")
            return redirect_to("user_list", "admin")
        return render_template("user_form.html", form=form, form_title="Змінити користувача")

    @app.route("/admin/users/<int:user_id>/delete/", methods=["POST"])
    def user_delete(user_id):
        admin_required()
        user = AppUser.query.get(user_id)
        if user is None:
            return render_not_found("користувача", user_id)
        db.session.delete(user)
        db.session.commit()
        flash("Користувача видалено.", "success")
        return redirect_to("user_list", "admin")

    @app.route("/profiles/")
    def profile_list():
        profiles = UserProfile.query.order_by(UserProfile.id).all()
        return render_template("profiles.html", profiles=profiles)

    @app.route("/admin/profiles/new/", methods=["GET", "POST"])
    def profile_create():
        admin_required()
        form = UserProfileForm()
        if form.validate_on_submit():
            profile = UserProfile(
                user_id=form.user_id.data,
                email=form.email.data,
                phone=form.phone.data,
                city=form.city.data,
            )
            db.session.add(profile)
            db.session.commit()
            flash("Профіль створено.", "success")
            return redirect_to("profile_list", "admin")
        return render_template("profile_form.html", form=form, form_title="Додати профіль")

    @app.route("/admin/profiles/<int:profile_id>/edit/", methods=["GET", "POST"])
    def profile_update(profile_id):
        admin_required()
        profile = UserProfile.query.get(profile_id)
        if profile is None:
            return render_not_found("профіль", profile_id)
        form = UserProfileForm(original_profile_id=profile.id, obj=profile)
        if form.validate_on_submit():
            profile.user_id = form.user_id.data
            profile.email = form.email.data
            profile.phone = form.phone.data
            profile.city = form.city.data
            db.session.commit()
            flash("Профіль оновлено.", "success")
            return redirect_to("profile_list", "admin")
        return render_template("profile_form.html", form=form, form_title="Змінити профіль")

    @app.route("/admin/profiles/<int:profile_id>/delete/", methods=["POST"])
    def profile_delete(profile_id):
        admin_required()
        profile = UserProfile.query.get(profile_id)
        if profile is None:
            return render_not_found("профіль", profile_id)
        db.session.delete(profile)
        db.session.commit()
        flash("Профіль видалено.", "success")
        return redirect_to("profile_list", "admin")

    @app.route("/enrollments/")
    def enrollment_list():
        enrollments = Enrollment.query.order_by(Enrollment.id).all()
        return render_template("enrollments.html", enrollments=enrollments)

    @app.route("/admin/enrollments/new/", methods=["GET", "POST"])
    def enrollment_create():
        admin_required()
        form = EnrollmentForm()
        if form.validate_on_submit():
            enrollment = Enrollment(
                user_id=form.user_id.data,
                course_id=form.course_id.data,
                enrolled_at=form.enrolled_at.data,
            )
            db.session.add(enrollment)
            db.session.commit()
            flash("Запис створено.", "success")
            return redirect_to("enrollment_list", "admin")
        return render_template("enrollment_form.html", form=form, form_title="Додати запис")

    @app.route("/admin/enrollments/<int:enrollment_id>/edit/", methods=["GET", "POST"])
    def enrollment_update(enrollment_id):
        admin_required()
        enrollment = Enrollment.query.get(enrollment_id)
        if enrollment is None:
            return render_not_found("запис", enrollment_id)
        form = EnrollmentForm(original_enrollment_id=enrollment.id, obj=enrollment)
        if form.validate_on_submit():
            enrollment.user_id = form.user_id.data
            enrollment.course_id = form.course_id.data
            enrollment.enrolled_at = form.enrolled_at.data
            db.session.commit()
            flash("Запис оновлено.", "success")
            return redirect_to("enrollment_list", "admin")
        return render_template("enrollment_form.html", form=form, form_title="Змінити запис")

    @app.route("/admin/enrollments/<int:enrollment_id>/delete/", methods=["POST"])
    def enrollment_delete(enrollment_id):
        admin_required()
        enrollment = Enrollment.query.get(enrollment_id)
        if enrollment is None:
            return render_not_found("запис", enrollment_id)
        db.session.delete(enrollment)
        db.session.commit()
        flash("Запис видалено.", "success")
        return redirect_to("enrollment_list", "admin")

    @app.route("/search/")
    def search():
        query = request.args.get("q", "").strip()
        courses = []
        if query:
            pattern = f"%{query}%"
            courses = Course.query.filter(
                Course.title.ilike(pattern) | Course.description.ilike(pattern)
            ).all()
        return render_template("courses.html", courses=courses, search_query=query, is_search=True)

    @app.route("/about/")
    def about():
        return render_template("about.html")
