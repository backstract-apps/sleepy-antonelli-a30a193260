from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class LoyaltyTransactions(Base):
    __tablename__ = "loyalty_transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    order_id = Column(Integer, nullable=True)
    transaction_type = Column(String)
    points_delta = Column(Integer)
    balance_after = Column(Integer)
    description = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MenuCategories(Base):
    __tablename__ = "menu_categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    restaurant_id = Column(Integer)
    name = Column(String)
    description = Column(String, nullable=True)
    display_order = Column(Integer, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MenuItems(Base):
    __tablename__ = "menu_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    restaurant_id = Column(Integer)
    category_id = Column(Integer, nullable=True)
    name = Column(String)
    description = Column(String, nullable=True)
    base_price = Column(Float)
    image_url = Column(String, nullable=True)
    dietary_tags = Column(String, nullable=True)
    calories = Column(Integer, nullable=True)
    modifier_groups = Column(String, nullable=True)
    is_available = Column(Integer, nullable=True)
    display_order = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class NotificationLog(Base):
    __tablename__ = "notification_log"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    notification_type = Column(String)
    title = Column(String)
    body = Column(String, nullable=True)
    related_entity_type = Column(String, nullable=True)
    related_entity_id = Column(Integer, nullable=True)
    is_read = Column(Integer, nullable=True)
    sent_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Offers(Base):
    __tablename__ = "offers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    restaurant_id = Column(Integer, nullable=True)
    title = Column(String)
    description = Column(String, nullable=True)
    offer_type = Column(String)
    discount_value = Column(Float, nullable=True)
    promo_code = Column(String, nullable=True)
    min_order_value = Column(Float, nullable=True)
    max_discount_cap = Column(Float, nullable=True)
    applicable_order_modes = Column(String, nullable=True)
    loyalty_tier_required = Column(String, nullable=True)
    usage_limit = Column(Integer, nullable=True)
    usage_count = Column(Integer, nullable=True)
    valid_from_dt = Column(DateTime, server_default=text_sql("now()"))
    valid_until_dt = Column(DateTime, server_default=text_sql("now()"))
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class OrderItems(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer)
    menu_item_id = Column(Integer, nullable=True)
    item_name_snapshot = Column(String)
    unit_price = Column(Float)
    quantity = Column(Integer)
    customizations = Column(String, nullable=True)
    line_total = Column(Float)
    special_instructions = Column(String, nullable=True)


class OrderTrackingEvents(Base):
    __tablename__ = "order_tracking_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer)
    status = Column(String)
    note = Column(String, nullable=True)
    agent_geo_lat = Column(Float, nullable=True)
    agent_geo_lng = Column(Float, nullable=True)
    occurred_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Orders(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    restaurant_id = Column(Integer)
    order_mode = Column(String)
    table_number = Column(String, nullable=True)
    status = Column(String)
    subtotal = Column(Float)
    discount_applied = Column(Float, nullable=True)
    loyalty_points_used = Column(Integer, nullable=True)
    delivery_fee = Column(Float, nullable=True)
    total_amount = Column(Float)
    payment_method = Column(String, nullable=True)
    payment_status = Column(String, nullable=True)
    delivery_address_snapshot = Column(String, nullable=True)
    estimated_time_minutes = Column(Integer, nullable=True)
    special_instructions = Column(String, nullable=True)
    promo_code_used = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    auth_provider = Column(String, nullable=True)
    preferred_language = Column(String, nullable=True)
    theme_preference = Column(String, nullable=True)
    loyalty_points = Column(Integer, nullable=True)
    loyalty_tier = Column(String, nullable=True)
    avatar_url = Column(String, nullable=True)
    referral_code = Column(String, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PushNotificationSubscriptions(Base):
    __tablename__ = "push_notification_subscriptions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    endpoint = Column(String)
    p256dh_key = Column(String, nullable=True)
    auth_key = Column(String, nullable=True)
    device_label = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class QrTableSessions(Base):
    __tablename__ = "qr_table_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    restaurant_id = Column(Integer)
    table_number = Column(String)
    qr_token = Column(String)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Referrals(Base):
    __tablename__ = "referrals"

    id = Column(Integer, primary_key=True, autoincrement=True)
    referrer_user_id = Column(Integer)
    referee_user_id = Column(Integer, nullable=True)
    referral_code = Column(String)
    status = Column(String, nullable=True)
    referrer_points_awarded = Column(Integer, nullable=True)
    referee_points_awarded = Column(Integer, nullable=True)
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Reservations(Base):
    __tablename__ = "reservations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    restaurant_id = Column(Integer)
    party_size = Column(Integer)
    reservation_dt = Column(DateTime, server_default=text_sql("now()"))
    status = Column(String)
    special_notes = Column(String, nullable=True)
    qr_code_token = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Restaurants(Base):
    __tablename__ = "restaurants"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    description = Column(String, nullable=True)
    cuisine_tags = Column(String, nullable=True)
    address = Column(String)
    geo_lat = Column(Float, nullable=True)
    geo_lng = Column(Float, nullable=True)
    operating_hours = Column(String, nullable=True)
    avg_rating = Column(Float, nullable=True)
    total_reviews = Column(Integer, nullable=True)
    delivery_radius_km = Column(Float, nullable=True)
    min_order_value = Column(Float, nullable=True)
    price_tier = Column(Integer, nullable=True)
    pos_integration_id = Column(String, nullable=True)
    hero_image_url = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Reviews(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    restaurant_id = Column(Integer)
    order_id = Column(Integer, nullable=True)
    rating = Column(Integer)
    review_text = Column(String, nullable=True)
    is_visible = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserAddresses(Base):
    __tablename__ = "user_addresses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    label = Column(String, nullable=True)
    address_line1 = Column(String)
    address_line2 = Column(String, nullable=True)
    city = Column(String)
    state = Column(String, nullable=True)
    postal_code = Column(String, nullable=True)
    country = Column(String)
    geo_lat = Column(Float, nullable=True)
    geo_lng = Column(Float, nullable=True)
    is_default = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserFavoriteRestaurants(Base):
    __tablename__ = "user_favorite_restaurants"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    restaurant_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserOfferRedemptions(Base):
    __tablename__ = "user_offer_redemptions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    offer_id = Column(Integer)
    order_id = Column(Integer, nullable=True)
    redeemed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserPaymentMethods(Base):
    __tablename__ = "user_payment_methods"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    method_type = Column(String)
    provider = Column(String, nullable=True)
    token = Column(String, nullable=True)
    last_four = Column(String, nullable=True)
    expiry_month = Column(Integer, nullable=True)
    expiry_year = Column(Integer, nullable=True)
    is_default = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


