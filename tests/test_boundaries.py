import pytest
from portal.rules import reservation_error, search_term
from .test_web import post, login


@pytest.mark.parametrize("logged,free,exists,result", [
    (False,0,True,"请先登录"), (True,0,True,"已预约该场次"),
    (True,-1,False,"该时段已满"), (True,2,False,None)])
def test_precedence(logged,free,exists,result):
    assert reservation_error(logged,free,exists)==result


def test_search_normalization():
    assert search_term("  铁路  ")=="铁路"


def test_literal_query(app):
    c=app.test_client()
    for text in ["O'Reilly","_","%","<示例>"]:
        page=c.get("/services",query_string={"q":text})
        assert page.status_code==200 and "无匹配结果" in page.text


def test_invalid_csrf(app):
    c=app.test_client()
    login(c)
    assert c.post("/services/1/book",data={"slot":1,"note":"咨询","csrf_token":"invalid"}).status_code==400
