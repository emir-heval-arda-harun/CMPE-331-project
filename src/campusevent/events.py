from __future__ import annotations

import logging
import unicodedata
from datetime import date, datetime, timezone
from typing import Callable

from campusevent.auth import AuthService
from campusevent.exceptions import AlreadyJoinedError, EventFullError, PermissionDeniedError, ValidationError
from campusevent.facilities import FacilityService
from campusevent.models import ActivityRecord, Event, EventStatus, Role, TimeSlot
from campusevent.repositories.event_repository import EventRepository, InMemoryEventRepository
from campusevent.repositories.unit_of_work import InMemoryUnitOfWork, UnitOfWork

MIN_CAPACITY = 2
EXPIRED_REASON = "Not reviewed before the start time"
log = logging.getLogger(__name__)
TITLE_MAX = 120
CATEGORY_MAX = 60
DESCRIPTION_MAX = 2000


def _utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _fold(text: str) -> str:
    return " ".join((text or "").split()).replace("İ", "i").lower()


def _has_control_chars(text: str) -> bool:
    return any(unicodedata.category(ch).startswith("C") for ch in (text or ""))


class EventService:
    def __init__(
        self,
        auth: AuthService,
        facilities: FacilityService,
        events: EventRepository | None = None,
        uow: UnitOfWork | None = None,
        clock: Callable[[], datetime] = _utc_now,
        notify_decision: Callable[[Event, bool], None] | None = None,
    ) -> None:
        self.auth = auth
        self.facilities = facilities
        self.events = events if events is not None else InMemoryEventRepository()
        self.uow = uow if uow is not None else InMemoryUnitOfWork()
        self.clock = clock
        self.notify_decision = notify_decision
        if getattr(facilities, "events", None) is None:
            facilities.events = self.events

    def create_event(
        self,
        organizer_id: int,
        title: str,
        category: str,
        facility_id: int,
        slot: TimeSlot,
        capacity: int,
        description: str = "",
    ) -> Event:
        self.auth.require_role(organizer_id, Role.STUDENT)
        if _has_control_chars(title) or _has_control_chars(category):
            raise ValidationError("Title and category cannot contain control characters.")
        title = (title or "").strip()
        category = _fold(category)
        description = (description or "").strip()
        if not title or not category:
            raise ValidationError("Please enter a title and a category.")
        if len(title) > TITLE_MAX:
            raise ValidationError(f"The title can be at most {TITLE_MAX} characters long.")
        if len(category) > CATEGORY_MAX:
            raise ValidationError(f"The category can be at most {CATEGORY_MAX} characters long.")
        if len(description) > DESCRIPTION_MAX:
            raise ValidationError(f"The description can be at most {DESCRIPTION_MAX} characters long.")
        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < MIN_CAPACITY:
            raise ValidationError(f"The capacity must be a whole number of at least {MIN_CAPACITY}.")
        if slot.start <= self.clock():
            raise ValidationError("The event must start in the future.")

        self.uow.begin()
        try:
            self.facilities.check_bookable(facility_id, slot, capacity)
            event = self.events.add(
                Event(
                    id=0,
                    organizer_id=organizer_id,
                    title=title,
                    category=category,
                    facility_id=facility_id,
                    slot=slot,
                    capacity=capacity,
                    description=description,
                    participant_ids=[organizer_id],
                    status=EventStatus.PENDING,
                )
            )
            self.uow.commit()
        except Exception:
            self.uow.rollback()
            raise
        return event

    def search_events(
        self,
        category: str | None = None,
        day: date | None = None,
        keyword: str | None = None,
        only_open: bool = True,
    ) -> list[Event]:
        self._settle()
        statuses = (EventStatus.OPEN,) if only_open else (EventStatus.OPEN, EventStatus.FULL)
        now = self.clock()
        events = [e for e in self.events.list_by_status(statuses) if e.slot.start > now]
        if category is not None and _fold(category):
            wanted = _fold(category)
            events = [e for e in events if _fold(e.category) == wanted]
        if day is not None:
            events = [e for e in events if e.slot.start.date() == day]
        if keyword is not None and _fold(keyword):
            needle = _fold(keyword)
            events = [e for e in events if needle in _fold(e.title)]
        return sorted(events, key=lambda e: (e.slot.start, e.slot.end, e.id))

    def list_pending_events(self, admin_id: int) -> list[Event]:
        self.auth.require_role(admin_id, Role.ADMIN)
        self._settle()
        events = self.events.list_by_status((EventStatus.PENDING,))
        return sorted(events, key=lambda e: (e.slot.start, e.slot.end, e.id))

    def approve_event(self, event_id: int, admin_id: int) -> Event:
        self.auth.require_role(admin_id, Role.ADMIN)
        self.uow.begin()
        try:
            event = self.events.get_for_update(event_id)
            self._require_pending(event)
            if event.slot.start <= self.clock():
                raise ValidationError("This request has expired: its start time has passed.")
            event.status = EventStatus.OPEN
            event.reviewed_by = admin_id
            event.reviewed_at = self.clock()
            event.rejection_reason = ""
            self.events.save(event)
            self.uow.commit()
        except Exception:
            self.uow.rollback()
            raise
        self._notify(event, approved=True)
        return event

    def reject_event(self, event_id: int, admin_id: int, reason: str) -> Event:
        self.auth.require_role(admin_id, Role.ADMIN)
        reason = (reason or "").strip()
        if not reason:
            raise ValidationError("Please enter a reason for the rejection.")
        self.uow.begin()
        try:
            event = self.events.get_for_update(event_id)
            self._require_pending(event)
            event.status = EventStatus.REJECTED
            event.rejection_reason = reason
            event.reviewed_by = admin_id
            event.reviewed_at = self.clock()
            self.events.save(event)
            self.uow.commit()
        except Exception:
            self.uow.rollback()
            raise
        self._notify(event, approved=False)
        return event

    def expire_pending_requests(self, now: datetime) -> list[Event]:
        expired: list[Event] = []
        self.uow.begin()
        try:
            for candidate in self.events.list_by_status((EventStatus.PENDING,)):
                if candidate.slot.start > now:
                    continue
                event = self.events.get_for_update(candidate.id)
                if event.status != EventStatus.PENDING:
                    continue
                event.status = EventStatus.REJECTED
                event.rejection_reason = EXPIRED_REASON
                event.reviewed_by = None
                event.reviewed_at = now
                self.events.save(event)
                expired.append(event)
            self.uow.commit()
        except Exception:
            self.uow.rollback()
            raise
        return expired

    def list_my_requests(self, organizer_id: int) -> list[Event]:
        self.auth.get_user(organizer_id)
        self._settle()
        events = self.events.list_by_organizer(organizer_id)
        return sorted(events, key=lambda e: (e.slot.start, e.slot.end, e.id), reverse=True)

    @staticmethod
    def _require_pending(event: Event) -> None:
        if event.status != EventStatus.PENDING:
            raise ValidationError("This request is no longer pending.")

    def _notify(self, event: Event, approved: bool) -> None:
        if self.notify_decision is None:
            return
        try:
            self.notify_decision(event, approved)
        except Exception:
            log.exception("Could not send the decision e-mail for event %s", event.id)

    def join_event(self, event_id: int, user_id: int) -> Event:
        self.auth.require_role(user_id, Role.STUDENT)
        self.uow.begin()
        try:
            event = self.events.get_for_update(event_id)
            if event.status not in (EventStatus.OPEN, EventStatus.FULL):
                raise ValidationError("This event is not open for joining.")
            if event.slot.start <= self.clock():
                raise ValidationError("This event has already started.")
            if user_id in event.participant_ids:
                raise AlreadyJoinedError("You have already joined this event.")
            if len(event.participant_ids) >= event.capacity:
                raise EventFullError("This event is full.")
            event.participant_ids.append(user_id)
            if len(event.participant_ids) >= event.capacity:
                event.status = EventStatus.FULL
            self.events.save(event)
            self.uow.commit()
        except Exception:
            self.uow.rollback()
            raise
        return event

    def leave_event(self, event_id: int, user_id: int) -> Event:
        self.auth.require_role(user_id, Role.STUDENT)
        self.uow.begin()
        try:
            event = self.events.get_for_update(event_id)
            if user_id not in event.participant_ids:
                raise ValidationError("You are not a participant of this event.")
            if user_id == event.organizer_id:
                raise ValidationError("The organizer cannot leave the event. Cancel the event instead.")
            if event.status not in (EventStatus.OPEN, EventStatus.FULL) or event.slot.start <= self.clock():
                raise ValidationError("You can only leave an open event that has not started.")
            event.participant_ids.remove(user_id)
            if event.status == EventStatus.FULL:
                event.status = EventStatus.OPEN
            self.events.save(event)
            self.uow.commit()
        except Exception:
            self.uow.rollback()
            raise
        return event

    def cancel_event(self, event_id: int, user_id: int) -> Event:
        self.uow.begin()
        try:
            event = self.events.get_for_update(event_id)
            if event.organizer_id != user_id:
                raise PermissionDeniedError("Only the organizer can cancel this event.")
            active = (EventStatus.PENDING, EventStatus.OPEN, EventStatus.FULL)
            if event.status not in active or event.slot.start <= self.clock():
                raise ValidationError("This event can no longer be cancelled.")
            event.status = EventStatus.CANCELLED
            self.events.save(event)
            self.uow.commit()
        except Exception:
            self.uow.rollback()
            raise
        return event

    def complete_event(self, event_id: int) -> Event:
        self.uow.begin()
        try:
            event = self.events.get_for_update(event_id)
            if event.status not in (EventStatus.OPEN, EventStatus.FULL):
                raise ValidationError("Only an open or full event can be completed.")
            event.status = EventStatus.COMPLETED
            self.events.save(event)
            self.uow.commit()
        except Exception:
            self.uow.rollback()
            raise
        return event

    def get_event(self, event_id: int) -> Event:
        return self.events.get(event_id)

    def _settle(self) -> None:
        now = self.clock()
        self.expire_pending_requests(now)
        for event in self.events.list_by_status((EventStatus.OPEN, EventStatus.FULL)):
            if event.slot.end <= now:
                try:
                    self.complete_event(event.id)
                except ValidationError:
                    pass

    def get_activity_history(self, user_id: int) -> list[ActivityRecord]:
        self.auth.get_user(user_id)
        self._settle()
        events = [
            e for e in self.events.list_by_participant(user_id) if e.status == EventStatus.COMPLETED
        ]
        events.sort(key=lambda e: (e.slot.start, e.slot.end, e.id), reverse=True)
        return [
            ActivityRecord(event_id=e.id, title=e.title, category=e.category, slot=e.slot, facility_id=e.facility_id)
            for e in events
        ]
