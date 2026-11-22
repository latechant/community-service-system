from flask import Flask
from sqlalchemy.exc import IntegrityError
import pytest
from portal.models import Booking, Service, Slot, User, db
from portal.operations import reserve


@pytest.fixture
def tables():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite://"
    db.init_app(app)
    with app.app_context():
        db.create_all()
        yield


def test_user_crud(tables):
    user = User(username="reader", email="u@example.org", phone="13800000000", password_hash="fixture")
    db.session.add(user)
    db.session.commit()
    assert db.session.get(User, user.id).username == "reader"
    user.phone = "13900000000"
    db.session.commit()
    db.session.expire_all()
    assert db.session.get(User, user.id).phone == "13900000000"
    db.session.delete(user)
    db.session.commit()
    assert User.query.count() == 0


def test_reserve(tables):
    for i in range(2):
        db.session.add(User(username=str(i), email=f"{i}@example.org", phone="13800000000", password_hash="fixture"))
    item = Service(category="交通服务", name="铁路服务", detail="咨询")
    db.session.add(Slot(service=item, capacity=1, label="上午"))
    db.session.commit()
    assert reserve(1, 999, "申请")[1] == 404
    assert reserve(1, 1, "申请")[1] == 201
    assert reserve(1, 1, "申请") == ("已预约该场次", 409)
    assert reserve(2, 1, "申请") == ("该时段已满", 409)
    assert Booking.query.one().user_id == 1


def test_capacity_constraint(tables):
    db.session.add(Slot(service=Service(category="交通", name="铁路", detail="咨询"), capacity=-1, label="上午"))
    with pytest.raises(IntegrityError):
        db.session.commit()
    db.session.rollback()
    assert Slot.query.count() == 0
