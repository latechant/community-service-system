from flask_wtf import FlaskForm
from wtforms import IntegerField, PasswordField, SelectField, StringField
from wtforms.validators import DataRequired, InputRequired, Length, NumberRange, Regexp

username_rules = [DataRequired(), Regexp(r"^[A-Za-z0-9_]{3,20}$", message="用户名须为3至20位字母、数字或下划线")]
email_rules = [DataRequired(), Length(max=100), Regexp(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", message="邮箱格式有误")]
phone_rules = [DataRequired(), Regexp(r"^1[0-9]{10}$", message="手机号须为以1开头的11位数字")]


class Register(FlaskForm):
    username = StringField("用户名", username_rules)
    password = PasswordField("密码", [DataRequired(), Length(min=8,max=64), Regexp(r"(?=.*[A-Za-z])(?=.*[0-9])", message="密码须含字母和数字")])
    email = StringField("邮箱", email_rules)
    phone = StringField("手机号", phone_rules)


class Login(FlaskForm):
    username = StringField("用户名", [DataRequired()])
    password = PasswordField("密码", [DataRequired()])


class Profile(FlaskForm):
    email = StringField("邮箱", email_rules)
    phone = StringField("手机号", phone_rules)


class RequestBooking(FlaskForm):
    slot = SelectField("场次", coerce=int, validators=[InputRequired()])
    note = StringField("办理说明", [DataRequired(), Length(max=100)])


class Comment(FlaskForm):
    body = StringField("评价内容", [DataRequired(), Length(max=200)])


class Capacity(FlaskForm):
    capacity = IntegerField("名额上限", [InputRequired(), NumberRange(min=0,max=10000)])


class ServiceForm(FlaskForm):
    category = StringField("服务分类", [DataRequired(), Length(max=40)])
    name = StringField("服务名称", [DataRequired(), Length(max=60)])
    detail = StringField("服务说明", [DataRequired(), Length(max=500)])
