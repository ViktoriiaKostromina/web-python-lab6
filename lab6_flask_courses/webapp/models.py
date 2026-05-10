from datetime import datetime

from .extensions import db


class AppUser(db.Model):
    __tablename__ = "app_users"

    ROLE_ADMIN = "admin"
    ROLE_USER = "user"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False, default=ROLE_USER)

    profile = db.relationship("UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    enrollments = db.relationship("Enrollment", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<AppUser {self.username}>"


class UserProfile(db.Model):
    __tablename__ = "user_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("app_users.id"), unique=True, nullable=False)
    email = db.Column(db.String(120))
    phone = db.Column(db.String(30))
    city = db.Column(db.String(80))

    user = db.relationship("AppUser", back_populates="profile")

    def __repr__(self) -> str:
        return f"<UserProfile {self.user_id}>"


class Course(db.Model):
    __tablename__ = "courses"

    LEVEL_BEGINNER = "beginner"
    LEVEL_MIDDLE = "middle"
    LEVEL_ADVANCED = "advanced"
    LEVELS = [LEVEL_BEGINNER, LEVEL_MIDDLE, LEVEL_ADVANCED]

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    teacher = db.Column(db.String(100), nullable=False)
    hours = db.Column(db.Integer, nullable=False)
    level = db.Column(db.String(20), nullable=False, default=LEVEL_BEGINNER)
    tags = db.Column(db.String(200), nullable=False, default="")

    enrollments = db.relationship("Enrollment", back_populates="course", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Course {self.title}>"

    def tag_list(self) -> list[str]:
        return [tag.strip() for tag in self.tags.split(",") if tag.strip()]


class Enrollment(db.Model):
    __tablename__ = "enrollments"
    __table_args__ = (
        db.UniqueConstraint("user_id", "course_id", name="unique_user_course_enrollment"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("app_users.id"), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id"), nullable=False)
    enrolled_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    user = db.relationship("AppUser", back_populates="enrollments")
    course = db.relationship("Course", back_populates="enrollments")

    def __repr__(self) -> str:
        return f"<Enrollment user={self.user_id} course={self.course_id}>"
