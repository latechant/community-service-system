from sqlalchemy import func, select, update
from .models import Booking, Slot, db
from .rules import reservation_error

TRANSITIONS = {("reserved", "complete"): "completed"}


def reserve(user_id, slot_id, note):
    # Acquire SQLite's write lock before reading capacity so two writers cannot take the last place.
    found = db.session.execute(update(Slot).where(Slot.id == slot_id).values(capacity=Slot.capacity))
    if not found.rowcount:
        db.session.rollback()
        return "场次不存在", 404
    slot = db.session.get(Slot, slot_id)
    count = db.session.scalar(select(func.count(Booking.id)).where(Booking.slot_id == slot_id))
    existing = db.session.scalar(select(Booking.id).where(Booking.slot_id == slot_id, Booking.user_id == user_id))
    error = reservation_error(user_id is not None, slot.capacity - count, existing is not None)
    if error:
        db.session.rollback()
        return error, 409
    db.session.add(Booking(user_id=user_id, slot_id=slot_id, note=note))
    db.session.commit()
    return "预约成功", 201
