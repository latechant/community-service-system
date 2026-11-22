import sqlite3
from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event
from sqlalchemy.engine import Engine
from werkzeug.security import check_password_hash, generate_password_hash

db = SQLAlchemy()


@event.listens_for(Engine, "connect")
def configure_sqlite(connection, record):
    if isinstance(connection, sqlite3.Connection):
        connection.execute("PRAGMA foreign_keys=ON")
        connection.execute("PRAGMA busy_timeout=15000")


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), nullable=False, unique=True)
    email = db.Column(db.String(100), nullable=False, unique=True)
    phone = db.Column(db.String(11), nullable=False)
    password_hash = db.Column(db.String, nullable=False)
    admin = db.Column(db.Boolean, nullable=False, default=False)

    def set_password(self, value):
        self.password_hash = generate_password_hash(value)

    def matches(self, value):
        return check_password_hash(self.password_hash, value)


class Service(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(40), nullable=False)
    name = db.Column(db.String(60), nullable=False, unique=True)
    detail = db.Column(db.Text, nullable=False)


class Slot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    service_id = db.Column(db.ForeignKey("service.id"), nullable=False)
    label = db.Column(db.String(40), nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    service = db.relationship(Service)
    __table_args__ = (db.CheckConstraint("capacity >= 0"), db.UniqueConstraint("service_id", "label"))


class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.ForeignKey("user.id"), nullable=False)
    slot_id = db.Column(db.ForeignKey("slot.id"), nullable=False)
    note = db.Column(db.String(100), nullable=False)
    state = db.Column(db.String(12), nullable=False, default="reserved")
    slot = db.relationship(Slot)
    user = db.relationship(User)
    __table_args__ = (db.UniqueConstraint("user_id","slot_id"),
                      db.CheckConstraint("state IN ('reserved','completed')"))


class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.ForeignKey("booking.id"), nullable=False, unique=True)
    body = db.Column(db.String(200), nullable=False)
    booking = db.relationship(Booking)


class Notice(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(80), nullable=False)
    body = db.Column(db.Text, nullable=False)
