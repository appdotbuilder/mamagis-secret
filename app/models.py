from sqlmodel import SQLModel, Field, Relationship, JSON, Column
from datetime import datetime
from decimal import Decimal
from typing import Optional, List, Dict, Any
from enum import Enum


# Enums for status and category fields
class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PREPARING = "preparing"
    READY_FOR_PICKUP = "ready_for_pickup"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class CourierStatus(str, Enum):
    OFFLINE = "offline"
    AVAILABLE = "available"
    BUSY = "busy"
    ON_BREAK = "on_break"


class PaymentStatus(str, Enum):
    PENDING = "pending"
    PAID = "paid"
    FAILED = "failed"
    REFUNDED = "refunded"


class PromotionType(str, Enum):
    PERCENTAGE = "percentage"
    FIXED_AMOUNT = "fixed_amount"
    FREE_DELIVERY = "free_delivery"
    BUY_ONE_GET_ONE = "buy_one_get_one"


# Persistent models (stored in database)


class Customer(SQLModel, table=True):
    __tablename__ = "customers"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(unique=True, max_length=255, regex=r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
    phone: str = Field(max_length=20)
    first_name: str = Field(max_length=100)
    last_name: str = Field(max_length=100)
    date_of_birth: Optional[datetime] = Field(default=None)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    addresses: List["CustomerAddress"] = Relationship(back_populates="customer")
    orders: List["Order"] = Relationship(back_populates="customer")
    reviews: List["Review"] = Relationship(back_populates="customer")


class CustomerAddress(SQLModel, table=True):
    __tablename__ = "customer_addresses"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    customer_id: int = Field(foreign_key="customers.id")
    address_line1: str = Field(max_length=255)
    address_line2: Optional[str] = Field(default=None, max_length=255)
    city: str = Field(max_length=100)
    postal_code: str = Field(max_length=20)
    latitude: Optional[Decimal] = Field(default=None, max_digits=10, decimal_places=8)
    longitude: Optional[Decimal] = Field(default=None, max_digits=11, decimal_places=8)
    is_default: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    customer: Customer = Relationship(back_populates="addresses")
    orders: List["Order"] = Relationship(back_populates="delivery_address")


class Restaurant(SQLModel, table=True):
    __tablename__ = "restaurants"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=200)
    description: str = Field(default="", max_length=1000)
    phone: str = Field(max_length=20)
    email: str = Field(max_length=255)
    address_line1: str = Field(max_length=255)
    address_line2: Optional[str] = Field(default=None, max_length=255)
    city: str = Field(max_length=100)
    postal_code: str = Field(max_length=20)
    latitude: Decimal = Field(max_digits=10, decimal_places=8)
    longitude: Decimal = Field(max_digits=11, decimal_places=8)
    cuisine_type: str = Field(max_length=100)
    average_rating: Decimal = Field(default=Decimal("0"), max_digits=3, decimal_places=2)
    total_reviews: int = Field(default=0)
    delivery_fee: Decimal = Field(default=Decimal("0"), max_digits=8, decimal_places=2)
    minimum_order: Decimal = Field(default=Decimal("0"), max_digits=8, decimal_places=2)
    estimated_delivery_time: int = Field(default=30)  # in minutes
    is_active: bool = Field(default=True)
    is_featured: bool = Field(default=False)
    opening_hours: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    menu_categories: List["MenuCategory"] = Relationship(back_populates="restaurant")
    orders: List["Order"] = Relationship(back_populates="restaurant")
    reviews: List["Review"] = Relationship(back_populates="restaurant")
    promotions: List["Promotion"] = Relationship(back_populates="restaurant")


class MenuCategory(SQLModel, table=True):
    __tablename__ = "menu_categories"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    restaurant_id: int = Field(foreign_key="restaurants.id")
    name: str = Field(max_length=200)
    description: Optional[str] = Field(default=None, max_length=500)
    sort_order: int = Field(default=0)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    restaurant: Restaurant = Relationship(back_populates="menu_categories")
    menu_items: List["MenuItem"] = Relationship(back_populates="category")


class MenuItem(SQLModel, table=True):
    __tablename__ = "menu_items"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    category_id: int = Field(foreign_key="menu_categories.id")
    name: str = Field(max_length=200)
    description: str = Field(default="", max_length=1000)
    price: Decimal = Field(max_digits=8, decimal_places=2)
    image_url: Optional[str] = Field(default=None, max_length=500)
    is_vegetarian: bool = Field(default=False)
    is_vegan: bool = Field(default=False)
    is_spicy: bool = Field(default=False)
    allergens: List[str] = Field(default=[], sa_column=Column(JSON))
    nutritional_info: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    preparation_time: int = Field(default=15)  # in minutes
    is_available: bool = Field(default=True)
    is_featured: bool = Field(default=False)
    sort_order: int = Field(default=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    category: MenuCategory = Relationship(back_populates="menu_items")
    order_items: List["OrderItem"] = Relationship(back_populates="menu_item")


class Courier(SQLModel, table=True):
    __tablename__ = "couriers"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(unique=True, max_length=255)
    phone: str = Field(max_length=20)
    first_name: str = Field(max_length=100)
    last_name: str = Field(max_length=100)
    license_plate: str = Field(max_length=20)
    vehicle_type: str = Field(max_length=50)  # motorcycle, car, bicycle, etc.
    status: CourierStatus = Field(default=CourierStatus.OFFLINE)
    current_latitude: Optional[Decimal] = Field(default=None, max_digits=10, decimal_places=8)
    current_longitude: Optional[Decimal] = Field(default=None, max_digits=11, decimal_places=8)
    average_rating: Decimal = Field(default=Decimal("0"), max_digits=3, decimal_places=2)
    total_deliveries: int = Field(default=0)
    is_active: bool = Field(default=True)
    hired_date: datetime = Field(default_factory=datetime.utcnow)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    orders: List["Order"] = Relationship(back_populates="courier")


class Order(SQLModel, table=True):
    __tablename__ = "orders"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    order_number: str = Field(unique=True, max_length=50)
    customer_id: int = Field(foreign_key="customers.id")
    restaurant_id: int = Field(foreign_key="restaurants.id")
    courier_id: Optional[int] = Field(default=None, foreign_key="couriers.id")
    delivery_address_id: int = Field(foreign_key="customer_addresses.id")

    # Order details
    subtotal: Decimal = Field(max_digits=10, decimal_places=2)
    delivery_fee: Decimal = Field(max_digits=8, decimal_places=2)
    tax_amount: Decimal = Field(max_digits=8, decimal_places=2)
    discount_amount: Decimal = Field(default=Decimal("0"), max_digits=8, decimal_places=2)
    total_amount: Decimal = Field(max_digits=10, decimal_places=2)

    # Status and timing
    status: OrderStatus = Field(default=OrderStatus.PENDING)
    payment_status: PaymentStatus = Field(default=PaymentStatus.PENDING)
    estimated_delivery_time: datetime = Field()
    confirmed_at: Optional[datetime] = Field(default=None)
    prepared_at: Optional[datetime] = Field(default=None)
    picked_up_at: Optional[datetime] = Field(default=None)
    delivered_at: Optional[datetime] = Field(default=None)

    # Additional info
    special_instructions: Optional[str] = Field(default=None, max_length=500)
    promotion_code: Optional[str] = Field(default=None, max_length=50)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    customer: Customer = Relationship(back_populates="orders")
    restaurant: Restaurant = Relationship(back_populates="orders")
    courier: Optional[Courier] = Relationship(back_populates="orders")
    delivery_address: CustomerAddress = Relationship(back_populates="orders")
    order_items: List["OrderItem"] = Relationship(back_populates="order")
    order_tracking: List["OrderTracking"] = Relationship(back_populates="order")


class OrderItem(SQLModel, table=True):
    __tablename__ = "order_items"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    order_id: int = Field(foreign_key="orders.id")
    menu_item_id: int = Field(foreign_key="menu_items.id")
    quantity: int = Field(default=1)
    unit_price: Decimal = Field(max_digits=8, decimal_places=2)
    total_price: Decimal = Field(max_digits=8, decimal_places=2)
    special_requests: Optional[str] = Field(default=None, max_length=255)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    order: Order = Relationship(back_populates="order_items")
    menu_item: MenuItem = Relationship(back_populates="order_items")


class OrderTracking(SQLModel, table=True):
    __tablename__ = "order_tracking"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    order_id: int = Field(foreign_key="orders.id")
    status: OrderStatus = Field()
    latitude: Optional[Decimal] = Field(default=None, max_digits=10, decimal_places=8)
    longitude: Optional[Decimal] = Field(default=None, max_digits=11, decimal_places=8)
    notes: Optional[str] = Field(default=None, max_length=500)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    order: Order = Relationship(back_populates="order_tracking")


class Promotion(SQLModel, table=True):
    __tablename__ = "promotions"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    restaurant_id: Optional[int] = Field(default=None, foreign_key="restaurants.id")  # null for platform-wide promos
    code: str = Field(unique=True, max_length=50)
    name: str = Field(max_length=200)
    description: str = Field(max_length=1000)
    promotion_type: PromotionType = Field()
    discount_value: Decimal = Field(max_digits=8, decimal_places=2)  # percentage or fixed amount
    minimum_order_amount: Decimal = Field(default=Decimal("0"), max_digits=8, decimal_places=2)
    maximum_discount: Optional[Decimal] = Field(default=None, max_digits=8, decimal_places=2)
    usage_limit: Optional[int] = Field(default=None)
    usage_count: int = Field(default=0)
    start_date: datetime = Field()
    end_date: datetime = Field()
    is_active: bool = Field(default=True)
    applicable_days: List[str] = Field(default=[], sa_column=Column(JSON))  # ['monday', 'tuesday', ...]
    target_customer_segments: List[str] = Field(default=[], sa_column=Column(JSON))  # ['new', 'vip', 'frequent']
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    restaurant: Optional[Restaurant] = Relationship(back_populates="promotions")


class Review(SQLModel, table=True):
    __tablename__ = "reviews"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    customer_id: int = Field(foreign_key="customers.id")
    restaurant_id: int = Field(foreign_key="restaurants.id")
    order_id: Optional[int] = Field(default=None, foreign_key="orders.id")
    rating: int = Field(ge=1, le=5)  # 1-5 stars
    food_rating: Optional[int] = Field(default=None, ge=1, le=5)
    delivery_rating: Optional[int] = Field(default=None, ge=1, le=5)
    comment: Optional[str] = Field(default=None, max_length=1000)
    is_verified: bool = Field(default=False)  # verified purchase
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    customer: Customer = Relationship(back_populates="reviews")
    restaurant: Restaurant = Relationship(back_populates="reviews")


class PaymentTransaction(SQLModel, table=True):
    __tablename__ = "payment_transactions"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    order_id: int = Field(foreign_key="orders.id")
    transaction_id: str = Field(unique=True, max_length=100)  # from payment gateway
    payment_method: str = Field(max_length=50)  # credit_card, debit_card, digital_wallet, cash
    amount: Decimal = Field(max_digits=10, decimal_places=2)
    status: PaymentStatus = Field(default=PaymentStatus.PENDING)
    gateway_response: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    processed_at: Optional[datetime] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)


# Non-persistent schemas (for validation, forms, API requests/responses)


class CustomerCreate(SQLModel, table=False):
    email: str = Field(max_length=255, regex=r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
    phone: str = Field(max_length=20)
    first_name: str = Field(max_length=100)
    last_name: str = Field(max_length=100)
    date_of_birth: Optional[datetime] = Field(default=None)


class CustomerUpdate(SQLModel, table=False):
    phone: Optional[str] = Field(default=None, max_length=20)
    first_name: Optional[str] = Field(default=None, max_length=100)
    last_name: Optional[str] = Field(default=None, max_length=100)
    date_of_birth: Optional[datetime] = Field(default=None)


class RestaurantCreate(SQLModel, table=False):
    name: str = Field(max_length=200)
    description: str = Field(default="", max_length=1000)
    phone: str = Field(max_length=20)
    email: str = Field(max_length=255)
    address_line1: str = Field(max_length=255)
    address_line2: Optional[str] = Field(default=None, max_length=255)
    city: str = Field(max_length=100)
    postal_code: str = Field(max_length=20)
    latitude: Decimal = Field(max_digits=10, decimal_places=8)
    longitude: Decimal = Field(max_digits=11, decimal_places=8)
    cuisine_type: str = Field(max_length=100)
    delivery_fee: Decimal = Field(default=Decimal("0"), max_digits=8, decimal_places=2)
    minimum_order: Decimal = Field(default=Decimal("0"), max_digits=8, decimal_places=2)
    estimated_delivery_time: int = Field(default=30)
    opening_hours: Dict[str, Any] = Field(default={})


class MenuItemCreate(SQLModel, table=False):
    category_id: int
    name: str = Field(max_length=200)
    description: str = Field(default="", max_length=1000)
    price: Decimal = Field(max_digits=8, decimal_places=2)
    image_url: Optional[str] = Field(default=None, max_length=500)
    is_vegetarian: bool = Field(default=False)
    is_vegan: bool = Field(default=False)
    is_spicy: bool = Field(default=False)
    allergens: List[str] = Field(default=[])
    nutritional_info: Dict[str, Any] = Field(default={})
    preparation_time: int = Field(default=15)


class OrderCreate(SQLModel, table=False):
    customer_id: int
    restaurant_id: int
    delivery_address_id: int
    items: List[Dict[str, Any]]  # list of {menu_item_id, quantity, special_requests}
    special_instructions: Optional[str] = Field(default=None, max_length=500)
    promotion_code: Optional[str] = Field(default=None, max_length=50)


class PromotionCreate(SQLModel, table=False):
    restaurant_id: Optional[int] = Field(default=None)
    code: str = Field(max_length=50)
    name: str = Field(max_length=200)
    description: str = Field(max_length=1000)
    promotion_type: PromotionType
    discount_value: Decimal = Field(max_digits=8, decimal_places=2)
    minimum_order_amount: Decimal = Field(default=Decimal("0"), max_digits=8, decimal_places=2)
    maximum_discount: Optional[Decimal] = Field(default=None, max_digits=8, decimal_places=2)
    usage_limit: Optional[int] = Field(default=None)
    start_date: datetime
    end_date: datetime
    applicable_days: List[str] = Field(default=[])
    target_customer_segments: List[str] = Field(default=[])


class CourierCreate(SQLModel, table=False):
    email: str = Field(max_length=255)
    phone: str = Field(max_length=20)
    first_name: str = Field(max_length=100)
    last_name: str = Field(max_length=100)
    license_plate: str = Field(max_length=20)
    vehicle_type: str = Field(max_length=50)


class CourierLocationUpdate(SQLModel, table=False):
    latitude: Decimal = Field(max_digits=10, decimal_places=8)
    longitude: Decimal = Field(max_digits=11, decimal_places=8)
    status: CourierStatus


class ReviewCreate(SQLModel, table=False):
    customer_id: int
    restaurant_id: int
    order_id: Optional[int] = Field(default=None)
    rating: int = Field(ge=1, le=5)
    food_rating: Optional[int] = Field(default=None, ge=1, le=5)
    delivery_rating: Optional[int] = Field(default=None, ge=1, le=5)
    comment: Optional[str] = Field(default=None, max_length=1000)
