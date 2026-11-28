from functools import wraps
from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required, login_user, logout_user
from sqlalchemy.exc import IntegrityError
from .data import CATALOG, PHONE_GROUPS
from .forms import Capacity, Comment, Login, Profile, Register, RequestBooking, ServiceForm
from .models import Booking, Notice, Review, Service, Slot, User, db
from .operations import TRANSITIONS, reserve
from .rules import search_term

site = Blueprint("site", __name__)


def screen(title, form=None, **data):
    return render_template("page.html", title=title, form=form, **data)


def admin_only(view):
    @wraps(view)
    @login_required
    def protected(*args, **kwargs):
        if not current_user.admin:
            abort(403)
        return view(*args, **kwargs)
    return protected


@site.get("/")
def home():
    return screen("便民服务目录", categories=CATALOG)


@site.get("/services")
def services():
    try:
        term = search_term(request.args.get("q", ""))
    except ValueError as exc:
        return screen("查询有误", message=str(exc)), 400
    query = Service.query
    category = request.args.get("category")
    if category:
        query = query.filter_by(category=category)
    if term:
        query = query.filter(Service.name.contains(term, autoescape=True))
    return screen("服务查询", items=query.order_by(Service.id).all(), category=category)


@site.get("/services/<int:id>")
def detail(id):
    item = db.get_or_404(Service,id)
    return screen(item.name, item=item, children=PHONE_GROUPS.get(item.name, []))


@site.route("/register", methods=["GET","POST"])
def register():
    form = Register()
    if form.validate_on_submit():
        user = User(username=form.username.data,email=form.email.data,phone=form.phone.data)
        user.set_password(form.password.data)
        db.session.add(user)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return screen("用户注册", form, message="用户名或邮箱已使用"), 409
        flash("注册成功，请登录")
        return redirect(url_for("site.login"))
    return screen("用户注册", form), 422 if form.errors else 200


@site.route("/login", methods=["GET","POST"])
def login():
    form = Login()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if not user or not user.matches(form.password.data):
            return screen("用户登录", form, message="用户名或密码错误"), 401
        book_id = session.pop("pending_service", None)
        session.clear()
        login_user(user)
        session.permanent = True
        if book_id is not None:
            return redirect(url_for("site.book", id=book_id))
        return redirect(url_for("site.mine"))
    return screen("用户登录", form), 422 if form.errors else 200


@site.post("/logout")
@login_required
def logout():
    logout_user()
    session.clear()
    return redirect(url_for("site.home"))


def update_contact(user, title, destination):
    form = Profile(obj=user)
    if form.validate_on_submit():
        user.email, user.phone = form.email.data, form.phone.data
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return screen(title, form, message="邮箱已使用"), 409
        flash("资料已更新")
        return redirect(url_for(destination))
    return screen(title, form), 422 if form.errors else 200


@site.route("/profile", methods=["GET","POST"])
@login_required
def profile():
    return update_contact(current_user, "个人资料", "site.mine")


@site.route("/services/<int:id>/book", methods=["GET","POST"])
@login_required
def book(id):
    item = db.get_or_404(Service,id)
    form = RequestBooking()
    form.slot.choices = [(s.id,s.label) for s in Slot.query.filter_by(service_id=id).order_by(Slot.id)]
    if form.validate_on_submit():
        message, code = reserve(current_user.id,form.slot.data,form.note.data)
        if code != 201:
            return screen("在线预约", form, message=message), code
        flash(message)
        return redirect(url_for("site.mine"))
    return screen("在线预约", form, message=item.name), 422 if form.errors else 200


@site.get("/mine")
@login_required
def mine():
    return screen("我的预约与评价", bookings=Booking.query.filter_by(user_id=current_user.id).all(),
                  reviews=Review.query.join(Booking).filter(Booking.user_id==current_user.id).all())


@site.route("/bookings/<int:id>/review", methods=["GET","POST"])
@login_required
def review(id):
    row = db.get_or_404(Booking,id)
    if row.user_id != current_user.id:
        abort(403)
    if row.state != "completed":
        abort(409)
    form = Comment()
    if form.validate_on_submit():
        db.session.add(Review(booking_id=id,body=form.body.data))
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return screen("服务评价", form, message="该预约已评价"), 409
        flash("评价已提交")
        return redirect(url_for("site.mine"))
    return screen("服务评价", form), 422 if form.errors else 200


@site.get("/notices")
def notices():
    term = request.args.get("q","").strip()
    return screen("公告资讯", notices=Notice.query.filter(Notice.title.contains(term, autoescape=True)).all())


@site.get("/notices/<int:id>")
def notice(id):
    item = db.get_or_404(Notice,id)
    return screen(item.title, message=item.body)


@site.get("/admin")
@admin_only
def admin():
    return screen("后台管理", all_bookings=Booking.query.all(), slots=Slot.query.all(), users=User.query.all(), admin_services=Service.query.order_by(Service.id).all())


@site.post("/admin/bookings/<int:id>/complete")
@admin_only
def complete(id):
    row = db.get_or_404(Booking,id)
    target = TRANSITIONS.get((row.state, "complete"))
    if target is None:
        abort(409)
    row.state = target
    db.session.commit()
    return redirect(url_for("site.admin"))


@site.route("/admin/slots/<int:id>", methods=["GET","POST"])
@admin_only
def capacity(id):
    row = db.get_or_404(Slot,id)
    form = Capacity(obj=row)
    if form.validate_on_submit():
        db.session.execute(db.update(Slot).where(Slot.id==id).values(capacity=Slot.capacity))
        if form.capacity.data < Booking.query.filter_by(slot_id=id).count():
            db.session.rollback()
            return screen("设置名额", form, message="名额少于已有预约"), 409
        row.capacity = form.capacity.data
        db.session.commit()
        return redirect(url_for("site.admin"))
    return screen("设置名额", form), 422 if form.errors else 200


@site.route("/admin/users/<int:id>", methods=["GET","POST"])
@admin_only
def edit_user(id):
    return update_contact(db.get_or_404(User,id), "用户维护", "site.admin")


@site.route("/admin/services/new", methods=["GET", "POST"])
@admin_only
def create_service():
    return save_service(None)


@site.route("/admin/services/<int:id>/edit", methods=["GET", "POST"])
@admin_only
def edit_service(id):
    return save_service(db.get_or_404(Service, id))


def save_service(item):
    form = ServiceForm(obj=item)
    if form.validate_on_submit():
        if item is None:
            item = Service()
            db.session.add(item)
        item.category, item.name, item.detail = form.category.data.strip(), form.name.data.strip(), form.detail.data.strip()
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return screen("服务管理", form, message="服务名称已使用"), 409
        flash("服务项目已保存")
        return redirect(url_for("site.admin"))
    return screen("服务管理", form), 422 if form.errors else 200


@site.post("/admin/services/<int:id>/delete")
@admin_only
def delete_service(id):
    item = db.get_or_404(Service, id)
    if Slot.query.filter_by(service_id=id).first():
        return screen("服务管理", message="存在关联场次，不能删除"), 409
    db.session.delete(item)
    db.session.commit()
    flash("服务项目已删除")
    return redirect(url_for("site.admin"))
