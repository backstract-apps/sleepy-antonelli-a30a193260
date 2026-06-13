from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class LoyaltyTransactions(BaseModel):
    user_id: int
    order_id: Optional[Union[int, float]]=None
    transaction_type: str
    points_delta: int
    balance_after: int
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadLoyaltyTransactions(BaseModel):
    user_id: int
    order_id: Optional[Union[int, float]]=None
    transaction_type: str
    points_delta: int
    balance_after: int
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MenuCategories(BaseModel):
    restaurant_id: int
    name: str
    description: Optional[str]=None
    display_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadMenuCategories(BaseModel):
    restaurant_id: int
    name: str
    description: Optional[str]=None
    display_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MenuItems(BaseModel):
    restaurant_id: int
    category_id: Optional[Union[int, float]]=None
    name: str
    description: Optional[str]=None
    base_price: float
    image_url: Optional[str]=None
    dietary_tags: Optional[str]=None
    calories: Optional[Union[int, float]]=None
    modifier_groups: Optional[str]=None
    is_available: Optional[Union[int, float]]=None
    display_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadMenuItems(BaseModel):
    restaurant_id: int
    category_id: Optional[Union[int, float]]=None
    name: str
    description: Optional[str]=None
    base_price: float
    image_url: Optional[str]=None
    dietary_tags: Optional[str]=None
    calories: Optional[Union[int, float]]=None
    modifier_groups: Optional[str]=None
    is_available: Optional[Union[int, float]]=None
    display_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NotificationLog(BaseModel):
    user_id: int
    notification_type: str
    title: str
    body: Optional[str]=None
    related_entity_type: Optional[str]=None
    related_entity_id: Optional[Union[int, float]]=None
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[Any]=None


class ReadNotificationLog(BaseModel):
    user_id: int
    notification_type: str
    title: str
    body: Optional[str]=None
    related_entity_type: Optional[str]=None
    related_entity_id: Optional[Union[int, float]]=None
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Offers(BaseModel):
    restaurant_id: Optional[Union[int, float]]=None
    title: str
    description: Optional[str]=None
    offer_type: str
    discount_value: Optional[float]=None
    promo_code: Optional[str]=None
    min_order_value: Optional[float]=None
    max_discount_cap: Optional[float]=None
    applicable_order_modes: Optional[str]=None
    loyalty_tier_required: Optional[str]=None
    usage_limit: Optional[Union[int, float]]=None
    usage_count: Optional[Union[int, float]]=None
    valid_from_dt: Any
    valid_until_dt: Any
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadOffers(BaseModel):
    restaurant_id: Optional[Union[int, float]]=None
    title: str
    description: Optional[str]=None
    offer_type: str
    discount_value: Optional[float]=None
    promo_code: Optional[str]=None
    min_order_value: Optional[float]=None
    max_discount_cap: Optional[float]=None
    applicable_order_modes: Optional[str]=None
    loyalty_tier_required: Optional[str]=None
    usage_limit: Optional[Union[int, float]]=None
    usage_count: Optional[Union[int, float]]=None
    valid_from_dt: Any
    valid_until_dt: Any
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class OrderItems(BaseModel):
    order_id: int
    menu_item_id: Optional[Union[int, float]]=None
    item_name_snapshot: str
    unit_price: float
    quantity: int
    customizations: Optional[str]=None
    line_total: float
    special_instructions: Optional[str]=None


class ReadOrderItems(BaseModel):
    order_id: int
    menu_item_id: Optional[Union[int, float]]=None
    item_name_snapshot: str
    unit_price: float
    quantity: int
    customizations: Optional[str]=None
    line_total: float
    special_instructions: Optional[str]=None
    class Config:
        from_attributes = True


class OrderTrackingEvents(BaseModel):
    order_id: int
    status: str
    note: Optional[str]=None
    agent_geo_lat: Optional[float]=None
    agent_geo_lng: Optional[float]=None
    occurred_at_dt: Optional[Any]=None


class ReadOrderTrackingEvents(BaseModel):
    order_id: int
    status: str
    note: Optional[str]=None
    agent_geo_lat: Optional[float]=None
    agent_geo_lng: Optional[float]=None
    occurred_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Orders(BaseModel):
    user_id: int
    restaurant_id: int
    order_mode: str
    table_number: Optional[str]=None
    status: str
    subtotal: float
    discount_applied: Optional[float]=None
    loyalty_points_used: Optional[Union[int, float]]=None
    delivery_fee: Optional[float]=None
    total_amount: float
    payment_method: Optional[str]=None
    payment_status: Optional[str]=None
    delivery_address_snapshot: Optional[str]=None
    estimated_time_minutes: Optional[Union[int, float]]=None
    special_instructions: Optional[str]=None
    promo_code_used: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadOrders(BaseModel):
    user_id: int
    restaurant_id: int
    order_mode: str
    table_number: Optional[str]=None
    status: str
    subtotal: float
    discount_applied: Optional[float]=None
    loyalty_points_used: Optional[Union[int, float]]=None
    delivery_fee: Optional[float]=None
    total_amount: float
    payment_method: Optional[str]=None
    payment_status: Optional[str]=None
    delivery_address_snapshot: Optional[str]=None
    estimated_time_minutes: Optional[Union[int, float]]=None
    special_instructions: Optional[str]=None
    promo_code_used: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    name: Optional[str]=None
    phone: Optional[str]=None
    auth_provider: Optional[str]=None
    preferred_language: Optional[str]=None
    theme_preference: Optional[str]=None
    loyalty_points: Optional[Union[int, float]]=None
    loyalty_tier: Optional[str]=None
    avatar_url: Optional[str]=None
    referral_code: Optional[str]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    name: Optional[str]=None
    phone: Optional[str]=None
    auth_provider: Optional[str]=None
    preferred_language: Optional[str]=None
    theme_preference: Optional[str]=None
    loyalty_points: Optional[Union[int, float]]=None
    loyalty_tier: Optional[str]=None
    avatar_url: Optional[str]=None
    referral_code: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PushNotificationSubscriptions(BaseModel):
    user_id: int
    endpoint: str
    p256dh_key: Optional[str]=None
    auth_key: Optional[str]=None
    device_label: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadPushNotificationSubscriptions(BaseModel):
    user_id: int
    endpoint: str
    p256dh_key: Optional[str]=None
    auth_key: Optional[str]=None
    device_label: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class QrTableSessions(BaseModel):
    restaurant_id: int
    table_number: str
    qr_token: str
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadQrTableSessions(BaseModel):
    restaurant_id: int
    table_number: str
    qr_token: str
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Referrals(BaseModel):
    referrer_user_id: int
    referee_user_id: Optional[Union[int, float]]=None
    referral_code: str
    status: Optional[str]=None
    referrer_points_awarded: Optional[Union[int, float]]=None
    referee_points_awarded: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadReferrals(BaseModel):
    referrer_user_id: int
    referee_user_id: Optional[Union[int, float]]=None
    referral_code: str
    status: Optional[str]=None
    referrer_points_awarded: Optional[Union[int, float]]=None
    referee_points_awarded: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Reservations(BaseModel):
    user_id: int
    restaurant_id: int
    party_size: int
    reservation_dt: Any
    status: str
    special_notes: Optional[str]=None
    qr_code_token: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadReservations(BaseModel):
    user_id: int
    restaurant_id: int
    party_size: int
    reservation_dt: Any
    status: str
    special_notes: Optional[str]=None
    qr_code_token: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Restaurants(BaseModel):
    name: str
    description: Optional[str]=None
    cuisine_tags: Optional[str]=None
    address: str
    geo_lat: Optional[float]=None
    geo_lng: Optional[float]=None
    operating_hours: Optional[str]=None
    avg_rating: Optional[float]=None
    total_reviews: Optional[Union[int, float]]=None
    delivery_radius_km: Optional[float]=None
    min_order_value: Optional[float]=None
    price_tier: Optional[Union[int, float]]=None
    pos_integration_id: Optional[str]=None
    hero_image_url: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadRestaurants(BaseModel):
    name: str
    description: Optional[str]=None
    cuisine_tags: Optional[str]=None
    address: str
    geo_lat: Optional[float]=None
    geo_lng: Optional[float]=None
    operating_hours: Optional[str]=None
    avg_rating: Optional[float]=None
    total_reviews: Optional[Union[int, float]]=None
    delivery_radius_km: Optional[float]=None
    min_order_value: Optional[float]=None
    price_tier: Optional[Union[int, float]]=None
    pos_integration_id: Optional[str]=None
    hero_image_url: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Reviews(BaseModel):
    user_id: int
    restaurant_id: int
    order_id: Optional[Union[int, float]]=None
    rating: int
    review_text: Optional[str]=None
    is_visible: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadReviews(BaseModel):
    user_id: int
    restaurant_id: int
    order_id: Optional[Union[int, float]]=None
    rating: int
    review_text: Optional[str]=None
    is_visible: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserAddresses(BaseModel):
    user_id: int
    label: Optional[str]=None
    address_line1: str
    address_line2: Optional[str]=None
    city: str
    state: Optional[str]=None
    postal_code: Optional[str]=None
    country: str
    geo_lat: Optional[float]=None
    geo_lng: Optional[float]=None
    is_default: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadUserAddresses(BaseModel):
    user_id: int
    label: Optional[str]=None
    address_line1: str
    address_line2: Optional[str]=None
    city: str
    state: Optional[str]=None
    postal_code: Optional[str]=None
    country: str
    geo_lat: Optional[float]=None
    geo_lng: Optional[float]=None
    is_default: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserFavoriteRestaurants(BaseModel):
    user_id: int
    restaurant_id: int
    created_at_dt: Optional[Any]=None


class ReadUserFavoriteRestaurants(BaseModel):
    user_id: int
    restaurant_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserOfferRedemptions(BaseModel):
    user_id: int
    offer_id: int
    order_id: Optional[Union[int, float]]=None
    redeemed_at_dt: Optional[Any]=None


class ReadUserOfferRedemptions(BaseModel):
    user_id: int
    offer_id: int
    order_id: Optional[Union[int, float]]=None
    redeemed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserPaymentMethods(BaseModel):
    user_id: int
    method_type: str
    provider: Optional[str]=None
    token: Optional[str]=None
    last_four: Optional[str]=None
    expiry_month: Optional[Union[int, float]]=None
    expiry_year: Optional[Union[int, float]]=None
    is_default: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadUserPaymentMethods(BaseModel):
    user_id: int
    method_type: str
    provider: Optional[str]=None
    token: Optional[str]=None
    last_four: Optional[str]=None
    expiry_month: Optional[Union[int, float]]=None
    expiry_year: Optional[Union[int, float]]=None
    is_default: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostUserOfferRedemptions(BaseModel):
    user_id: Union[int, float] = Field(...)
    offer_id: Union[int, float] = Field(...)
    order_id: Optional[Union[int, float]]=None
    redeemed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserOfferRedemptionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    offer_id: Union[int, float] = Field(...)
    order_id: Optional[Union[int, float]]=None
    redeemed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOrders(BaseModel):
    user_id: Union[int, float] = Field(...)
    restaurant_id: Union[int, float] = Field(...)
    order_mode: str = Field(..., max_length=20)
    table_number: Optional[str]=None
    status: str = Field(..., max_length=30)
    subtotal: Any = Field(...)
    discount_applied: Optional[Any]=None
    loyalty_points_used: Optional[Union[int, float]]=None
    delivery_fee: Optional[Any]=None
    total_amount: Any = Field(...)
    payment_method: Optional[str]=None
    payment_status: Optional[str]=None
    delivery_address_snapshot: Optional[str]=None
    estimated_time_minutes: Optional[Union[int, float]]=None
    special_instructions: Optional[str]=None
    promo_code_used: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOrdersId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    restaurant_id: Union[int, float] = Field(...)
    order_mode: str = Field(..., max_length=20)
    table_number: Optional[str]=None
    status: str = Field(..., max_length=30)
    subtotal: Any = Field(...)
    discount_applied: Optional[Any]=None
    loyalty_points_used: Optional[Union[int, float]]=None
    delivery_fee: Optional[Any]=None
    total_amount: Any = Field(...)
    payment_method: Optional[str]=None
    payment_status: Optional[str]=None
    delivery_address_snapshot: Optional[str]=None
    estimated_time_minutes: Optional[Union[int, float]]=None
    special_instructions: Optional[str]=None
    promo_code_used: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOrderTrackingEvents(BaseModel):
    order_id: Union[int, float] = Field(...)
    status: str = Field(..., max_length=30)
    note: Optional[str]=None
    agent_geo_lat: Optional[Any]=None
    agent_geo_lng: Optional[Any]=None
    occurred_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOrderTrackingEventsId(BaseModel):
    id: str = Field(..., max_length=100)
    order_id: Union[int, float] = Field(...)
    status: str = Field(..., max_length=30)
    note: Optional[str]=None
    agent_geo_lat: Optional[Any]=None
    agent_geo_lng: Optional[Any]=None
    occurred_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRestaurants(BaseModel):
    name: str = Field(..., max_length=150)
    description: Optional[str]=None
    cuisine_tags: Optional[str]=None
    address: str = Field(..., max_length=100)
    geo_lat: Optional[Any]=None
    geo_lng: Optional[Any]=None
    operating_hours: Optional[str]=None
    avg_rating: Optional[Any]=None
    total_reviews: Optional[Union[int, float]]=None
    delivery_radius_km: Optional[Any]=None
    min_order_value: Optional[Any]=None
    price_tier: Optional[Union[int, float]]=None
    pos_integration_id: Optional[str]=None
    hero_image_url: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMenuItems(BaseModel):
    restaurant_id: Union[int, float] = Field(...)
    category_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=150)
    description: Optional[str]=None
    base_price: Any = Field(...)
    image_url: Optional[str]=None
    dietary_tags: Optional[str]=None
    calories: Optional[Union[int, float]]=None
    modifier_groups: Optional[str]=None
    is_available: Optional[Union[int, float]]=None
    display_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMenuItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    restaurant_id: Union[int, float] = Field(...)
    category_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=150)
    description: Optional[str]=None
    base_price: Any = Field(...)
    image_url: Optional[str]=None
    dietary_tags: Optional[str]=None
    calories: Optional[Union[int, float]]=None
    modifier_groups: Optional[str]=None
    is_available: Optional[Union[int, float]]=None
    display_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserFavoriteRestaurants(BaseModel):
    user_id: Union[int, float] = Field(...)
    restaurant_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserFavoriteRestaurantsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    restaurant_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLoyaltyTransactions(BaseModel):
    user_id: Union[int, float] = Field(...)
    order_id: Optional[Union[int, float]]=None
    transaction_type: str = Field(..., max_length=30)
    points_delta: Union[int, float] = Field(...)
    balance_after: Union[int, float] = Field(...)
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLoyaltyTransactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    order_id: Optional[Union[int, float]]=None
    transaction_type: str = Field(..., max_length=30)
    points_delta: Union[int, float] = Field(...)
    balance_after: Union[int, float] = Field(...)
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserAddresses(BaseModel):
    user_id: Union[int, float] = Field(...)
    label: Optional[str]=None
    address_line1: str = Field(..., max_length=255)
    address_line2: Optional[str]=None
    city: str = Field(..., max_length=100)
    state: Optional[str]=None
    postal_code: Optional[str]=None
    country: str = Field(..., max_length=100)
    geo_lat: Optional[Any]=None
    geo_lng: Optional[Any]=None
    is_default: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserAddressesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    label: Optional[str]=None
    address_line1: str = Field(..., max_length=255)
    address_line2: Optional[str]=None
    city: str = Field(..., max_length=100)
    state: Optional[str]=None
    postal_code: Optional[str]=None
    country: str = Field(..., max_length=100)
    geo_lat: Optional[Any]=None
    geo_lng: Optional[Any]=None
    is_default: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostQrTableSessions(BaseModel):
    restaurant_id: Union[int, float] = Field(...)
    table_number: str = Field(..., max_length=20)
    qr_token: str = Field(..., max_length=255)
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQrTableSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    restaurant_id: Union[int, float] = Field(...)
    table_number: str = Field(..., max_length=20)
    qr_token: str = Field(..., max_length=255)
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReservations(BaseModel):
    user_id: Union[int, float] = Field(...)
    restaurant_id: Union[int, float] = Field(...)
    party_size: Union[int, float] = Field(...)
    reservation_dt: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    special_notes: Optional[str]=None
    qr_code_token: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserPaymentMethods(BaseModel):
    user_id: Union[int, float] = Field(...)
    method_type: str = Field(..., max_length=30)
    provider: Optional[str]=None
    token: Optional[str]=None
    last_four: Optional[str]=None
    expiry_month: Optional[Union[int, float]]=None
    expiry_year: Optional[Union[int, float]]=None
    is_default: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserPaymentMethodsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    method_type: str = Field(..., max_length=30)
    provider: Optional[str]=None
    token: Optional[str]=None
    last_four: Optional[str]=None
    expiry_month: Optional[Union[int, float]]=None
    expiry_year: Optional[Union[int, float]]=None
    is_default: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReservationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    restaurant_id: Union[int, float] = Field(...)
    party_size: Union[int, float] = Field(...)
    reservation_dt: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    special_notes: Optional[str]=None
    qr_code_token: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotificationLog(BaseModel):
    user_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=50)
    title: str = Field(..., max_length=255)
    body: Optional[str]=None
    related_entity_type: Optional[str]=None
    related_entity_id: Optional[Union[int, float]]=None
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRestaurantsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=150)
    description: Optional[str]=None
    cuisine_tags: Optional[str]=None
    address: str = Field(..., max_length=100)
    geo_lat: Optional[Any]=None
    geo_lng: Optional[Any]=None
    operating_hours: Optional[str]=None
    avg_rating: Optional[Any]=None
    total_reviews: Optional[Union[int, float]]=None
    delivery_radius_km: Optional[Any]=None
    min_order_value: Optional[Any]=None
    price_tier: Optional[Union[int, float]]=None
    pos_integration_id: Optional[str]=None
    hero_image_url: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationLogId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=50)
    title: str = Field(..., max_length=255)
    body: Optional[str]=None
    related_entity_type: Optional[str]=None
    related_entity_id: Optional[Union[int, float]]=None
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMenuCategories(BaseModel):
    restaurant_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    display_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMenuCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    restaurant_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    display_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPushNotificationSubscriptions(BaseModel):
    user_id: Union[int, float] = Field(...)
    endpoint: str = Field(..., max_length=1000)
    p256dh_key: Optional[str]=None
    auth_key: Optional[str]=None
    device_label: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPushNotificationSubscriptionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    endpoint: str = Field(..., max_length=1000)
    p256dh_key: Optional[str]=None
    auth_key: Optional[str]=None
    device_label: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: Optional[str]=None
    phone: Optional[str]=None
    auth_provider: Optional[str]=None
    preferred_language: Optional[str]=None
    theme_preference: Optional[str]=None
    loyalty_points: Optional[Union[int, float]]=None
    loyalty_tier: Optional[str]=None
    avatar_url: Optional[str]=None
    referral_code: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: Optional[str]=None
    phone: Optional[str]=None
    auth_provider: Optional[str]=None
    preferred_language: Optional[str]=None
    theme_preference: Optional[str]=None
    loyalty_points: Optional[Union[int, float]]=None
    loyalty_tier: Optional[str]=None
    avatar_url: Optional[str]=None
    referral_code: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReferrals(BaseModel):
    referrer_user_id: Union[int, float] = Field(...)
    referee_user_id: Optional[Union[int, float]]=None
    referral_code: str = Field(..., max_length=50)
    status: Optional[str]=None
    referrer_points_awarded: Optional[Union[int, float]]=None
    referee_points_awarded: Optional[Union[int, float]]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReferralsId(BaseModel):
    id: str = Field(..., max_length=100)
    referrer_user_id: Union[int, float] = Field(...)
    referee_user_id: Optional[Union[int, float]]=None
    referral_code: str = Field(..., max_length=50)
    status: Optional[str]=None
    referrer_points_awarded: Optional[Union[int, float]]=None
    referee_points_awarded: Optional[Union[int, float]]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOrderItems(BaseModel):
    order_id: Union[int, float] = Field(...)
    menu_item_id: Optional[Union[int, float]]=None
    item_name_snapshot: str = Field(..., max_length=150)
    unit_price: Any = Field(...)
    quantity: Union[int, float] = Field(...)
    customizations: Optional[str]=None
    line_total: Any = Field(...)
    special_instructions: Optional[str]=None

    class Config:
        from_attributes = True



class PutOrderItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    order_id: Union[int, float] = Field(...)
    menu_item_id: Optional[Union[int, float]]=None
    item_name_snapshot: str = Field(..., max_length=150)
    unit_price: Any = Field(...)
    quantity: Union[int, float] = Field(...)
    customizations: Optional[str]=None
    line_total: Any = Field(...)
    special_instructions: Optional[str]=None

    class Config:
        from_attributes = True



class PostOffers(BaseModel):
    restaurant_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=150)
    description: Optional[str]=None
    offer_type: str = Field(..., max_length=30)
    discount_value: Optional[Any]=None
    promo_code: Optional[str]=None
    min_order_value: Optional[Any]=None
    max_discount_cap: Optional[Any]=None
    applicable_order_modes: Optional[str]=None
    loyalty_tier_required: Optional[str]=None
    usage_limit: Optional[Union[int, float]]=None
    usage_count: Optional[Union[int, float]]=None
    valid_from_dt: str = Field(..., max_length=100)
    valid_until_dt: str = Field(..., max_length=100)
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOffersId(BaseModel):
    id: str = Field(..., max_length=100)
    restaurant_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=150)
    description: Optional[str]=None
    offer_type: str = Field(..., max_length=30)
    discount_value: Optional[Any]=None
    promo_code: Optional[str]=None
    min_order_value: Optional[Any]=None
    max_discount_cap: Optional[Any]=None
    applicable_order_modes: Optional[str]=None
    loyalty_tier_required: Optional[str]=None
    usage_limit: Optional[Union[int, float]]=None
    usage_count: Optional[Union[int, float]]=None
    valid_from_dt: str = Field(..., max_length=100)
    valid_until_dt: str = Field(..., max_length=100)
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReviews(BaseModel):
    user_id: Union[int, float] = Field(...)
    restaurant_id: Union[int, float] = Field(...)
    order_id: Optional[Union[int, float]]=None
    rating: Union[int, float] = Field(...)
    review_text: Optional[str]=None
    is_visible: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReviewsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    restaurant_id: Union[int, float] = Field(...)
    order_id: Optional[Union[int, float]]=None
    rating: Union[int, float] = Field(...)
    review_text: Optional[str]=None
    is_visible: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUserOfferRedemptionsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_offer_redemptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserOfferRedemptionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_offer_redemptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserFavoriteRestaurantsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_favorite_restaurants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOrdersIdQueryParams(BaseModel):
    """Query parameter validation for get_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOrdersIdQueryParams(BaseModel):
    """Query parameter validation for delete_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMenuItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_menu_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOrderTrackingEventsIdQueryParams(BaseModel):
    """Query parameter validation for get_order_tracking_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOrderTrackingEventsIdQueryParams(BaseModel):
    """Query parameter validation for delete_order_tracking_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRestaurantsIdQueryParams(BaseModel):
    """Query parameter validation for get_restaurants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMenuItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_menu_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserFavoriteRestaurantsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_favorite_restaurants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLoyaltyTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_loyalty_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLoyaltyTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_loyalty_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserAddressesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_addresses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserAddressesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_addresses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetQrTableSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_qr_table_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQrTableSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_qr_table_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserPaymentMethodsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_payment_methods_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReservationsIdQueryParams(BaseModel):
    """Query parameter validation for get_reservations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserPaymentMethodsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_payment_methods_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationLogIdQueryParams(BaseModel):
    """Query parameter validation for get_notification_log_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReservationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reservations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRestaurantsIdQueryParams(BaseModel):
    """Query parameter validation for delete_restaurants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationLogIdQueryParams(BaseModel):
    """Query parameter validation for delete_notification_log_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMenuCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_menu_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMenuCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_menu_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPushNotificationSubscriptionsIdQueryParams(BaseModel):
    """Query parameter validation for get_push_notification_subscriptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePushNotificationSubscriptionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_push_notification_subscriptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReferralsIdQueryParams(BaseModel):
    """Query parameter validation for get_referrals_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReferralsIdQueryParams(BaseModel):
    """Query parameter validation for delete_referrals_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOrderItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_order_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOrderItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_order_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOffersIdQueryParams(BaseModel):
    """Query parameter validation for get_offers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOffersIdQueryParams(BaseModel):
    """Query parameter validation for delete_offers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReviewsIdQueryParams(BaseModel):
    """Query parameter validation for get_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReviewsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
