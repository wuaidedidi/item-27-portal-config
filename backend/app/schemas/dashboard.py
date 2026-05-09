from __future__ import annotations

from app.schemas.common import AppSchema


class DashboardCard(AppSchema):
    label: str
    value: str
    hint: str
    trend: str
    icon: str
    color: str


class DashboardData(AppSchema):
    cards: list[DashboardCard]
    portal_name: str
    portal_slogan: str
    role_summary: list[dict]
    trend: list[dict]
