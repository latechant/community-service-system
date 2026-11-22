def reservation_error(logged, available, existing):
    if not logged:
        return "请先登录"
    if existing:
        return "已预约该场次"
    if available < 1:
        return "该时段已满"
    return None


def search_term(raw):
    value = raw.strip()
    if len(value) > 50:
        raise ValueError("关键词最多50字")
    return value
