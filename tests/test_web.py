import re
from urllib.parse import urlsplit
from portal.models import Booking, Review, User, db


def post(c, path, data=None, source=None):
    page = c.get(source or path)
    token = re.search(rb'name="csrf_token"[^>]*value="([^"]+)"', page.data)
    assert token, page.status_code
    return c.post(path, data={**(data or {}),"csrf_token":token[1].decode()})


def login(c,name="resident"):
    return post(c,"/login",dict(username=name,password="Local1234"))


def test_login_return(app):
    c=app.test_client()
    target="/services/1/book"
    redirect=c.get(target)
    assert redirect.status_code==302
    login_url=redirect.location
    result=post(c,login_url,dict(username="resident",password="Local1234"))
    assert urlsplit(result.location).path==target


def test_workflow(app):
    c,admin=app.test_client(),app.test_client()
    assert login(c).status_code==302
    assert "有线电视费" in c.get("/services?q=有线").text
    assert post(c,"/services/1/book",dict(slot=1,note="咨询")).status_code==302
    assert post(c,"/services/1/book",dict(slot=1,note="咨询")).status_code==409
    assert "已预约" in c.get("/mine").text
    assert login(admin,"clerk").status_code==302
    assert "resident" in admin.get("/admin").text
    assert post(admin,"/admin/bookings/1/complete",source="/admin").status_code==302
    assert "受邀评价" in c.get("/mine").text
    assert post(c,"/bookings/1/review",dict(body="办理顺利")).status_code==302
    assert "办理顺利" in c.get("/mine").text
    assert post(c,"/bookings/1/review",dict(body="重复")).status_code==409
    with app.app_context():
        assert Booking.query.one().state=="completed"
        assert Review.query.one().booking_id==1


def test_inputs_and_gates(app):
    c=app.test_client()
    assert c.post("/register",data={}).status_code==400
    assert c.get("/services/9999").status_code==404
    assert post(c,"/login",dict(username="resident",password="wrong")).status_code==401
    assert login(c).status_code==302
    assert c.get("/admin").status_code==403
    assert post(c,"/services/1/book",dict(slot=2,note="错配")).status_code==422
    assert post(c,"/services/1/book",dict(slot=1,note="")).status_code==422
    assert c.get("/services",query_string={"q":"a"*51}).status_code==400
    assert post(c,"/logout",source="/mine").status_code==302
    assert c.get("/mine").status_code==302


def test_ownership_and_escaping(app):
    c=app.test_client()
    login(c)
    post(c,"/services/1/book",dict(slot=1,note="咨询"))
    other=app.test_client()
    login(other,"other")
    assert other.get("/bookings/1/review").status_code==403
    html=c.get("/services",query_string={"q":"<示例>"}).text
    assert "&lt;示例&gt;" in html
    assert "无匹配结果" in c.get("/services",query_string={"q":"%"}).text


def test_admin_and_profile(app):
    c=app.test_client()
    login(c,"clerk")
    assert post(c,"/admin/slots/1",dict(capacity=0)).status_code==302
    assert post(c,"/admin/users/1",dict(email="r@example.test",phone="13900000000")).status_code==302
    member=app.test_client()
    login(member)
    assert post(member,"/services/1/book",dict(slot=1,note="申请")).status_code==409
    assert "r@example.test" in member.get("/profile").text
    assert post(member,"/profile",dict(email="other@example.test",phone="13900000000")).status_code==409
    assert "社区服务" in member.get("/notices?q=社区").text
    assert member.get("/notices/1").status_code==200
