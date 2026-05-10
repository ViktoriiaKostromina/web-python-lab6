from datetime import datetime

from .extensions import db
from .models import AppUser, Course, Enrollment, UserProfile


def seed_database() -> None:
    if AppUser.query.first() or Course.query.first():
        return

    admin = AppUser(username="admin", full_name="Адміністратор", role=AppUser.ROLE_ADMIN)
    student = AppUser(username="student", full_name="Вікторія Костроміна", role=AppUser.ROLE_USER)
    guest = AppUser(username="guest", full_name="Олег Мельник", role=AppUser.ROLE_USER)
    db.session.add_all([admin, student, guest])
    db.session.flush()

    db.session.add_all(
        [
            UserProfile(user=admin, email="admin@example.com", phone="+380501112233", city="Київ"),
            UserProfile(user=student, email="student@example.com", phone="+380502223344", city="Одеса"),
            UserProfile(user=guest, email="guest@example.com", phone="+380503334455", city="Львів"),
        ]
    )

    python_course = Course(
        title="Основи Python",
        description="Базові конструкції мови Python, функції, списки та прості програми.",
        teacher="Іван Петренко",
        hours=36,
        level=Course.LEVEL_BEGINNER,
        tags="python, programming, basics",
    )
    flask_course = Course(
        title="Веброзробка з Flask",
        description="Маршрутизація, Jinja-шаблони, форми, сесії та моделі у Flask.",
        teacher="Олена Шевченко",
        hours=42,
        level=Course.LEVEL_MIDDLE,
        tags="flask, web, forms",
    )
    html_course = Course(
        title="HTML та CSS",
        description="Структура HTML-сторінок, стилізація, таблиці, картки та навігація.",
        teacher="Андрій Коваленко",
        hours=28,
        level=Course.LEVEL_BEGINNER,
        tags="html, css, frontend",
    )
    db_course = Course(
        title="Бази даних у вебзастосунках",
        description="Моделі, зв'язки, міграції та CRUD-операції з використанням ORM.",
        teacher="Наталія Бондар",
        hours=34,
        level=Course.LEVEL_MIDDLE,
        tags="database, orm, sqlite",
    )
    db.session.add_all([python_course, flask_course, html_course, db_course])
    db.session.flush()

    enrolled_at = datetime(2026, 1, 10, 9, 0)
    db.session.add_all(
        [
            Enrollment(user=student, course=python_course, enrolled_at=enrolled_at),
            Enrollment(user=student, course=flask_course, enrolled_at=enrolled_at),
            Enrollment(user=guest, course=html_course, enrolled_at=enrolled_at),
            Enrollment(user=admin, course=db_course, enrolled_at=enrolled_at),
        ]
    )
    db.session.commit()
