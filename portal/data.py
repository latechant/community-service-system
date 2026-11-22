from .models import Notice, Service, Slot, db

CATALOG = {
    "生活缴费": ["有线电视费", "水费", "电费", "燃气费", "一卡通费", "手机缴费"],
    "预约挂号": ["社区门诊挂号"], "公交服务": ["公交线路咨询"],
    "天气预报": ["天气信息咨询"], "常用电话": ["日常生活", "公安工商", "快递服务", "购物电话", "公交咨询", "医院电话", "银行保险", "交通运输", "家政服务"],
    "违章查询": ["违章查询咨询"], "社保服务": ["社保业务咨询"],
    "交通服务": ["航空服务", "铁路服务", "长途车服务"], "公积金服务": ["公积金业务咨询"],
}
PHONE_GROUPS = {"公安工商":["交警大队","各区街道","各派出所","出入境","投诉举报"],
                "交通运输":["航空电话","铁路电话","长途车电话"]}


def seed():
    if db.session.query(Service.id).first():
        return
    for category, names in CATALOG.items():
        for name in names:
            item = Service(category=category, name=name, detail=f"{name}提供社区窗口咨询，可选择场次预约办理。")
            db.session.add(item)
            db.session.flush()
            db.session.add(Slot(service_id=item.id, label="上午 09:00", capacity=3))
    db.session.add(Notice(title="社区服务窗口开放预约", body="选择服务后可预约上午场次；办理完成后可提交评价。"))
    db.session.commit()
