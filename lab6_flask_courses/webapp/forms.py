from flask_wtf import FlaskForm
from wtforms import DateTimeLocalField, EmailField, IntegerField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, NumberRange, Optional, ValidationError

from .models import AppUser, Course, Enrollment, UserProfile


class CourseForm(FlaskForm):
    title = StringField("Назва", validators=[DataRequired(message="Назва курсу не може бути порожньою.")])
    description = TextAreaField("Опис", validators=[DataRequired(message="Опис не може бути порожнім.")])
    teacher = StringField("Викладач", validators=[DataRequired(message="Викладач не може бути порожнім.")])
    hours = IntegerField("Години", validators=[DataRequired(), NumberRange(min=1, max=300)])
    level = SelectField(
        "Рівень",
        choices=[("beginner", "beginner"), ("middle", "middle"), ("advanced", "advanced")],
        validators=[DataRequired()],
    )
    tags = StringField("Теги", validators=[Optional(), Length(max=200)])
    submit = SubmitField("Зберегти")

    def validate_title(self, field):
        if not field.data.strip():
            raise ValidationError("Назва курсу не може бути порожньою.")


class AppUserForm(FlaskForm):
    username = StringField("Логін", validators=[DataRequired(message="Логін не може бути порожнім.")])
    full_name = StringField("Ім'я", validators=[DataRequired(message="Ім'я не може бути порожнім.")])
    role = SelectField("Роль", choices=[("admin", "admin"), ("user", "user")], validators=[DataRequired()])
    submit = SubmitField("Зберегти")

    def __init__(self, original_user_id=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.original_user_id = original_user_id

    def validate_username(self, field):
        username = field.data.strip()
        if not username:
            raise ValidationError("Логін не може бути порожнім.")
        query = AppUser.query.filter_by(username=username)
        if self.original_user_id:
            query = query.filter(AppUser.id != self.original_user_id)
        if query.first():
            raise ValidationError("Користувач з таким логіном уже існує.")


class UserProfileForm(FlaskForm):
    user_id = SelectField("Користувач", coerce=int, validators=[DataRequired()])
    email = EmailField("Email", validators=[Optional(), Email(message="Введіть правильний email.")])
    phone = StringField("Телефон", validators=[Optional(), Length(max=30)])
    city = StringField("Місто", validators=[Optional(), Length(max=80)])
    submit = SubmitField("Зберегти")

    def __init__(self, original_profile_id=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.original_profile_id = original_profile_id
        self.user_id.choices = [(user.id, user.full_name) for user in AppUser.query.order_by(AppUser.id).all()]

    def validate_user_id(self, field):
        query = UserProfile.query.filter_by(user_id=field.data)
        if self.original_profile_id:
            query = query.filter(UserProfile.id != self.original_profile_id)
        if query.first():
            raise ValidationError("Профіль для цього користувача вже існує.")


class EnrollmentForm(FlaskForm):
    user_id = SelectField("Користувач", coerce=int, validators=[DataRequired()])
    course_id = SelectField("Курс", coerce=int, validators=[DataRequired()])
    enrolled_at = DateTimeLocalField("Дата запису", format="%Y-%m-%dT%H:%M", validators=[DataRequired()])
    submit = SubmitField("Зберегти")

    def __init__(self, original_enrollment_id=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.original_enrollment_id = original_enrollment_id
        self.user_id.choices = [(user.id, user.full_name) for user in AppUser.query.order_by(AppUser.id).all()]
        self.course_id.choices = [(course.id, course.title) for course in Course.query.order_by(Course.id).all()]

    def validate(self, extra_validators=None):
        is_valid = super().validate(extra_validators=extra_validators)
        if not is_valid:
            return False

        query = Enrollment.query.filter_by(user_id=self.user_id.data, course_id=self.course_id.data)
        if self.original_enrollment_id:
            query = query.filter(Enrollment.id != self.original_enrollment_id)
        if query.first():
            self.course_id.errors.append("Такий запис користувача на курс уже існує.")
            return False
        return True


class SearchForm(FlaskForm):
    q = StringField("Пошук", validators=[Optional()])
    submit = SubmitField("Знайти")
