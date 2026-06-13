from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_menu_items(
    request: Request,
    db: Session,
):

    query = db.query(models.MenuItems)

    menu_items_all = query.all()
    menu_items_all = (
        [new_data.to_dict() for new_data in menu_items_all]
        if menu_items_all
        else menu_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"menu_items_all": menu_items_all},
    }
    return res


async def get_loyalty_transactions(
    request: Request,
    db: Session,
):

    query = db.query(models.LoyaltyTransactions)

    loyalty_transactions_all = query.all()
    loyalty_transactions_all = (
        [new_data.to_dict() for new_data in loyalty_transactions_all]
        if loyalty_transactions_all
        else loyalty_transactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"loyalty_transactions_all": loyalty_transactions_all},
    }
    return res


async def get_user_offer_redemptions(
    request: Request,
    db: Session,
):

    query = db.query(models.UserOfferRedemptions)

    user_offer_redemptions_all = query.all()
    user_offer_redemptions_all = (
        [new_data.to_dict() for new_data in user_offer_redemptions_all]
        if user_offer_redemptions_all
        else user_offer_redemptions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_offer_redemptions_all": user_offer_redemptions_all},
    }
    return res


async def get_user_offer_redemptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserOfferRedemptions)
    query = query.filter(and_(models.UserOfferRedemptions.id == id))

    user_offer_redemptions_one = query.first()

    user_offer_redemptions_one = (
        (
            user_offer_redemptions_one.to_dict()
            if hasattr(user_offer_redemptions_one, "to_dict")
            else vars(user_offer_redemptions_one)
        )
        if user_offer_redemptions_one
        else user_offer_redemptions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_offer_redemptions_one": user_offer_redemptions_one},
    }
    return res


async def post_user_offer_redemptions(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserOfferRedemptions,
):
    user_id: Union[int, float] = raw_data.user_id
    offer_id: Union[int, float] = raw_data.offer_id
    order_id: Union[int, float] = raw_data.order_id
    redeemed_at_dt: str = convert_to_datetime(raw_data.redeemed_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "offer_id": offer_id,
        "order_id": order_id,
        "redeemed_at_dt": redeemed_at_dt,
    }
    new_user_offer_redemptions = models.UserOfferRedemptions(**record_to_be_added)
    db.add(new_user_offer_redemptions)
    db.commit()
    db.refresh(new_user_offer_redemptions)
    user_offer_redemptions_inserted_record = new_user_offer_redemptions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_offer_redemptions_inserted_record": user_offer_redemptions_inserted_record
        },
    }
    return res


async def put_user_offer_redemptions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserOfferRedemptionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    offer_id: Union[int, float] = raw_data.offer_id
    order_id: Union[int, float] = raw_data.order_id
    redeemed_at_dt: str = convert_to_datetime(raw_data.redeemed_at_dt)

    query = db.query(models.UserOfferRedemptions)
    query = query.filter(and_(models.UserOfferRedemptions.id == id))
    user_offer_redemptions_edited_record = query.first()

    if user_offer_redemptions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "offer_id": offer_id,
            "order_id": order_id,
            "redeemed_at_dt": redeemed_at_dt,
        }.items():
            setattr(user_offer_redemptions_edited_record, key, value)

        db.commit()

        db.refresh(user_offer_redemptions_edited_record)

        user_offer_redemptions_edited_record = (
            user_offer_redemptions_edited_record.to_dict()
            if hasattr(user_offer_redemptions_edited_record, "to_dict")
            else vars(user_offer_redemptions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_offer_redemptions_edited_record": user_offer_redemptions_edited_record
        },
    }
    return res


async def delete_user_offer_redemptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserOfferRedemptions)
    query = query.filter(and_(models.UserOfferRedemptions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_offer_redemptions_deleted = record_to_delete.to_dict()
    else:
        user_offer_redemptions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_offer_redemptions_deleted": user_offer_redemptions_deleted},
    }
    return res


async def get_user_favorite_restaurants(
    request: Request,
    db: Session,
):

    query = db.query(models.UserFavoriteRestaurants)

    user_favorite_restaurants_all = query.all()
    user_favorite_restaurants_all = (
        [new_data.to_dict() for new_data in user_favorite_restaurants_all]
        if user_favorite_restaurants_all
        else user_favorite_restaurants_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_favorite_restaurants_all": user_favorite_restaurants_all},
    }
    return res


async def get_user_favorite_restaurants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserFavoriteRestaurants)
    query = query.filter(and_(models.UserFavoriteRestaurants.id == id))

    user_favorite_restaurants_one = query.first()

    user_favorite_restaurants_one = (
        (
            user_favorite_restaurants_one.to_dict()
            if hasattr(user_favorite_restaurants_one, "to_dict")
            else vars(user_favorite_restaurants_one)
        )
        if user_favorite_restaurants_one
        else user_favorite_restaurants_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_favorite_restaurants_one": user_favorite_restaurants_one},
    }
    return res


async def get_user_addresses(
    request: Request,
    db: Session,
):

    query = db.query(models.UserAddresses)

    user_addresses_all = query.all()
    user_addresses_all = (
        [new_data.to_dict() for new_data in user_addresses_all]
        if user_addresses_all
        else user_addresses_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_addresses_all": user_addresses_all},
    }
    return res


async def get_orders(
    request: Request,
    db: Session,
):

    query = db.query(models.Orders)

    orders_all = query.all()
    orders_all = (
        [new_data.to_dict() for new_data in orders_all] if orders_all else orders_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_all": orders_all},
    }
    return res


async def get_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Orders)
    query = query.filter(and_(models.Orders.id == id))

    orders_one = query.first()

    orders_one = (
        (orders_one.to_dict() if hasattr(orders_one, "to_dict") else vars(orders_one))
        if orders_one
        else orders_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_one": orders_one},
    }
    return res


async def post_orders(
    request: Request,
    db: Session,
    raw_data: schemas.PostOrders,
):
    user_id: Union[int, float] = raw_data.user_id
    restaurant_id: Union[int, float] = raw_data.restaurant_id
    order_mode: str = raw_data.order_mode
    table_number: str = raw_data.table_number
    status: str = raw_data.status
    subtotal: float = raw_data.subtotal
    discount_applied: float = raw_data.discount_applied
    loyalty_points_used: Union[int, float] = raw_data.loyalty_points_used
    delivery_fee: float = raw_data.delivery_fee
    total_amount: float = raw_data.total_amount
    payment_method: str = raw_data.payment_method
    payment_status: str = raw_data.payment_status
    delivery_address_snapshot: str = raw_data.delivery_address_snapshot
    estimated_time_minutes: Union[int, float] = raw_data.estimated_time_minutes
    special_instructions: str = raw_data.special_instructions
    promo_code_used: str = raw_data.promo_code_used
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "subtotal": subtotal,
        "order_mode": order_mode,
        "delivery_fee": delivery_fee,
        "table_number": table_number,
        "total_amount": total_amount,
        "created_at_dt": created_at_dt,
        "restaurant_id": restaurant_id,
        "updated_at_dt": updated_at_dt,
        "payment_method": payment_method,
        "payment_status": payment_status,
        "promo_code_used": promo_code_used,
        "discount_applied": discount_applied,
        "loyalty_points_used": loyalty_points_used,
        "special_instructions": special_instructions,
        "estimated_time_minutes": estimated_time_minutes,
        "delivery_address_snapshot": delivery_address_snapshot,
    }
    new_orders = models.Orders(**record_to_be_added)
    db.add(new_orders)
    db.commit()
    db.refresh(new_orders)
    orders_inserted_record = new_orders.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_inserted_record": orders_inserted_record},
    }
    return res


async def put_orders_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOrdersId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    restaurant_id: Union[int, float] = raw_data.restaurant_id
    order_mode: str = raw_data.order_mode
    table_number: str = raw_data.table_number
    status: str = raw_data.status
    subtotal: float = raw_data.subtotal
    discount_applied: float = raw_data.discount_applied
    loyalty_points_used: Union[int, float] = raw_data.loyalty_points_used
    delivery_fee: float = raw_data.delivery_fee
    total_amount: float = raw_data.total_amount
    payment_method: str = raw_data.payment_method
    payment_status: str = raw_data.payment_status
    delivery_address_snapshot: str = raw_data.delivery_address_snapshot
    estimated_time_minutes: Union[int, float] = raw_data.estimated_time_minutes
    special_instructions: str = raw_data.special_instructions
    promo_code_used: str = raw_data.promo_code_used
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Orders)
    query = query.filter(and_(models.Orders.id == id))
    orders_edited_record = query.first()

    if orders_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "subtotal": subtotal,
            "order_mode": order_mode,
            "delivery_fee": delivery_fee,
            "table_number": table_number,
            "total_amount": total_amount,
            "created_at_dt": created_at_dt,
            "restaurant_id": restaurant_id,
            "updated_at_dt": updated_at_dt,
            "payment_method": payment_method,
            "payment_status": payment_status,
            "promo_code_used": promo_code_used,
            "discount_applied": discount_applied,
            "loyalty_points_used": loyalty_points_used,
            "special_instructions": special_instructions,
            "estimated_time_minutes": estimated_time_minutes,
            "delivery_address_snapshot": delivery_address_snapshot,
        }.items():
            setattr(orders_edited_record, key, value)

        db.commit()

        db.refresh(orders_edited_record)

        orders_edited_record = (
            orders_edited_record.to_dict()
            if hasattr(orders_edited_record, "to_dict")
            else vars(orders_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_edited_record": orders_edited_record},
    }
    return res


async def delete_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Orders)
    query = query.filter(and_(models.Orders.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        orders_deleted = record_to_delete.to_dict()
    else:
        orders_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"orders_deleted": orders_deleted},
    }
    return res


async def get_order_tracking_events(
    request: Request,
    db: Session,
):

    query = db.query(models.OrderTrackingEvents)

    order_tracking_events_all = query.all()
    order_tracking_events_all = (
        [new_data.to_dict() for new_data in order_tracking_events_all]
        if order_tracking_events_all
        else order_tracking_events_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_tracking_events_all": order_tracking_events_all},
    }
    return res


async def get_menu_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MenuItems)
    query = query.filter(and_(models.MenuItems.id == id))

    menu_items_one = query.first()

    menu_items_one = (
        (
            menu_items_one.to_dict()
            if hasattr(menu_items_one, "to_dict")
            else vars(menu_items_one)
        )
        if menu_items_one
        else menu_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"menu_items_one": menu_items_one},
    }
    return res


async def get_order_tracking_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OrderTrackingEvents)
    query = query.filter(and_(models.OrderTrackingEvents.id == id))

    order_tracking_events_one = query.first()

    order_tracking_events_one = (
        (
            order_tracking_events_one.to_dict()
            if hasattr(order_tracking_events_one, "to_dict")
            else vars(order_tracking_events_one)
        )
        if order_tracking_events_one
        else order_tracking_events_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_tracking_events_one": order_tracking_events_one},
    }
    return res


async def post_order_tracking_events(
    request: Request,
    db: Session,
    raw_data: schemas.PostOrderTrackingEvents,
):
    order_id: Union[int, float] = raw_data.order_id
    status: str = raw_data.status
    note: str = raw_data.note
    agent_geo_lat: float = raw_data.agent_geo_lat
    agent_geo_lng: float = raw_data.agent_geo_lng
    occurred_at_dt: str = convert_to_datetime(raw_data.occurred_at_dt)

    record_to_be_added = {
        "note": note,
        "status": status,
        "order_id": order_id,
        "agent_geo_lat": agent_geo_lat,
        "agent_geo_lng": agent_geo_lng,
        "occurred_at_dt": occurred_at_dt,
    }
    new_order_tracking_events = models.OrderTrackingEvents(**record_to_be_added)
    db.add(new_order_tracking_events)
    db.commit()
    db.refresh(new_order_tracking_events)
    order_tracking_events_inserted_record = new_order_tracking_events.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "order_tracking_events_inserted_record": order_tracking_events_inserted_record
        },
    }
    return res


async def put_order_tracking_events_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOrderTrackingEventsId,
):
    id: str = raw_data.id
    order_id: Union[int, float] = raw_data.order_id
    status: str = raw_data.status
    note: str = raw_data.note
    agent_geo_lat: float = raw_data.agent_geo_lat
    agent_geo_lng: float = raw_data.agent_geo_lng
    occurred_at_dt: str = convert_to_datetime(raw_data.occurred_at_dt)

    query = db.query(models.OrderTrackingEvents)
    query = query.filter(and_(models.OrderTrackingEvents.id == id))
    order_tracking_events_edited_record = query.first()

    if order_tracking_events_edited_record:
        for key, value in {
            "id": id,
            "note": note,
            "status": status,
            "order_id": order_id,
            "agent_geo_lat": agent_geo_lat,
            "agent_geo_lng": agent_geo_lng,
            "occurred_at_dt": occurred_at_dt,
        }.items():
            setattr(order_tracking_events_edited_record, key, value)

        db.commit()

        db.refresh(order_tracking_events_edited_record)

        order_tracking_events_edited_record = (
            order_tracking_events_edited_record.to_dict()
            if hasattr(order_tracking_events_edited_record, "to_dict")
            else vars(order_tracking_events_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "order_tracking_events_edited_record": order_tracking_events_edited_record
        },
    }
    return res


async def delete_order_tracking_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OrderTrackingEvents)
    query = query.filter(and_(models.OrderTrackingEvents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        order_tracking_events_deleted = record_to_delete.to_dict()
    else:
        order_tracking_events_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_tracking_events_deleted": order_tracking_events_deleted},
    }
    return res


async def get_restaurants(
    request: Request,
    db: Session,
):

    query = db.query(models.Restaurants)

    restaurants_all = query.all()
    restaurants_all = (
        [new_data.to_dict() for new_data in restaurants_all]
        if restaurants_all
        else restaurants_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"restaurants_all": restaurants_all},
    }
    return res


async def get_restaurants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Restaurants)
    query = query.filter(and_(models.Restaurants.id == id))

    restaurants_one = query.first()

    restaurants_one = (
        (
            restaurants_one.to_dict()
            if hasattr(restaurants_one, "to_dict")
            else vars(restaurants_one)
        )
        if restaurants_one
        else restaurants_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"restaurants_one": restaurants_one},
    }
    return res


async def post_restaurants(
    request: Request,
    db: Session,
    raw_data: schemas.PostRestaurants,
):
    name: str = raw_data.name
    description: str = raw_data.description
    cuisine_tags: str = raw_data.cuisine_tags
    address: str = raw_data.address
    geo_lat: float = raw_data.geo_lat
    geo_lng: float = raw_data.geo_lng
    operating_hours: str = raw_data.operating_hours
    avg_rating: float = raw_data.avg_rating
    total_reviews: Union[int, float] = raw_data.total_reviews
    delivery_radius_km: float = raw_data.delivery_radius_km
    min_order_value: float = raw_data.min_order_value
    price_tier: Union[int, float] = raw_data.price_tier
    pos_integration_id: str = raw_data.pos_integration_id
    hero_image_url: str = raw_data.hero_image_url
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "address": address,
        "geo_lat": geo_lat,
        "geo_lng": geo_lng,
        "is_active": is_active,
        "avg_rating": avg_rating,
        "price_tier": price_tier,
        "description": description,
        "cuisine_tags": cuisine_tags,
        "created_at_dt": created_at_dt,
        "total_reviews": total_reviews,
        "updated_at_dt": updated_at_dt,
        "hero_image_url": hero_image_url,
        "min_order_value": min_order_value,
        "operating_hours": operating_hours,
        "delivery_radius_km": delivery_radius_km,
        "pos_integration_id": pos_integration_id,
    }
    new_restaurants = models.Restaurants(**record_to_be_added)
    db.add(new_restaurants)
    db.commit()
    db.refresh(new_restaurants)
    restaurants_inserted_record = new_restaurants.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"restaurants_inserted_record": restaurants_inserted_record},
    }
    return res


async def get_referrals(
    request: Request,
    db: Session,
):

    query = db.query(models.Referrals)

    referrals_all = query.all()
    referrals_all = (
        [new_data.to_dict() for new_data in referrals_all]
        if referrals_all
        else referrals_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"referrals_all": referrals_all},
    }
    return res


async def post_menu_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostMenuItems,
):
    restaurant_id: Union[int, float] = raw_data.restaurant_id
    category_id: Union[int, float] = raw_data.category_id
    name: str = raw_data.name
    description: str = raw_data.description
    base_price: float = raw_data.base_price
    image_url: str = raw_data.image_url
    dietary_tags: str = raw_data.dietary_tags
    calories: Union[int, float] = raw_data.calories
    modifier_groups: str = raw_data.modifier_groups
    is_available: Union[int, float] = raw_data.is_available
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "calories": calories,
        "image_url": image_url,
        "base_price": base_price,
        "category_id": category_id,
        "description": description,
        "dietary_tags": dietary_tags,
        "is_available": is_available,
        "created_at_dt": created_at_dt,
        "display_order": display_order,
        "restaurant_id": restaurant_id,
        "updated_at_dt": updated_at_dt,
        "modifier_groups": modifier_groups,
    }
    new_menu_items = models.MenuItems(**record_to_be_added)
    db.add(new_menu_items)
    db.commit()
    db.refresh(new_menu_items)
    menu_items_inserted_record = new_menu_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"menu_items_inserted_record": menu_items_inserted_record},
    }
    return res


async def put_menu_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMenuItemsId,
):
    id: str = raw_data.id
    restaurant_id: Union[int, float] = raw_data.restaurant_id
    category_id: Union[int, float] = raw_data.category_id
    name: str = raw_data.name
    description: str = raw_data.description
    base_price: float = raw_data.base_price
    image_url: str = raw_data.image_url
    dietary_tags: str = raw_data.dietary_tags
    calories: Union[int, float] = raw_data.calories
    modifier_groups: str = raw_data.modifier_groups
    is_available: Union[int, float] = raw_data.is_available
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.MenuItems)
    query = query.filter(and_(models.MenuItems.id == id))
    menu_items_edited_record = query.first()

    if menu_items_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "calories": calories,
            "image_url": image_url,
            "base_price": base_price,
            "category_id": category_id,
            "description": description,
            "dietary_tags": dietary_tags,
            "is_available": is_available,
            "created_at_dt": created_at_dt,
            "display_order": display_order,
            "restaurant_id": restaurant_id,
            "updated_at_dt": updated_at_dt,
            "modifier_groups": modifier_groups,
        }.items():
            setattr(menu_items_edited_record, key, value)

        db.commit()

        db.refresh(menu_items_edited_record)

        menu_items_edited_record = (
            menu_items_edited_record.to_dict()
            if hasattr(menu_items_edited_record, "to_dict")
            else vars(menu_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"menu_items_edited_record": menu_items_edited_record},
    }
    return res


async def delete_menu_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MenuItems)
    query = query.filter(and_(models.MenuItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        menu_items_deleted = record_to_delete.to_dict()
    else:
        menu_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"menu_items_deleted": menu_items_deleted},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_order_items(
    request: Request,
    db: Session,
):

    query = db.query(models.OrderItems)

    order_items_all = query.all()
    order_items_all = (
        [new_data.to_dict() for new_data in order_items_all]
        if order_items_all
        else order_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_all": order_items_all},
    }
    return res


async def post_user_favorite_restaurants(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserFavoriteRestaurants,
):
    user_id: Union[int, float] = raw_data.user_id
    restaurant_id: Union[int, float] = raw_data.restaurant_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "restaurant_id": restaurant_id,
    }
    new_user_favorite_restaurants = models.UserFavoriteRestaurants(**record_to_be_added)
    db.add(new_user_favorite_restaurants)
    db.commit()
    db.refresh(new_user_favorite_restaurants)
    user_favorite_restaurants_inserted_record = new_user_favorite_restaurants.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_favorite_restaurants_inserted_record": user_favorite_restaurants_inserted_record
        },
    }
    return res


async def put_user_favorite_restaurants_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserFavoriteRestaurantsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    restaurant_id: Union[int, float] = raw_data.restaurant_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserFavoriteRestaurants)
    query = query.filter(and_(models.UserFavoriteRestaurants.id == id))
    user_favorite_restaurants_edited_record = query.first()

    if user_favorite_restaurants_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "restaurant_id": restaurant_id,
        }.items():
            setattr(user_favorite_restaurants_edited_record, key, value)

        db.commit()

        db.refresh(user_favorite_restaurants_edited_record)

        user_favorite_restaurants_edited_record = (
            user_favorite_restaurants_edited_record.to_dict()
            if hasattr(user_favorite_restaurants_edited_record, "to_dict")
            else vars(user_favorite_restaurants_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_favorite_restaurants_edited_record": user_favorite_restaurants_edited_record
        },
    }
    return res


async def delete_user_favorite_restaurants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserFavoriteRestaurants)
    query = query.filter(and_(models.UserFavoriteRestaurants.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_favorite_restaurants_deleted = record_to_delete.to_dict()
    else:
        user_favorite_restaurants_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_favorite_restaurants_deleted": user_favorite_restaurants_deleted
        },
    }
    return res


async def get_offers(
    request: Request,
    db: Session,
):

    query = db.query(models.Offers)

    offers_all = query.all()
    offers_all = (
        [new_data.to_dict() for new_data in offers_all] if offers_all else offers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"offers_all": offers_all},
    }
    return res


async def get_reviews(
    request: Request,
    db: Session,
):

    query = db.query(models.Reviews)

    reviews_all = query.all()
    reviews_all = (
        [new_data.to_dict() for new_data in reviews_all] if reviews_all else reviews_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_all": reviews_all},
    }
    return res


async def get_loyalty_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LoyaltyTransactions)
    query = query.filter(and_(models.LoyaltyTransactions.id == id))

    loyalty_transactions_one = query.first()

    loyalty_transactions_one = (
        (
            loyalty_transactions_one.to_dict()
            if hasattr(loyalty_transactions_one, "to_dict")
            else vars(loyalty_transactions_one)
        )
        if loyalty_transactions_one
        else loyalty_transactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"loyalty_transactions_one": loyalty_transactions_one},
    }
    return res


async def post_loyalty_transactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostLoyaltyTransactions,
):
    user_id: Union[int, float] = raw_data.user_id
    order_id: Union[int, float] = raw_data.order_id
    transaction_type: str = raw_data.transaction_type
    points_delta: Union[int, float] = raw_data.points_delta
    balance_after: Union[int, float] = raw_data.balance_after
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "order_id": order_id,
        "description": description,
        "points_delta": points_delta,
        "balance_after": balance_after,
        "created_at_dt": created_at_dt,
        "transaction_type": transaction_type,
    }
    new_loyalty_transactions = models.LoyaltyTransactions(**record_to_be_added)
    db.add(new_loyalty_transactions)
    db.commit()
    db.refresh(new_loyalty_transactions)
    loyalty_transactions_inserted_record = new_loyalty_transactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "loyalty_transactions_inserted_record": loyalty_transactions_inserted_record
        },
    }
    return res


async def put_loyalty_transactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLoyaltyTransactionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    order_id: Union[int, float] = raw_data.order_id
    transaction_type: str = raw_data.transaction_type
    points_delta: Union[int, float] = raw_data.points_delta
    balance_after: Union[int, float] = raw_data.balance_after
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.LoyaltyTransactions)
    query = query.filter(and_(models.LoyaltyTransactions.id == id))
    loyalty_transactions_edited_record = query.first()

    if loyalty_transactions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "order_id": order_id,
            "description": description,
            "points_delta": points_delta,
            "balance_after": balance_after,
            "created_at_dt": created_at_dt,
            "transaction_type": transaction_type,
        }.items():
            setattr(loyalty_transactions_edited_record, key, value)

        db.commit()

        db.refresh(loyalty_transactions_edited_record)

        loyalty_transactions_edited_record = (
            loyalty_transactions_edited_record.to_dict()
            if hasattr(loyalty_transactions_edited_record, "to_dict")
            else vars(loyalty_transactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "loyalty_transactions_edited_record": loyalty_transactions_edited_record
        },
    }
    return res


async def delete_loyalty_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LoyaltyTransactions)
    query = query.filter(and_(models.LoyaltyTransactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        loyalty_transactions_deleted = record_to_delete.to_dict()
    else:
        loyalty_transactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"loyalty_transactions_deleted": loyalty_transactions_deleted},
    }
    return res


async def get_user_addresses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserAddresses)
    query = query.filter(and_(models.UserAddresses.id == id))

    user_addresses_one = query.first()

    user_addresses_one = (
        (
            user_addresses_one.to_dict()
            if hasattr(user_addresses_one, "to_dict")
            else vars(user_addresses_one)
        )
        if user_addresses_one
        else user_addresses_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_addresses_one": user_addresses_one},
    }
    return res


async def post_user_addresses(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserAddresses,
):
    user_id: Union[int, float] = raw_data.user_id
    label: str = raw_data.label
    address_line1: str = raw_data.address_line1
    address_line2: str = raw_data.address_line2
    city: str = raw_data.city
    state: str = raw_data.state
    postal_code: str = raw_data.postal_code
    country: str = raw_data.country
    geo_lat: float = raw_data.geo_lat
    geo_lng: float = raw_data.geo_lng
    is_default: Union[int, float] = raw_data.is_default
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "city": city,
        "label": label,
        "state": state,
        "country": country,
        "geo_lat": geo_lat,
        "geo_lng": geo_lng,
        "user_id": user_id,
        "is_default": is_default,
        "postal_code": postal_code,
        "address_line1": address_line1,
        "address_line2": address_line2,
        "created_at_dt": created_at_dt,
    }
    new_user_addresses = models.UserAddresses(**record_to_be_added)
    db.add(new_user_addresses)
    db.commit()
    db.refresh(new_user_addresses)
    user_addresses_inserted_record = new_user_addresses.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_addresses_inserted_record": user_addresses_inserted_record},
    }
    return res


async def put_user_addresses_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserAddressesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    label: str = raw_data.label
    address_line1: str = raw_data.address_line1
    address_line2: str = raw_data.address_line2
    city: str = raw_data.city
    state: str = raw_data.state
    postal_code: str = raw_data.postal_code
    country: str = raw_data.country
    geo_lat: float = raw_data.geo_lat
    geo_lng: float = raw_data.geo_lng
    is_default: Union[int, float] = raw_data.is_default
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserAddresses)
    query = query.filter(and_(models.UserAddresses.id == id))
    user_addresses_edited_record = query.first()

    if user_addresses_edited_record:
        for key, value in {
            "id": id,
            "city": city,
            "label": label,
            "state": state,
            "country": country,
            "geo_lat": geo_lat,
            "geo_lng": geo_lng,
            "user_id": user_id,
            "is_default": is_default,
            "postal_code": postal_code,
            "address_line1": address_line1,
            "address_line2": address_line2,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(user_addresses_edited_record, key, value)

        db.commit()

        db.refresh(user_addresses_edited_record)

        user_addresses_edited_record = (
            user_addresses_edited_record.to_dict()
            if hasattr(user_addresses_edited_record, "to_dict")
            else vars(user_addresses_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_addresses_edited_record": user_addresses_edited_record},
    }
    return res


async def delete_user_addresses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserAddresses)
    query = query.filter(and_(models.UserAddresses.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_addresses_deleted = record_to_delete.to_dict()
    else:
        user_addresses_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_addresses_deleted": user_addresses_deleted},
    }
    return res


async def get_qr_table_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.QrTableSessions)

    qr_table_sessions_all = query.all()
    qr_table_sessions_all = (
        [new_data.to_dict() for new_data in qr_table_sessions_all]
        if qr_table_sessions_all
        else qr_table_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"qr_table_sessions_all": qr_table_sessions_all},
    }
    return res


async def get_qr_table_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QrTableSessions)
    query = query.filter(and_(models.QrTableSessions.id == id))

    qr_table_sessions_one = query.first()

    qr_table_sessions_one = (
        (
            qr_table_sessions_one.to_dict()
            if hasattr(qr_table_sessions_one, "to_dict")
            else vars(qr_table_sessions_one)
        )
        if qr_table_sessions_one
        else qr_table_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"qr_table_sessions_one": qr_table_sessions_one},
    }
    return res


async def post_qr_table_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostQrTableSessions,
):
    restaurant_id: Union[int, float] = raw_data.restaurant_id
    table_number: str = raw_data.table_number
    qr_token: str = raw_data.qr_token
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "qr_token": qr_token,
        "is_active": is_active,
        "table_number": table_number,
        "created_at_dt": created_at_dt,
        "restaurant_id": restaurant_id,
    }
    new_qr_table_sessions = models.QrTableSessions(**record_to_be_added)
    db.add(new_qr_table_sessions)
    db.commit()
    db.refresh(new_qr_table_sessions)
    qr_table_sessions_inserted_record = new_qr_table_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "qr_table_sessions_inserted_record": qr_table_sessions_inserted_record
        },
    }
    return res


async def put_qr_table_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQrTableSessionsId,
):
    id: str = raw_data.id
    restaurant_id: Union[int, float] = raw_data.restaurant_id
    table_number: str = raw_data.table_number
    qr_token: str = raw_data.qr_token
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.QrTableSessions)
    query = query.filter(and_(models.QrTableSessions.id == id))
    qr_table_sessions_edited_record = query.first()

    if qr_table_sessions_edited_record:
        for key, value in {
            "id": id,
            "qr_token": qr_token,
            "is_active": is_active,
            "table_number": table_number,
            "created_at_dt": created_at_dt,
            "restaurant_id": restaurant_id,
        }.items():
            setattr(qr_table_sessions_edited_record, key, value)

        db.commit()

        db.refresh(qr_table_sessions_edited_record)

        qr_table_sessions_edited_record = (
            qr_table_sessions_edited_record.to_dict()
            if hasattr(qr_table_sessions_edited_record, "to_dict")
            else vars(qr_table_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"qr_table_sessions_edited_record": qr_table_sessions_edited_record},
    }
    return res


async def delete_qr_table_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QrTableSessions)
    query = query.filter(and_(models.QrTableSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        qr_table_sessions_deleted = record_to_delete.to_dict()
    else:
        qr_table_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"qr_table_sessions_deleted": qr_table_sessions_deleted},
    }
    return res


async def get_user_payment_methods(
    request: Request,
    db: Session,
):

    query = db.query(models.UserPaymentMethods)

    user_payment_methods_all = query.all()
    user_payment_methods_all = (
        [new_data.to_dict() for new_data in user_payment_methods_all]
        if user_payment_methods_all
        else user_payment_methods_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_payment_methods_all": user_payment_methods_all},
    }
    return res


async def get_user_payment_methods_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserPaymentMethods)
    query = query.filter(and_(models.UserPaymentMethods.id == id))

    user_payment_methods_one = query.first()

    user_payment_methods_one = (
        (
            user_payment_methods_one.to_dict()
            if hasattr(user_payment_methods_one, "to_dict")
            else vars(user_payment_methods_one)
        )
        if user_payment_methods_one
        else user_payment_methods_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_payment_methods_one": user_payment_methods_one},
    }
    return res


async def get_reservations(
    request: Request,
    db: Session,
):

    query = db.query(models.Reservations)

    reservations_all = query.all()
    reservations_all = (
        [new_data.to_dict() for new_data in reservations_all]
        if reservations_all
        else reservations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reservations_all": reservations_all},
    }
    return res


async def get_reservations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reservations)
    query = query.filter(and_(models.Reservations.id == id))

    reservations_one = query.first()

    reservations_one = (
        (
            reservations_one.to_dict()
            if hasattr(reservations_one, "to_dict")
            else vars(reservations_one)
        )
        if reservations_one
        else reservations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reservations_one": reservations_one},
    }
    return res


async def post_reservations(
    request: Request,
    db: Session,
    raw_data: schemas.PostReservations,
):
    user_id: Union[int, float] = raw_data.user_id
    restaurant_id: Union[int, float] = raw_data.restaurant_id
    party_size: Union[int, float] = raw_data.party_size
    reservation_dt: str = convert_to_datetime(raw_data.reservation_dt)
    status: str = raw_data.status
    special_notes: str = raw_data.special_notes
    qr_code_token: str = raw_data.qr_code_token
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "party_size": party_size,
        "created_at_dt": created_at_dt,
        "qr_code_token": qr_code_token,
        "restaurant_id": restaurant_id,
        "special_notes": special_notes,
        "updated_at_dt": updated_at_dt,
        "reservation_dt": reservation_dt,
    }
    new_reservations = models.Reservations(**record_to_be_added)
    db.add(new_reservations)
    db.commit()
    db.refresh(new_reservations)
    reservations_inserted_record = new_reservations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reservations_inserted_record": reservations_inserted_record},
    }
    return res


async def post_user_payment_methods(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserPaymentMethods,
):
    user_id: Union[int, float] = raw_data.user_id
    method_type: str = raw_data.method_type
    provider: str = raw_data.provider
    token: str = raw_data.token
    last_four: str = raw_data.last_four
    expiry_month: Union[int, float] = raw_data.expiry_month
    expiry_year: Union[int, float] = raw_data.expiry_year
    is_default: Union[int, float] = raw_data.is_default
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "token": token,
        "user_id": user_id,
        "provider": provider,
        "last_four": last_four,
        "is_default": is_default,
        "expiry_year": expiry_year,
        "method_type": method_type,
        "expiry_month": expiry_month,
        "created_at_dt": created_at_dt,
    }
    new_user_payment_methods = models.UserPaymentMethods(**record_to_be_added)
    db.add(new_user_payment_methods)
    db.commit()
    db.refresh(new_user_payment_methods)
    user_payment_methods_inserted_record = new_user_payment_methods.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_payment_methods_inserted_record": user_payment_methods_inserted_record
        },
    }
    return res


async def put_user_payment_methods_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserPaymentMethodsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    method_type: str = raw_data.method_type
    provider: str = raw_data.provider
    token: str = raw_data.token
    last_four: str = raw_data.last_four
    expiry_month: Union[int, float] = raw_data.expiry_month
    expiry_year: Union[int, float] = raw_data.expiry_year
    is_default: Union[int, float] = raw_data.is_default
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserPaymentMethods)
    query = query.filter(and_(models.UserPaymentMethods.id == id))
    user_payment_methods_edited_record = query.first()

    if user_payment_methods_edited_record:
        for key, value in {
            "id": id,
            "token": token,
            "user_id": user_id,
            "provider": provider,
            "last_four": last_four,
            "is_default": is_default,
            "expiry_year": expiry_year,
            "method_type": method_type,
            "expiry_month": expiry_month,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(user_payment_methods_edited_record, key, value)

        db.commit()

        db.refresh(user_payment_methods_edited_record)

        user_payment_methods_edited_record = (
            user_payment_methods_edited_record.to_dict()
            if hasattr(user_payment_methods_edited_record, "to_dict")
            else vars(user_payment_methods_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_payment_methods_edited_record": user_payment_methods_edited_record
        },
    }
    return res


async def delete_user_payment_methods_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserPaymentMethods)
    query = query.filter(and_(models.UserPaymentMethods.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_payment_methods_deleted = record_to_delete.to_dict()
    else:
        user_payment_methods_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_payment_methods_deleted": user_payment_methods_deleted},
    }
    return res


async def put_reservations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReservationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    restaurant_id: Union[int, float] = raw_data.restaurant_id
    party_size: Union[int, float] = raw_data.party_size
    reservation_dt: str = convert_to_datetime(raw_data.reservation_dt)
    status: str = raw_data.status
    special_notes: str = raw_data.special_notes
    qr_code_token: str = raw_data.qr_code_token
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Reservations)
    query = query.filter(and_(models.Reservations.id == id))
    reservations_edited_record = query.first()

    if reservations_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "party_size": party_size,
            "created_at_dt": created_at_dt,
            "qr_code_token": qr_code_token,
            "restaurant_id": restaurant_id,
            "special_notes": special_notes,
            "updated_at_dt": updated_at_dt,
            "reservation_dt": reservation_dt,
        }.items():
            setattr(reservations_edited_record, key, value)

        db.commit()

        db.refresh(reservations_edited_record)

        reservations_edited_record = (
            reservations_edited_record.to_dict()
            if hasattr(reservations_edited_record, "to_dict")
            else vars(reservations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reservations_edited_record": reservations_edited_record},
    }
    return res


async def get_notification_log(
    request: Request,
    db: Session,
):

    query = db.query(models.NotificationLog)

    notification_log_all = query.all()
    notification_log_all = (
        [new_data.to_dict() for new_data in notification_log_all]
        if notification_log_all
        else notification_log_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_log_all": notification_log_all},
    }
    return res


async def get_notification_log_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationLog)
    query = query.filter(and_(models.NotificationLog.id == id))

    notification_log_one = query.first()

    notification_log_one = (
        (
            notification_log_one.to_dict()
            if hasattr(notification_log_one, "to_dict")
            else vars(notification_log_one)
        )
        if notification_log_one
        else notification_log_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_log_one": notification_log_one},
    }
    return res


async def post_notification_log(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotificationLog,
):
    user_id: Union[int, float] = raw_data.user_id
    notification_type: str = raw_data.notification_type
    title: str = raw_data.title
    body: str = raw_data.body
    related_entity_type: str = raw_data.related_entity_type
    related_entity_id: Union[int, float] = raw_data.related_entity_id
    is_read: Union[int, float] = raw_data.is_read
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    record_to_be_added = {
        "body": body,
        "title": title,
        "is_read": is_read,
        "user_id": user_id,
        "sent_at_dt": sent_at_dt,
        "notification_type": notification_type,
        "related_entity_id": related_entity_id,
        "related_entity_type": related_entity_type,
    }
    new_notification_log = models.NotificationLog(**record_to_be_added)
    db.add(new_notification_log)
    db.commit()
    db.refresh(new_notification_log)
    notification_log_inserted_record = new_notification_log.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_log_inserted_record": notification_log_inserted_record},
    }
    return res


async def delete_reservations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reservations)
    query = query.filter(and_(models.Reservations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reservations_deleted = record_to_delete.to_dict()
    else:
        reservations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reservations_deleted": reservations_deleted},
    }
    return res


async def put_restaurants_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRestaurantsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    description: str = raw_data.description
    cuisine_tags: str = raw_data.cuisine_tags
    address: str = raw_data.address
    geo_lat: float = raw_data.geo_lat
    geo_lng: float = raw_data.geo_lng
    operating_hours: str = raw_data.operating_hours
    avg_rating: float = raw_data.avg_rating
    total_reviews: Union[int, float] = raw_data.total_reviews
    delivery_radius_km: float = raw_data.delivery_radius_km
    min_order_value: float = raw_data.min_order_value
    price_tier: Union[int, float] = raw_data.price_tier
    pos_integration_id: str = raw_data.pos_integration_id
    hero_image_url: str = raw_data.hero_image_url
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Restaurants)
    query = query.filter(and_(models.Restaurants.id == id))
    restaurants_edited_record = query.first()

    if restaurants_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "address": address,
            "geo_lat": geo_lat,
            "geo_lng": geo_lng,
            "is_active": is_active,
            "avg_rating": avg_rating,
            "price_tier": price_tier,
            "description": description,
            "cuisine_tags": cuisine_tags,
            "created_at_dt": created_at_dt,
            "total_reviews": total_reviews,
            "updated_at_dt": updated_at_dt,
            "hero_image_url": hero_image_url,
            "min_order_value": min_order_value,
            "operating_hours": operating_hours,
            "delivery_radius_km": delivery_radius_km,
            "pos_integration_id": pos_integration_id,
        }.items():
            setattr(restaurants_edited_record, key, value)

        db.commit()

        db.refresh(restaurants_edited_record)

        restaurants_edited_record = (
            restaurants_edited_record.to_dict()
            if hasattr(restaurants_edited_record, "to_dict")
            else vars(restaurants_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"restaurants_edited_record": restaurants_edited_record},
    }
    return res


async def delete_restaurants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Restaurants)
    query = query.filter(and_(models.Restaurants.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        restaurants_deleted = record_to_delete.to_dict()
    else:
        restaurants_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"restaurants_deleted": restaurants_deleted},
    }
    return res


async def put_notification_log_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationLogId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    notification_type: str = raw_data.notification_type
    title: str = raw_data.title
    body: str = raw_data.body
    related_entity_type: str = raw_data.related_entity_type
    related_entity_id: Union[int, float] = raw_data.related_entity_id
    is_read: Union[int, float] = raw_data.is_read
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    query = db.query(models.NotificationLog)
    query = query.filter(and_(models.NotificationLog.id == id))
    notification_log_edited_record = query.first()

    if notification_log_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "title": title,
            "is_read": is_read,
            "user_id": user_id,
            "sent_at_dt": sent_at_dt,
            "notification_type": notification_type,
            "related_entity_id": related_entity_id,
            "related_entity_type": related_entity_type,
        }.items():
            setattr(notification_log_edited_record, key, value)

        db.commit()

        db.refresh(notification_log_edited_record)

        notification_log_edited_record = (
            notification_log_edited_record.to_dict()
            if hasattr(notification_log_edited_record, "to_dict")
            else vars(notification_log_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_log_edited_record": notification_log_edited_record},
    }
    return res


async def delete_notification_log_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationLog)
    query = query.filter(and_(models.NotificationLog.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notification_log_deleted = record_to_delete.to_dict()
    else:
        notification_log_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_log_deleted": notification_log_deleted},
    }
    return res


async def get_menu_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.MenuCategories)

    menu_categories_all = query.all()
    menu_categories_all = (
        [new_data.to_dict() for new_data in menu_categories_all]
        if menu_categories_all
        else menu_categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"menu_categories_all": menu_categories_all},
    }
    return res


async def get_menu_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MenuCategories)
    query = query.filter(and_(models.MenuCategories.id == id))

    menu_categories_one = query.first()

    menu_categories_one = (
        (
            menu_categories_one.to_dict()
            if hasattr(menu_categories_one, "to_dict")
            else vars(menu_categories_one)
        )
        if menu_categories_one
        else menu_categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"menu_categories_one": menu_categories_one},
    }
    return res


async def post_menu_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostMenuCategories,
):
    restaurant_id: Union[int, float] = raw_data.restaurant_id
    name: str = raw_data.name
    description: str = raw_data.description
    display_order: Union[int, float] = raw_data.display_order
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "is_active": is_active,
        "description": description,
        "created_at_dt": created_at_dt,
        "display_order": display_order,
        "restaurant_id": restaurant_id,
    }
    new_menu_categories = models.MenuCategories(**record_to_be_added)
    db.add(new_menu_categories)
    db.commit()
    db.refresh(new_menu_categories)
    menu_categories_inserted_record = new_menu_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"menu_categories_inserted_record": menu_categories_inserted_record},
    }
    return res


async def put_menu_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMenuCategoriesId,
):
    id: str = raw_data.id
    restaurant_id: Union[int, float] = raw_data.restaurant_id
    name: str = raw_data.name
    description: str = raw_data.description
    display_order: Union[int, float] = raw_data.display_order
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.MenuCategories)
    query = query.filter(and_(models.MenuCategories.id == id))
    menu_categories_edited_record = query.first()

    if menu_categories_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "is_active": is_active,
            "description": description,
            "created_at_dt": created_at_dt,
            "display_order": display_order,
            "restaurant_id": restaurant_id,
        }.items():
            setattr(menu_categories_edited_record, key, value)

        db.commit()

        db.refresh(menu_categories_edited_record)

        menu_categories_edited_record = (
            menu_categories_edited_record.to_dict()
            if hasattr(menu_categories_edited_record, "to_dict")
            else vars(menu_categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"menu_categories_edited_record": menu_categories_edited_record},
    }
    return res


async def delete_menu_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MenuCategories)
    query = query.filter(and_(models.MenuCategories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        menu_categories_deleted = record_to_delete.to_dict()
    else:
        menu_categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"menu_categories_deleted": menu_categories_deleted},
    }
    return res


async def get_push_notification_subscriptions(
    request: Request,
    db: Session,
):

    query = db.query(models.PushNotificationSubscriptions)

    push_notification_subscriptions_all = query.all()
    push_notification_subscriptions_all = (
        [new_data.to_dict() for new_data in push_notification_subscriptions_all]
        if push_notification_subscriptions_all
        else push_notification_subscriptions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "push_notification_subscriptions_all": push_notification_subscriptions_all
        },
    }
    return res


async def get_push_notification_subscriptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PushNotificationSubscriptions)
    query = query.filter(and_(models.PushNotificationSubscriptions.id == id))

    push_notification_subscriptions_one = query.first()

    push_notification_subscriptions_one = (
        (
            push_notification_subscriptions_one.to_dict()
            if hasattr(push_notification_subscriptions_one, "to_dict")
            else vars(push_notification_subscriptions_one)
        )
        if push_notification_subscriptions_one
        else push_notification_subscriptions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "push_notification_subscriptions_one": push_notification_subscriptions_one
        },
    }
    return res


async def post_push_notification_subscriptions(
    request: Request,
    db: Session,
    raw_data: schemas.PostPushNotificationSubscriptions,
):
    user_id: Union[int, float] = raw_data.user_id
    endpoint: str = raw_data.endpoint
    p256dh_key: str = raw_data.p256dh_key
    auth_key: str = raw_data.auth_key
    device_label: str = raw_data.device_label
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "auth_key": auth_key,
        "endpoint": endpoint,
        "is_active": is_active,
        "p256dh_key": p256dh_key,
        "device_label": device_label,
        "created_at_dt": created_at_dt,
    }
    new_push_notification_subscriptions = models.PushNotificationSubscriptions(
        **record_to_be_added
    )
    db.add(new_push_notification_subscriptions)
    db.commit()
    db.refresh(new_push_notification_subscriptions)
    push_notification_subscriptions_inserted_record = (
        new_push_notification_subscriptions.to_dict()
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "push_notification_subscriptions_inserted_record": push_notification_subscriptions_inserted_record
        },
    }
    return res


async def put_push_notification_subscriptions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPushNotificationSubscriptionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    endpoint: str = raw_data.endpoint
    p256dh_key: str = raw_data.p256dh_key
    auth_key: str = raw_data.auth_key
    device_label: str = raw_data.device_label
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PushNotificationSubscriptions)
    query = query.filter(and_(models.PushNotificationSubscriptions.id == id))
    push_notification_subscriptions_edited_record = query.first()

    if push_notification_subscriptions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "auth_key": auth_key,
            "endpoint": endpoint,
            "is_active": is_active,
            "p256dh_key": p256dh_key,
            "device_label": device_label,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(push_notification_subscriptions_edited_record, key, value)

        db.commit()

        db.refresh(push_notification_subscriptions_edited_record)

        push_notification_subscriptions_edited_record = (
            push_notification_subscriptions_edited_record.to_dict()
            if hasattr(push_notification_subscriptions_edited_record, "to_dict")
            else vars(push_notification_subscriptions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "push_notification_subscriptions_edited_record": push_notification_subscriptions_edited_record
        },
    }
    return res


async def delete_push_notification_subscriptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PushNotificationSubscriptions)
    query = query.filter(and_(models.PushNotificationSubscriptions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        push_notification_subscriptions_deleted = record_to_delete.to_dict()
    else:
        push_notification_subscriptions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "push_notification_subscriptions_deleted": push_notification_subscriptions_deleted
        },
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone: str = raw_data.phone
    auth_provider: str = raw_data.auth_provider
    preferred_language: str = raw_data.preferred_language
    theme_preference: str = raw_data.theme_preference
    loyalty_points: Union[int, float] = raw_data.loyalty_points
    loyalty_tier: str = raw_data.loyalty_tier
    avatar_url: str = raw_data.avatar_url
    referral_code: str = raw_data.referral_code
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "phone": phone,
        "user_id": user_id,
        "avatar_url": avatar_url,
        "loyalty_tier": loyalty_tier,
        "auth_provider": auth_provider,
        "referral_code": referral_code,
        "updated_at_dt": updated_at_dt,
        "loyalty_points": loyalty_points,
        "theme_preference": theme_preference,
        "preferred_language": preferred_language,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone: str = raw_data.phone
    auth_provider: str = raw_data.auth_provider
    preferred_language: str = raw_data.preferred_language
    theme_preference: str = raw_data.theme_preference
    loyalty_points: Union[int, float] = raw_data.loyalty_points
    loyalty_tier: str = raw_data.loyalty_tier
    avatar_url: str = raw_data.avatar_url
    referral_code: str = raw_data.referral_code
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "phone": phone,
            "user_id": user_id,
            "avatar_url": avatar_url,
            "loyalty_tier": loyalty_tier,
            "auth_provider": auth_provider,
            "referral_code": referral_code,
            "updated_at_dt": updated_at_dt,
            "loyalty_points": loyalty_points,
            "theme_preference": theme_preference,
            "preferred_language": preferred_language,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_referrals_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Referrals)
    query = query.filter(and_(models.Referrals.id == id))

    referrals_one = query.first()

    referrals_one = (
        (
            referrals_one.to_dict()
            if hasattr(referrals_one, "to_dict")
            else vars(referrals_one)
        )
        if referrals_one
        else referrals_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"referrals_one": referrals_one},
    }
    return res


async def post_referrals(
    request: Request,
    db: Session,
    raw_data: schemas.PostReferrals,
):
    referrer_user_id: Union[int, float] = raw_data.referrer_user_id
    referee_user_id: Union[int, float] = raw_data.referee_user_id
    referral_code: str = raw_data.referral_code
    status: str = raw_data.status
    referrer_points_awarded: Union[int, float] = raw_data.referrer_points_awarded
    referee_points_awarded: Union[int, float] = raw_data.referee_points_awarded
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "created_at_dt": created_at_dt,
        "referral_code": referral_code,
        "completed_at_dt": completed_at_dt,
        "referee_user_id": referee_user_id,
        "referrer_user_id": referrer_user_id,
        "referee_points_awarded": referee_points_awarded,
        "referrer_points_awarded": referrer_points_awarded,
    }
    new_referrals = models.Referrals(**record_to_be_added)
    db.add(new_referrals)
    db.commit()
    db.refresh(new_referrals)
    referrals_inserted_record = new_referrals.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"referrals_inserted_record": referrals_inserted_record},
    }
    return res


async def put_referrals_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReferralsId,
):
    id: str = raw_data.id
    referrer_user_id: Union[int, float] = raw_data.referrer_user_id
    referee_user_id: Union[int, float] = raw_data.referee_user_id
    referral_code: str = raw_data.referral_code
    status: str = raw_data.status
    referrer_points_awarded: Union[int, float] = raw_data.referrer_points_awarded
    referee_points_awarded: Union[int, float] = raw_data.referee_points_awarded
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Referrals)
    query = query.filter(and_(models.Referrals.id == id))
    referrals_edited_record = query.first()

    if referrals_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "created_at_dt": created_at_dt,
            "referral_code": referral_code,
            "completed_at_dt": completed_at_dt,
            "referee_user_id": referee_user_id,
            "referrer_user_id": referrer_user_id,
            "referee_points_awarded": referee_points_awarded,
            "referrer_points_awarded": referrer_points_awarded,
        }.items():
            setattr(referrals_edited_record, key, value)

        db.commit()

        db.refresh(referrals_edited_record)

        referrals_edited_record = (
            referrals_edited_record.to_dict()
            if hasattr(referrals_edited_record, "to_dict")
            else vars(referrals_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"referrals_edited_record": referrals_edited_record},
    }
    return res


async def delete_referrals_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Referrals)
    query = query.filter(and_(models.Referrals.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        referrals_deleted = record_to_delete.to_dict()
    else:
        referrals_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"referrals_deleted": referrals_deleted},
    }
    return res


async def get_order_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OrderItems)
    query = query.filter(and_(models.OrderItems.id == id))

    order_items_one = query.first()

    order_items_one = (
        (
            order_items_one.to_dict()
            if hasattr(order_items_one, "to_dict")
            else vars(order_items_one)
        )
        if order_items_one
        else order_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_one": order_items_one},
    }
    return res


async def post_order_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostOrderItems,
):
    order_id: Union[int, float] = raw_data.order_id
    menu_item_id: Union[int, float] = raw_data.menu_item_id
    item_name_snapshot: str = raw_data.item_name_snapshot
    unit_price: float = raw_data.unit_price
    quantity: Union[int, float] = raw_data.quantity
    customizations: str = raw_data.customizations
    line_total: float = raw_data.line_total
    special_instructions: str = raw_data.special_instructions

    record_to_be_added = {
        "order_id": order_id,
        "quantity": quantity,
        "line_total": line_total,
        "unit_price": unit_price,
        "menu_item_id": menu_item_id,
        "customizations": customizations,
        "item_name_snapshot": item_name_snapshot,
        "special_instructions": special_instructions,
    }
    new_order_items = models.OrderItems(**record_to_be_added)
    db.add(new_order_items)
    db.commit()
    db.refresh(new_order_items)
    order_items_inserted_record = new_order_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_inserted_record": order_items_inserted_record},
    }
    return res


async def put_order_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOrderItemsId,
):
    id: str = raw_data.id
    order_id: Union[int, float] = raw_data.order_id
    menu_item_id: Union[int, float] = raw_data.menu_item_id
    item_name_snapshot: str = raw_data.item_name_snapshot
    unit_price: float = raw_data.unit_price
    quantity: Union[int, float] = raw_data.quantity
    customizations: str = raw_data.customizations
    line_total: float = raw_data.line_total
    special_instructions: str = raw_data.special_instructions

    query = db.query(models.OrderItems)
    query = query.filter(and_(models.OrderItems.id == id))
    order_items_edited_record = query.first()

    if order_items_edited_record:
        for key, value in {
            "id": id,
            "order_id": order_id,
            "quantity": quantity,
            "line_total": line_total,
            "unit_price": unit_price,
            "menu_item_id": menu_item_id,
            "customizations": customizations,
            "item_name_snapshot": item_name_snapshot,
            "special_instructions": special_instructions,
        }.items():
            setattr(order_items_edited_record, key, value)

        db.commit()

        db.refresh(order_items_edited_record)

        order_items_edited_record = (
            order_items_edited_record.to_dict()
            if hasattr(order_items_edited_record, "to_dict")
            else vars(order_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_edited_record": order_items_edited_record},
    }
    return res


async def delete_order_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OrderItems)
    query = query.filter(and_(models.OrderItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        order_items_deleted = record_to_delete.to_dict()
    else:
        order_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"order_items_deleted": order_items_deleted},
    }
    return res


async def get_offers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Offers)
    query = query.filter(and_(models.Offers.id == id))

    offers_one = query.first()

    offers_one = (
        (offers_one.to_dict() if hasattr(offers_one, "to_dict") else vars(offers_one))
        if offers_one
        else offers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"offers_one": offers_one},
    }
    return res


async def post_offers(
    request: Request,
    db: Session,
    raw_data: schemas.PostOffers,
):
    restaurant_id: Union[int, float] = raw_data.restaurant_id
    title: str = raw_data.title
    description: str = raw_data.description
    offer_type: str = raw_data.offer_type
    discount_value: float = raw_data.discount_value
    promo_code: str = raw_data.promo_code
    min_order_value: float = raw_data.min_order_value
    max_discount_cap: float = raw_data.max_discount_cap
    applicable_order_modes: str = raw_data.applicable_order_modes
    loyalty_tier_required: str = raw_data.loyalty_tier_required
    usage_limit: Union[int, float] = raw_data.usage_limit
    usage_count: Union[int, float] = raw_data.usage_count
    valid_from_dt: str = convert_to_datetime(raw_data.valid_from_dt)
    valid_until_dt: str = convert_to_datetime(raw_data.valid_until_dt)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "is_active": is_active,
        "offer_type": offer_type,
        "promo_code": promo_code,
        "description": description,
        "usage_count": usage_count,
        "usage_limit": usage_limit,
        "created_at_dt": created_at_dt,
        "restaurant_id": restaurant_id,
        "valid_from_dt": valid_from_dt,
        "discount_value": discount_value,
        "valid_until_dt": valid_until_dt,
        "min_order_value": min_order_value,
        "max_discount_cap": max_discount_cap,
        "loyalty_tier_required": loyalty_tier_required,
        "applicable_order_modes": applicable_order_modes,
    }
    new_offers = models.Offers(**record_to_be_added)
    db.add(new_offers)
    db.commit()
    db.refresh(new_offers)
    offers_inserted_record = new_offers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"offers_inserted_record": offers_inserted_record},
    }
    return res


async def put_offers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOffersId,
):
    id: str = raw_data.id
    restaurant_id: Union[int, float] = raw_data.restaurant_id
    title: str = raw_data.title
    description: str = raw_data.description
    offer_type: str = raw_data.offer_type
    discount_value: float = raw_data.discount_value
    promo_code: str = raw_data.promo_code
    min_order_value: float = raw_data.min_order_value
    max_discount_cap: float = raw_data.max_discount_cap
    applicable_order_modes: str = raw_data.applicable_order_modes
    loyalty_tier_required: str = raw_data.loyalty_tier_required
    usage_limit: Union[int, float] = raw_data.usage_limit
    usage_count: Union[int, float] = raw_data.usage_count
    valid_from_dt: str = convert_to_datetime(raw_data.valid_from_dt)
    valid_until_dt: str = convert_to_datetime(raw_data.valid_until_dt)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Offers)
    query = query.filter(and_(models.Offers.id == id))
    offers_edited_record = query.first()

    if offers_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "is_active": is_active,
            "offer_type": offer_type,
            "promo_code": promo_code,
            "description": description,
            "usage_count": usage_count,
            "usage_limit": usage_limit,
            "created_at_dt": created_at_dt,
            "restaurant_id": restaurant_id,
            "valid_from_dt": valid_from_dt,
            "discount_value": discount_value,
            "valid_until_dt": valid_until_dt,
            "min_order_value": min_order_value,
            "max_discount_cap": max_discount_cap,
            "loyalty_tier_required": loyalty_tier_required,
            "applicable_order_modes": applicable_order_modes,
        }.items():
            setattr(offers_edited_record, key, value)

        db.commit()

        db.refresh(offers_edited_record)

        offers_edited_record = (
            offers_edited_record.to_dict()
            if hasattr(offers_edited_record, "to_dict")
            else vars(offers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"offers_edited_record": offers_edited_record},
    }
    return res


async def delete_offers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Offers)
    query = query.filter(and_(models.Offers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        offers_deleted = record_to_delete.to_dict()
    else:
        offers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"offers_deleted": offers_deleted},
    }
    return res


async def get_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    reviews_one = query.first()

    reviews_one = (
        (
            reviews_one.to_dict()
            if hasattr(reviews_one, "to_dict")
            else vars(reviews_one)
        )
        if reviews_one
        else reviews_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_one": reviews_one},
    }
    return res


async def post_reviews(
    request: Request,
    db: Session,
    raw_data: schemas.PostReviews,
):
    user_id: Union[int, float] = raw_data.user_id
    restaurant_id: Union[int, float] = raw_data.restaurant_id
    order_id: Union[int, float] = raw_data.order_id
    rating: Union[int, float] = raw_data.rating
    review_text: str = raw_data.review_text
    is_visible: Union[int, float] = raw_data.is_visible
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "rating": rating,
        "user_id": user_id,
        "order_id": order_id,
        "is_visible": is_visible,
        "review_text": review_text,
        "created_at_dt": created_at_dt,
        "restaurant_id": restaurant_id,
        "updated_at_dt": updated_at_dt,
    }
    new_reviews = models.Reviews(**record_to_be_added)
    db.add(new_reviews)
    db.commit()
    db.refresh(new_reviews)
    reviews_inserted_record = new_reviews.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_inserted_record": reviews_inserted_record},
    }
    return res


async def put_reviews_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReviewsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    restaurant_id: Union[int, float] = raw_data.restaurant_id
    order_id: Union[int, float] = raw_data.order_id
    rating: Union[int, float] = raw_data.rating
    review_text: str = raw_data.review_text
    is_visible: Union[int, float] = raw_data.is_visible
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))
    reviews_edited_record = query.first()

    if reviews_edited_record:
        for key, value in {
            "id": id,
            "rating": rating,
            "user_id": user_id,
            "order_id": order_id,
            "is_visible": is_visible,
            "review_text": review_text,
            "created_at_dt": created_at_dt,
            "restaurant_id": restaurant_id,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(reviews_edited_record, key, value)

        db.commit()

        db.refresh(reviews_edited_record)

        reviews_edited_record = (
            reviews_edited_record.to_dict()
            if hasattr(reviews_edited_record, "to_dict")
            else vars(reviews_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_edited_record": reviews_edited_record},
    }
    return res


async def delete_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reviews_deleted = record_to_delete.to_dict()
    else:
        reviews_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_deleted": reviews_deleted},
    }
    return res
