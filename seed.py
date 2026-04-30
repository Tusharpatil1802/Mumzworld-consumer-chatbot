# seed/seed.py
import asyncio
import sys
import os
from datetime import datetime, timedelta

# Add parent directory to path so we can import config and database
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/mumzworld")


def days_ago(n):
    return datetime.utcnow() - timedelta(days=n)


def days_from_now(n):
    return datetime.utcnow() + timedelta(days=n)


CUSTOMERS = [
    {"customer_id": "MZ-1001", "name": "Sara Al Mansouri",  "name_ar": "سارة المنصوري",  "email": "sara@example.com",   "phone": "+971501234567"},
    {"customer_id": "MZ-1002", "name": "Fatima Hassan",     "name_ar": "فاطمة حسن",       "email": "fatima@example.com", "phone": "+971502345678"},
    {"customer_id": "MZ-1003", "name": "Aisha Khalid",      "name_ar": "عائشة خالد",      "email": "aisha@example.com",  "phone": "+971503456789"},
    {"customer_id": "MZ-1004", "name": "Layla Nasser",      "name_ar": "ليلى ناصر",       "email": "layla@example.com",  "phone": "+971504567890"},
]

PRODUCTS = [
    # Strollers
    {"product_id": "P-001", "name": "Cybex Balios S Lux Stroller", "name_ar": "عربة سايبكس باليوس S لوكس",
     "description": "Premium reversible stroller with one-hand fold, suitable from birth",
     "description_ar": "عربة أطفال فاخرة قابلة للعكس بطي بيد واحدة، مناسبة من الولادة",
     "category": "strollers", "category_ar": "عربات الأطفال", "brand": "Cybex",
     "price": 1899, "currency": "AED", "age_range": "0-4 years",
     "in_stock": True, "rating": 4.8, "review_count": 234,
     "tags": ["premium", "newborn", "reversible", "lightweight", "travel"]},

    {"product_id": "P-002", "name": "Joie Litetrax 4 Stroller", "name_ar": "عربة جوي لايتتراكس 4",
     "description": "Compact lightweight stroller with parent-facing option and large storage",
     "description_ar": "عربة خفيفة مدمجة مع خيار مواجهة الوالدين وتخزين كبير",
     "category": "strollers", "category_ar": "عربات الأطفال", "brand": "Joie",
     "price": 699, "currency": "AED", "age_range": "0-3 years",
     "in_stock": True, "rating": 4.5, "review_count": 187,
     "tags": ["compact", "lightweight", "budget-friendly", "foldable"]},

    {"product_id": "P-003", "name": "UPPAbaby Vista V2 Twin Stroller", "name_ar": "عربة أوباباي فيستا V2 للتوأم",
     "description": "Expandable stroller for growing families, converts to twin configuration",
     "description_ar": "عربة قابلة للتوسع للعائلات المتنامية، تتحول إلى تهيئة التوأم",
     "category": "strollers", "category_ar": "عربات الأطفال", "brand": "UPPAbaby",
     "price": 3299, "currency": "AED", "age_range": "0-5 years",
     "in_stock": False, "rating": 4.9, "review_count": 412,
     "tags": ["twin", "premium", "expandable", "convertible"]},

    # Car Seats
    {"product_id": "P-004", "name": "Maxi-Cosi Pebble 360 Car Seat", "name_ar": "كرسي سيارة ماكسي-كوزي بيبل 360",
     "description": "360 degree rotating car seat with lie-flat position for newborns",
     "description_ar": "كرسي سيارة دوار 360 درجة مع وضع الاستلقاء للمواليد",
     "category": "car_seats", "category_ar": "مقاعد السيارة", "brand": "Maxi-Cosi",
     "price": 1499, "currency": "AED", "age_range": "0-18 months",
     "in_stock": True, "rating": 4.7, "review_count": 156,
     "tags": ["newborn", "rotating", "safety", "360", "rear-facing"]},

    {"product_id": "P-005", "name": "Britax Romer DUALFIX M i-Size", "name_ar": "كرسي سيارة بريتاكس رومر دوالفيكس M",
     "description": "Rear and forward-facing car seat with 360 degree swivel base",
     "description_ar": "مقعد سيارة للأمام والخلف مع قاعدة دوارة 360 درجة",
     "category": "car_seats", "category_ar": "مقاعد السيارة", "brand": "Britax Romer",
     "price": 1850, "currency": "AED", "age_range": "0-4 years",
     "in_stock": True, "rating": 4.6, "review_count": 98,
     "tags": ["convertible", "i-size", "safety", "rotating"]},

    # Feeding
    {"product_id": "P-006", "name": "Philips Avent Natural Baby Bottle Set", "name_ar": "طقم زجاجات رضاعة فيليبس أفنت الطبيعية",
     "description": "Anti-colic feeding bottles with natural latch nipple, set of 4",
     "description_ar": "زجاجات تغذية مضادة للمغص مع حلمة طبيعية، طقم من 4 قطع",
     "category": "feeding", "category_ar": "التغذية", "brand": "Philips Avent",
     "price": 129, "currency": "AED", "age_range": "0-12 months",
     "in_stock": True, "rating": 4.6, "review_count": 892,
     "tags": ["anti-colic", "breastfeeding", "newborn", "BPA-free", "bottle"]},

    {"product_id": "P-007", "name": "Medela Swing Maxi Double Breast Pump", "name_ar": "شفاط حليب ميديلا سوينج ماكسي المزدوج",
     "description": "Hospital-grade double electric breast pump for efficient expressing",
     "description_ar": "شفاط حليب كهربائي مزدوج بدرجة المستشفى للشفط الفعّال",
     "category": "feeding", "category_ar": "التغذية", "brand": "Medela",
     "price": 899, "currency": "AED", "age_range": "All ages",
     "in_stock": True, "rating": 4.8, "review_count": 341,
     "tags": ["breast pump", "electric", "double pump", "breastfeeding", "maternity"]},

    {"product_id": "P-008", "name": "BEABA Babycook Neo Baby Food Maker", "name_ar": "جهاز طهي طعام الأطفال بيبا بيبيكوك نيو",
     "description": "4-in-1 steamer and blender for healthy homemade baby food",
     "description_ar": "جهاز 4 في 1 للتبخير والخلط لطعام طفل صحي محلي الصنع",
     "category": "feeding", "category_ar": "التغذية", "brand": "BEABA",
     "price": 549, "currency": "AED", "age_range": "4+ months",
     "in_stock": True, "rating": 4.7, "review_count": 215,
     "tags": ["baby food", "blender", "steamer", "weaning", "organic"]},

    # Clothing
    {"product_id": "P-009", "name": "Mothercare Organic Cotton Bodysuit Pack", "name_ar": "طقم بودي سوت قطن عضوي ماذركير",
     "description": "Pack of 5 soft organic cotton bodysuits for newborns",
     "description_ar": "طقم من 5 بودي سوت من القطن العضوي الناعم للمواليد",
     "category": "clothing", "category_ar": "ملابس الأطفال", "brand": "Mothercare",
     "price": 89, "currency": "AED", "age_range": "0-3 months",
     "in_stock": True, "rating": 4.4, "review_count": 673,
     "tags": ["organic", "newborn", "cotton", "bodysuit", "essentials"]},

    # Nursery
    {"product_id": "P-010", "name": "SNOO Smart Sleeper Bassinet", "name_ar": "سرير SNOO الذكي للنوم",
     "description": "AI-powered responsive bassinet that mimics womb conditions for better sleep",
     "description_ar": "سرير استجابي مدعوم بالذكاء الاصطناعي يحاكي ظروف الرحم لنوم أفضل",
     "category": "nursery", "category_ar": "غرفة الطفل", "brand": "Happiest Baby",
     "price": 3500, "currency": "AED", "age_range": "0-6 months",
     "in_stock": True, "rating": 4.9, "review_count": 89,
     "tags": ["bassinet", "smart", "sleep", "newborn", "premium"]},

    {"product_id": "P-011", "name": "Chicco Next2Me Forever Co-Sleeper", "name_ar": "سرير مشاركة تشيكو نكست تو مي فور إيفر",
     "description": "Bedside crib that attaches securely to parent bed for safe co-sleeping",
     "description_ar": "سرير جانب السرير يتصل بأمان بسرير الوالدين للنوم المشترك الآمن",
     "category": "nursery", "category_ar": "غرفة الطفل", "brand": "Chicco",
     "price": 1299, "currency": "AED", "age_range": "0-36 months",
     "in_stock": True, "rating": 4.6, "review_count": 203,
     "tags": ["co-sleeper", "bedside", "crib", "safe sleep", "newborn"]},

    # Toys
    {"product_id": "P-012", "name": "LEGO DUPLO Classic Brick Box", "name_ar": "صندوق مكعبات ليغو دوبلو الكلاسيكية",
     "description": "Large colorful building blocks for toddlers, stimulates creativity",
     "description_ar": "مكعبات بناء كبيرة ملونة للأطفال الصغار، تحفز الإبداع",
     "category": "toys", "category_ar": "الألعاب", "brand": "LEGO",
     "price": 179, "currency": "AED", "age_range": "1.5-5 years",
     "in_stock": True, "rating": 4.8, "review_count": 567,
     "tags": ["building blocks", "educational", "toddler", "creative"]},

    # Health & Safety
    {"product_id": "P-013", "name": "Braun ThermoScan 7 Ear Thermometer", "name_ar": "ميزان حرارة الأذن براون ثيرموسكان 7",
     "description": "Professional-grade ear thermometer with Age Precision technology",
     "description_ar": "ميزان حرارة أذن بدرجة احترافية مع تقنية دقة العمر",
     "category": "health_safety", "category_ar": "الصحة والسلامة", "brand": "Braun",
     "price": 289, "currency": "AED", "age_range": "All ages",
     "in_stock": True, "rating": 4.7, "review_count": 1204,
     "tags": ["thermometer", "health", "temperature", "baby care", "medical"]},

    # Diapering
    {"product_id": "P-014", "name": "Pampers Premium Protection Diapers", "name_ar": "حفاضات بامبرز بريميوم للحماية",
     "description": "Ultra-soft diapers with 360 degree protection and wetness indicator, pack of 60",
     "description_ar": "حفاضات فائقة النعومة بحماية 360 درجة ومؤشر البلل، عبوة من 60 قطعة",
     "category": "diapering", "category_ar": "الحفاضات", "brand": "Pampers",
     "price": 89, "currency": "AED", "age_range": "0-3 months",
     "in_stock": True, "rating": 4.6, "review_count": 2341,
     "tags": ["diapers", "newborn", "sensitive skin", "wetness indicator", "soft"]},

    # Maternity
    {"product_id": "P-015", "name": "Seraphine Maternity Nursing Dress", "name_ar": "فستان الأمومة والرضاعة من سيرافين",
     "description": "Stylish wrap dress designed for pregnancy and breastfeeding",
     "description_ar": "فستان لف أنيق مصمم للحمل والرضاعة الطبيعية",
     "category": "maternity", "category_ar": "ملابس الأمومة", "brand": "Seraphine",
     "price": 349, "currency": "AED", "age_range": "Maternity",
     "in_stock": True, "rating": 4.4, "review_count": 178,
     "tags": ["maternity dress", "nursing", "breastfeeding", "stylish", "pregnancy"]},
]

ORDERS = [
    # MZ-1001 Sara — 4 orders
    {
        "order_id": "ORD-20250101-001", "customer_id": "MZ-1001",
        "items": [{"product_id": "P-001", "product_name": "Cybex Balios S Lux Stroller",
                   "product_name_ar": "عربة سايبكس باليوس S لوكس", "quantity": 1, "price": 1899}],
        "total_amount": 1899, "currency": "AED",
        "status": "delivered", "status_ar": "تم التوصيل",
        "placed_at": days_ago(90), "delivered_at": days_ago(84),
        "estimated_delivery": days_ago(85),
        "shipping_address": {"city": "Dubai", "country": "UAE", "area": "Jumeirah"},
        "tracking_number": "ARA001234567", "carrier": "Aramex",
        "payment_method": "Credit Card",
        "tracking_history": [
            {"status": "Order Placed", "status_ar": "تم تقديم الطلب", "location": "Dubai, UAE",
             "timestamp": days_ago(90), "description": "Your order has been placed"},
            {"status": "Processing", "status_ar": "قيد المعالجة", "location": "Dubai Warehouse",
             "timestamp": days_ago(89), "description": "Order is being processed"},
            {"status": "Shipped", "status_ar": "تم الشحن", "location": "Dubai Warehouse",
             "timestamp": days_ago(88), "description": "Package handed to carrier"},
            {"status": "Delivered", "status_ar": "تم التوصيل", "location": "Jumeirah, Dubai",
             "timestamp": days_ago(84), "description": "Package delivered successfully"},
        ]
    },
    {
        "order_id": "ORD-20250201-002", "customer_id": "MZ-1001",
        "items": [
            {"product_id": "P-006", "product_name": "Philips Avent Natural Baby Bottle Set",
             "product_name_ar": "طقم زجاجات رضاعة فيليبس أفنت", "quantity": 2, "price": 129},
            {"product_id": "P-009", "product_name": "Mothercare Organic Cotton Bodysuit Pack",
             "product_name_ar": "طقم بودي سوت قطن عضوي", "quantity": 1, "price": 89},
        ],
        "total_amount": 347, "currency": "AED",
        "status": "delivered", "status_ar": "تم التوصيل",
        "placed_at": days_ago(60), "delivered_at": days_ago(55),
        "estimated_delivery": days_ago(56),
        "shipping_address": {"city": "Dubai", "country": "UAE", "area": "Jumeirah"},
        "tracking_number": "ARA001234890", "carrier": "Aramex",
        "payment_method": "Cash on Delivery",
        "tracking_history": [
            {"status": "Order Placed", "status_ar": "تم تقديم الطلب", "location": "Dubai, UAE",
             "timestamp": days_ago(60), "description": "Your order has been placed"},
            {"status": "Delivered", "status_ar": "تم التوصيل", "location": "Jumeirah, Dubai",
             "timestamp": days_ago(55), "description": "Package delivered successfully"},
        ]
    },
    {
        "order_id": "ORD-20250301-003", "customer_id": "MZ-1001",
        "items": [{"product_id": "P-004", "product_name": "Maxi-Cosi Pebble 360 Car Seat",
                   "product_name_ar": "كرسي سيارة ماكسي-كوزي بيبل 360", "quantity": 1, "price": 1499}],
        "total_amount": 1499, "currency": "AED",
        "status": "in_transit", "status_ar": "في الطريق",
        "placed_at": days_ago(5), "delivered_at": None,
        "estimated_delivery": days_from_now(2),
        "shipping_address": {"city": "Dubai", "country": "UAE", "area": "Jumeirah"},
        "tracking_number": "ARA001235100", "carrier": "Aramex",
        "payment_method": "Credit Card",
        "tracking_history": [
            {"status": "Order Placed", "status_ar": "تم تقديم الطلب", "location": "Dubai, UAE",
             "timestamp": days_ago(5), "description": "Your order has been placed"},
            {"status": "Processing", "status_ar": "قيد المعالجة", "location": "Dubai Warehouse",
             "timestamp": days_ago(4), "description": "Order is being processed"},
            {"status": "Shipped", "status_ar": "تم الشحن", "location": "Dubai Warehouse",
             "timestamp": days_ago(3), "description": "Package handed to carrier"},
            {"status": "In Transit", "status_ar": "في الطريق", "location": "Abu Dhabi Sorting Facility",
             "timestamp": days_ago(1), "description": "Package is on its way to Dubai"},
        ]
    },
    {
        "order_id": "ORD-20250401-004", "customer_id": "MZ-1001",
        "items": [{"product_id": "P-014", "product_name": "Pampers Premium Protection Diapers",
                   "product_name_ar": "حفاضات بامبرز بريميوم", "quantity": 3, "price": 89}],
        "total_amount": 267, "currency": "AED",
        "status": "processing", "status_ar": "قيد المعالجة",
        "placed_at": days_ago(1), "delivered_at": None,
        "estimated_delivery": days_from_now(4),
        "shipping_address": {"city": "Dubai", "country": "UAE", "area": "Jumeirah"},
        "tracking_number": None, "carrier": "Aramex",
        "payment_method": "Apple Pay",
        "tracking_history": [
            {"status": "Order Placed", "status_ar": "تم تقديم الطلب", "location": "Dubai, UAE",
             "timestamp": days_ago(1), "description": "Your order has been placed"},
            {"status": "Processing", "status_ar": "قيد المعالجة", "location": "Dubai Warehouse",
             "timestamp": datetime.utcnow(), "description": "Order is being processed and packed"},
        ]
    },

    # MZ-1002 Fatima — 2 orders
    {
        "order_id": "ORD-20250115-005", "customer_id": "MZ-1002",
        "items": [{"product_id": "P-007", "product_name": "Medela Swing Maxi Double Breast Pump",
                   "product_name_ar": "شفاط حليب ميديلا سوينج ماكسي المزدوج", "quantity": 1, "price": 899}],
        "total_amount": 899, "currency": "AED",
        "status": "delivered", "status_ar": "تم التوصيل",
        "placed_at": days_ago(45), "delivered_at": days_ago(40),
        "estimated_delivery": days_ago(41),
        "shipping_address": {"city": "Abu Dhabi", "country": "UAE", "area": "Khalidiyah"},
        "tracking_number": "DHL001234567", "carrier": "DHL",
        "payment_method": "Credit Card",
        "tracking_history": [
            {"status": "Delivered", "status_ar": "تم التوصيل", "location": "Khalidiyah, Abu Dhabi",
             "timestamp": days_ago(40), "description": "Package delivered successfully"},
        ]
    },
    {
        "order_id": "ORD-20250410-006", "customer_id": "MZ-1002",
        "items": [{"product_id": "P-010", "product_name": "SNOO Smart Sleeper Bassinet",
                   "product_name_ar": "سرير SNOO الذكي", "quantity": 1, "price": 3500}],
        "total_amount": 3500, "currency": "AED",
        "status": "shipped", "status_ar": "تم الشحن",
        "placed_at": days_ago(3), "delivered_at": None,
        "estimated_delivery": days_from_now(3),
        "shipping_address": {"city": "Abu Dhabi", "country": "UAE", "area": "Khalidiyah"},
        "tracking_number": "DHL001238899", "carrier": "DHL",
        "payment_method": "Credit Card",
        "tracking_history": [
            {"status": "Order Placed", "status_ar": "تم تقديم الطلب", "location": "Abu Dhabi, UAE",
             "timestamp": days_ago(3), "description": "Your order has been placed"},
            {"status": "Shipped", "status_ar": "تم الشحن", "location": "Dubai Warehouse",
             "timestamp": days_ago(1), "description": "Package has been shipped"},
        ]
    },
]


async def seed():
    client = AsyncIOMotorClient(MONGO_URI)
    db = client.mumzworld

    try:
        # Clear existing data
        await db.customers.delete_many({})
        await db.orders.delete_many({})
        await db.products.delete_many({})
        print("🗑️  Cleared existing data")

        # Insert
        await db.customers.insert_many(CUSTOMERS)
        print(f"👥 Inserted {len(CUSTOMERS)} customers")

        await db.products.insert_many(PRODUCTS)
        print(f"📦 Inserted {len(PRODUCTS)} products")

        await db.orders.insert_many(ORDERS)
        print(f"🛒 Inserted {len(ORDERS)} orders")

        # Create text index on products
        await db.products.create_index(
            [("name", "text"), ("description", "text"),
             ("tags", "text"), ("brand", "text"), ("name_ar", "text")],
            name="product_text_index",
            default_language="none"
        )
        print("🔍 Created product text index")

        print("\n✅ Seed complete! Test customer IDs:")
        for c in CUSTOMERS:
            print(f"  {c['customer_id']} - {c['name']}")

    except Exception as e:
        print(f"❌ Seed error: {e}")
        raise
    finally:
        client.close()


if __name__ == "__main__":
    asyncio.run(seed())
