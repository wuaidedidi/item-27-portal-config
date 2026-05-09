from __future__ import annotations

import json
import logging
from datetime import date, datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.content import Banner, NavigationItem, PortalCard, QuickAction
from app.models.history import AccessStat, PublishHistory, RollbackLog
from app.models.portal import Portal
from app.models.user import User

logger = logging.getLogger(__name__)


def _ensure_admin(db: Session) -> User:
    admin = db.scalar(select(User).where(User.username == "admin"))
    password_hash = hash_password("123456")
    if admin is None:
        admin = User(
            username="admin",
            password_hash=password_hash,
            role="system_admin",
            status="active",
            display_name="系统管理员",
            department="平台运营部",
            email="admin@example.com",
            phone="13800138000",
        )
        db.add(admin)
        db.flush()
        return admin
    admin.password_hash = password_hash
    admin.role = "system_admin"
    admin.status = "active"
    admin.display_name = admin.display_name or "系统管理员"
    admin.department = admin.department or "平台运营部"
    if not admin.email:
        admin.email = "admin@example.com"
    if not admin.phone:
        admin.phone = "13800138000"
    return admin


def _portal_snapshot(portal: Portal, cards: list[PortalCard], actions: list[QuickAction], banners: list[Banner], navs: list[NavigationItem]) -> dict:
    return {
        "portal": {
            "id": portal.id,
            "brand_name": portal.brand_name,
            "slogan": portal.slogan,
            "intro": portal.intro,
            "hero_tagline": portal.hero_tagline,
            "primary_color": portal.primary_color,
            "accent_color": portal.accent_color,
            "layout_mode": portal.layout_mode,
            "theme_mode": portal.theme_mode,
        },
        "cards": [c.as_dict() for c in cards],
        "quick_actions": [a.as_dict() for a in actions],
        "banners": [b.as_dict() for b in banners],
        "navigation_items": [n.as_dict() for n in navs],
    }


def seed_database(db: Session) -> None:
    portal = db.scalar(select(Portal).order_by(Portal.id.asc()))
    if portal is None:
        portal = Portal(
            brand_name="星港企业门户",
            slogan="让首页成为统一入口，让内容变成可运营资产。",
            intro="面向企业内部门户、首页配置和业务入口管理的平台，支持首页编排、入口发布、公告管理、访问统计和版本回滚。",
            hero_tagline="统一发布 · 统一入口 · 统一运营",
            primary_color="#165dff",
            accent_color="#0f172a",
            layout_mode="split",
            theme_mode="light",
            content_key="portal_home",
            version=1,
            status="published",
            review_status="approved",
            created_by=1,
            updated_by=1,
            published_by=1,
            published_at=datetime.now(timezone.utc),
        )
        db.add(portal)
        db.flush()

    admin = _ensure_admin(db)
    employee = db.scalar(select(User).where(User.username == "lihua"))
    if employee is None:
        db.add(
            User(
                username="lihua",
                password_hash=hash_password("123456"),
                role="employee",
                status="active",
                display_name="李华",
                department="人力资源部",
                email="lihua@example.com",
                phone="13900139000",
            )
        )

    configurer = db.scalar(select(User).where(User.username == "portal.editor"))
    if configurer is None:
        db.add(
            User(
                username="portal.editor",
                password_hash=hash_password("123456"),
                role="portal_configurator",
                status="active",
                display_name="门户配置员",
                department="数字化运营中心",
                email="editor@example.com",
                phone="13700137000",
            )
        )

    editor = db.scalar(select(User).where(User.username == "content.editor"))
    if editor is None:
        db.add(
            User(
                username="content.editor",
                password_hash=hash_password("123456"),
                role="content_editor",
                status="active",
                display_name="内容编辑",
                department="品牌内容部",
                email="content@example.com",
                phone="13600136000",
            )
        )

    db.flush()

    if db.scalar(select(PortalCard).limit(1)) is None:
        db.add_all(
            [
                PortalCard(
                    portal_id=portal.id,
                    content_key="kpi_center",
                    version=1,
                    status="published",
                    review_status="approved",
                    title="本周关键指标",
                    subtitle="实时掌握门户与业务入口的运营状态",
                    description="在首页呈现最核心的数据概览，包括访问量、点击转化、公告阅读和版本发布节奏。",
                    summary="门户 KPI 面板",
                    icon="DataLine",
                    badge="看板",
                    color="#165dff",
                    action_text="查看详情",
                    route="/dashboard",
                    sort_order=1,
                    created_by=admin.id,
                    updated_by=admin.id,
                    published_by=admin.id,
                    published_at=datetime.now(timezone.utc),
                ),
                PortalCard(
                    portal_id=portal.id,
                    content_key="process_center",
                    version=1,
                    status="published",
                    review_status="approved",
                    title="配置发布流程",
                    subtitle="配置、审核、发布、回滚一体化闭环",
                    description="把首页更新变成可追溯的标准流程，降低手工维护成本。",
                    summary="工作流卡片",
                    icon="Switch",
                    badge="流程",
                    color="#0f9d58",
                    action_text="进入流程",
                    route="/portal/config",
                    sort_order=2,
                    created_by=admin.id,
                    updated_by=admin.id,
                    published_by=admin.id,
                    published_at=datetime.now(timezone.utc),
                ),
            ]
        )

    if db.scalar(select(QuickAction).limit(1)) is None:
        db.add_all(
            [
                QuickAction(
                    portal_id=portal.id,
                    content_key="oa_entry",
                    version=1,
                    status="published",
                    review_status="approved",
                    title="OA 审批",
                    subtitle="待办与流程入口",
                    description="快速进入常用审批流。",
                    summary="办公入口",
                    icon="DocumentChecked",
                    badge="高频",
                    color="#165dff",
                    action_text="打开",
                    action_url="/apps/oa",
                    sort_order=1,
                    created_by=admin.id,
                    updated_by=admin.id,
                    published_by=admin.id,
                    published_at=datetime.now(timezone.utc),
                ),
                QuickAction(
                    portal_id=portal.id,
                    content_key="hr_entry",
                    version=1,
                    status="published",
                    review_status="approved",
                    title="人事服务",
                    subtitle="入转调离与证明申请",
                    description="面向员工的常用人事服务入口。",
                    summary="HR 服务",
                    icon="User",
                    badge="常用",
                    color="#8b5cf6",
                    action_text="查看",
                    action_url="/apps/hr",
                    sort_order=2,
                    created_by=admin.id,
                    updated_by=admin.id,
                    published_by=admin.id,
                    published_at=datetime.now(timezone.utc),
                ),
            ]
        )

    if db.scalar(select(Banner).limit(1)) is None:
        db.add_all(
            [
                Banner(
                    portal_id=portal.id,
                    content_key="policy_banner",
                    version=1,
                    status="published",
                    review_status="approved",
                    title="年度预算申报已开放",
                    subtitle="请在 5 月 20 日前完成部门填报",
                    description="本周公告将通过首页滚动横幅同步给全员。",
                    summary="公告横幅",
                    icon="Bell",
                    badge="公告",
                    color="#f59e0b",
                    action_text="查看公告",
                    action_url="/announcements/budget",
                    sort_order=1,
                    exposure_count=128,
                    read_count=92,
                    created_by=admin.id,
                    updated_by=admin.id,
                    published_by=admin.id,
                    published_at=datetime.now(timezone.utc),
                ),
                Banner(
                    portal_id=portal.id,
                    content_key="release_banner",
                    version=1,
                    status="published",
                    review_status="approved",
                    title="门户首页发布节奏已升级",
                    subtitle="支持草稿、审核、发布和历史回滚",
                    description="首页配置变更全程留痕，可按版本快速恢复。",
                    summary="发布提醒",
                    icon="RefreshRight",
                    badge="更新",
                    color="#165dff",
                    action_text="查看历史",
                    action_url="/history",
                    sort_order=2,
                    exposure_count=86,
                    read_count=50,
                    created_by=admin.id,
                    updated_by=admin.id,
                    published_by=admin.id,
                    published_at=datetime.now(timezone.utc),
                ),
            ]
        )

    if db.scalar(select(NavigationItem).limit(1)) is None:
        db.add_all(
            [
                NavigationItem(
                    portal_id=portal.id,
                    content_key="nav_dashboard",
                    version=1,
                    status="published",
                    review_status="approved",
                    title="工作台",
                    subtitle="运营概览",
                    description="查看首页运营数据和趋势。",
                    summary="概览",
                    icon="PieChart",
                    route="/dashboard",
                    sort_order=1,
                    created_by=admin.id,
                    updated_by=admin.id,
                    published_by=admin.id,
                    published_at=datetime.now(timezone.utc),
                ),
                NavigationItem(
                    portal_id=portal.id,
                    content_key="nav_config",
                    version=1,
                    status="published",
                    review_status="approved",
                    title="门户配置",
                    subtitle="首页编辑",
                    description="管理卡片、入口、公告和导航。",
                    summary="配置",
                    icon="Setting",
                    route="/portal/config",
                    sort_order=2,
                    created_by=admin.id,
                    updated_by=admin.id,
                    published_by=admin.id,
                    published_at=datetime.now(timezone.utc),
                ),
            ]
        )

    db.flush()

    if db.scalar(select(PublishHistory).limit(1)) is None:
        snapshot = _portal_snapshot(
            portal,
            db.scalars(select(PortalCard).where(PortalCard.portal_id == portal.id)).all(),
            db.scalars(select(QuickAction).where(QuickAction.portal_id == portal.id)).all(),
            db.scalars(select(Banner).where(Banner.portal_id == portal.id)).all(),
            db.scalars(select(NavigationItem).where(NavigationItem.portal_id == portal.id)).all(),
        )
        db.add(
            PublishHistory(
                portal_id=portal.id,
                version=1,
                title="初始化门户首页",
                summary="首次发布演示门户配置",
                snapshot_json=json.dumps(snapshot, ensure_ascii=False),
                published_by=admin.id,
                published_by_name=admin.display_name,
                published_at=datetime.now(timezone.utc),
            )
        )

    if db.scalar(select(AccessStat).limit(1)) is None:
        today = date.today()
        db.add_all(
            [
                AccessStat(
                    stat_date=today,
                    event_type="visit",
                    target_type="portal",
                    target_key="portal_home",
                    target_title="门户首页",
                    user_id=admin.id,
                    count=186,
                ),
                AccessStat(
                    stat_date=today,
                    event_type="click",
                    target_type="quick_action",
                    target_key="oa_entry",
                    target_title="OA 审批",
                    user_id=admin.id,
                    count=68,
                ),
                AccessStat(
                    stat_date=today,
                    event_type="read",
                    target_type="banner",
                    target_key="policy_banner",
                    target_title="年度预算申报已开放",
                    user_id=admin.id,
                    count=92,
                ),
            ]
        )

    if db.scalar(select(RollbackLog).limit(1)) is None:
        db.add(
            RollbackLog(
                portal_id=portal.id,
                history_id=1,
                entity_type="portal",
                entity_key="portal_home",
                from_version=1,
                to_version=1,
                reason="初始化数据",
                operator_id=admin.id,
                operator_name=admin.display_name,
            )
        )

    db.commit()
    logger.info("数据库初始化完成")
