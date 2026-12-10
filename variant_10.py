from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union


DateValue = Union[date, datetime, str]
Event = Dict[str, Any]


def _to_datetime(value: Any) -> Optional[datetime]:
    if isinstance(value, datetime):
        return value
    if isinstance(value, date):
        return datetime.combine(value, datetime.min.time())
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value)
        except ValueError:
            return None
    return None


def _age_group(age: Any) -> str:
    if not isinstance(age, (int, float)) or isinstance(age, bool) or age < 0:
        return "не указан"
    if age < 18:
        return "до 18"
    if age < 25:
        return "18–24"
    if age < 35:
        return "25–34"
    if age < 45:
        return "35–44"
    if age < 55:
        return "45–54"
    return "55 и старше"


def analyze_activity(
    events: Sequence[Event],
    date_from: DateValue,
    date_to: DateValue,
    min_age: int,
    top_n: int,
    include_inactive: bool,
    platform_filter: Optional[str],
) -> Dict[str, Any]:
    """Считает DAU/MAU, время сессий, распределения, retention и рейтинг активности.

    Параметры:
        events: события с полями user_id, timestamp, action, platform,
            duration_sec, country, age и is_premium.
        date_from: начало периода включительно (date, datetime или ISO-строка).
        date_to: конец периода включительно (date, datetime или ISO-строка).
        min_age: минимальный возраст; записи без возраста не проходят фильтр.
        top_n: размер рейтинга активных пользователей.
        include_inactive: включать в рейтинг пользователей без событий в периоде.
        platform_filter: название платформы или None для всех платформ.

    Возвращает словарь из 16 показателей. Для retention первый активный день
    пользователя в периоде считается днём когорты. Day 1 и Day 7 — доля
    пользователей, активных ровно через 1 и 7 дней после этого дня.
    Некорректные события пропускаются, исходные данные не изменяются.
    """
    empty_result: Dict[str, Any] = {
        "total_events": 0,
        "active_users": 0,
        "dau_by_date": {},
        "average_dau": 0.0,
        "mau": 0,
        "average_session_time_sec": 0.0,
        "top_active_users": [],
        "actions_distribution": {},
        "platforms_distribution": {},
        "countries_distribution": {},
        "age_groups_distribution": {},
        "premium_users_share": 0.0,
        "retention_day_1": 0.0,
        "retention_day_7": 0.0,
        "eligible_users": 0,
        "inactive_users": 0,
    }

    start = _to_datetime(date_from)
    end = _to_datetime(date_to)
    if not events or top_n <= 0 or start is None or end is None or end < start:
        return empty_result

    if isinstance(date_to, str) and len(date_to.strip()) <= 10:
        end_exclusive = end + timedelta(days=1)
    elif isinstance(date_to, date) and not isinstance(date_to, datetime):
        end_exclusive = end + timedelta(days=1)
    else:
        end_exclusive = end + timedelta(microseconds=1)

    eligible_events: List[Tuple[Event, datetime]] = []
    user_ids = set()
    for event in events:
        if not isinstance(event, dict):
            continue
        user_id = event.get("user_id")
        age = event.get("age")
        if user_id is None or not isinstance(age, (int, float)) or isinstance(age, bool) or age < min_age:
            continue
        if platform_filter is not None and event.get("platform") != platform_filter:
            continue
        user_ids.add(user_id)
        timestamp = _to_datetime(event.get("timestamp"))
        if timestamp is not None:
            eligible_events.append((event, timestamp))

    period_events = [
        (event, timestamp)
        for event, timestamp in eligible_events
        if start <= timestamp < end_exclusive
    ]

    events_by_user: Counter = Counter()
    days_by_user: Dict[Any, set] = defaultdict(set)
    dau: Counter = Counter()
    actions: Counter = Counter()
    platforms: Counter = Counter()
    countries: Counter = Counter()
    age_groups: Counter = Counter()
    durations: List[float] = []
    premium_by_user: Dict[Any, bool] = {}

    for event, timestamp in period_events:
        user_id = event["user_id"]
        events_by_user[user_id] += 1
        days_by_user[user_id].add(timestamp.date())
        dau[timestamp.date().isoformat()] += 1

        actions[str(event.get("action") or "не указано")] += 1
        platforms[str(event.get("platform") or "не указано")] += 1
        countries[str(event.get("country") or "не указана")] += 1
        age_groups[_age_group(event.get("age"))] += 1

        duration = event.get("duration_sec")
        if isinstance(duration, (int, float)) and not isinstance(duration, bool) and duration >= 0:
            durations.append(float(duration))
        premium_by_user[user_id] = (
            premium_by_user.get(user_id, False) or event.get("is_premium") is True
        )

    active_users = set(events_by_user)
    ranked_users = user_ids if include_inactive else active_users
    sorted_users = sorted(
        ranked_users,
        key=lambda user_id: (
            -events_by_user[user_id],
            type(user_id).__name__,
            str(user_id),
        ),
    )[:top_n]

    first_active_day = {
        user_id: min(days)
        for user_id, days in days_by_user.items()
        if days
    }
    cohort_size = len(first_active_day)
    retained_day_1 = sum(
        1 for user_id, first_day in first_active_day.items()
        if first_day + timedelta(days=1) in days_by_user[user_id]
    )
    retained_day_7 = sum(
        1 for user_id, first_day in first_active_day.items()
        if first_day + timedelta(days=7) in days_by_user[user_id]
    )
    period_days = (end.date() - start.date()).days + 1
    period_days = max(period_days, 1)

    return {
        "total_events": len(period_events),
        "active_users": len(active_users),
        "dau_by_date": dict(sorted(dau.items())),
        "average_dau": round(sum(dau.values()) / period_days, 2),
        "mau": len(active_users),
        "average_session_time_sec": (
            round(sum(durations) / len(durations), 2) if durations else 0.0
        ),
        "top_active_users": [
            {"user_id": user_id, "events": events_by_user[user_id]}
            for user_id in sorted_users
        ],
        "actions_distribution": dict(sorted(actions.items())),
        "platforms_distribution": dict(sorted(platforms.items())),
        "countries_distribution": dict(sorted(countries.items())),
        "age_groups_distribution": dict(sorted(age_groups.items())),
        "premium_users_share": (
            round(
                sum(1 for user_id in active_users if premium_by_user.get(user_id, False))
                / len(active_users)
                * 100,
                2,
            )
            if active_users
            else 0.0
        ),
        "retention_day_1": (
            round(retained_day_1 / cohort_size * 100, 2) if cohort_size else 0.0
        ),
        "retention_day_7": (
            round(retained_day_7 / cohort_size * 100, 2) if cohort_size else 0.0
        ),
        "eligible_users": len(user_ids),
        "inactive_users": len(user_ids - active_users),
    }
