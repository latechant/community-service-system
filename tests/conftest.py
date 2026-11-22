import pytest
from portal import create_app
from portal.data import seed
from portal.models import User, db


@pytest.fixture
def app(tmp_path):
    app = create_app(dict(TESTING=True, SECRET_KEY="local-test-only", SQLALCHEMY_DATABASE_URI="sqlite:///"+str(tmp_path/"case.sqlite")))
    with app.app_context():
        db.create_all()
        seed()
        for name in ["resident","clerk","other"]:
            u = User(username=name, email=name+"@example.test", phone="13800000000", admin=name=="clerk")
            u.set_password("Local1234")
            db.session.add(u)
        db.session.commit()
    return app
