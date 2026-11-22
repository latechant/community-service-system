import json
from pathlib import Path
import sys
from .server import system
from tests.test_web import login, post
from portal.models import Booking, Review

def main(out):
    rows=[]
    with system() as (app,url,http):
        member,staff=app.test_client(),app.test_client()
        def check(id,case,response,code,location=None):
            actual=[response.status_code,response.location]
            expected=[code,location]
            rows.append(dict(id=id,case=case,expected=expected,actual=actual,passed=actual==expected))
        check("I01","游客预约",member.get("/services/1/book"),302,"/login?next=%2Fservices%2F1%2Fbook")
        check("I02","登录传递预约目标",login(member,"fulluser"),302,"/services/1/book")
        check("I03","跨服务场次",post(member,"/services/1/book",dict(slot=2,note="咨询")),422)
        check("I04","缺少必填说明",post(member,"/services/1/book",dict(slot=1)),422)
        check("I05","写入有效预约",post(member,"/services/1/book",dict(slot=1,note="咨询")),302,"/mine")
        check("I06","居民访问后台",member.get("/admin"),403)
        check("I07","服务不存在",member.get("/services/99999"),404)
        check("I08","无CSRF令牌写入",member.post("/services/1/book",data=dict(slot=1,note="咨询")),400)
        login(staff,"clerk")
        check("I09","工作人员核销",post(staff,"/admin/bookings/1/complete",source="/admin"),302,"/admin")
        check("I10","提交受邀评价",post(member,"/bookings/1/review",dict(body="办理顺利")),302,"/mine")
        check("I11","重复核销",post(staff,"/admin/bookings/1/complete",source="/admin"),409)
        check("I12","已有预约后调低配额",post(staff,"/admin/slots/1",dict(capacity=0)),409)
        with app.app_context():
            row=Booking.query.one()
            review=Review.query.one()
            rows.append(dict(id="I13",case="持久化与评价外键",expected=["completed",1,1],actual=[row.state,row.id,review.booking_id],passed=row.state=="completed" and review.booking_id==row.id==1))
    (out/"interfaces.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2))
    assert all(x["passed"] for x in rows),rows

if __name__=="__main__":
    main(Path(sys.argv[1]))
