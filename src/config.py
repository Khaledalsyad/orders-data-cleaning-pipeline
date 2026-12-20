# Columns the source file must contain.
EXPECTED_COLUMNS = [
    'order_id',
    'customer_name',
    'email',
    'city',
    'category',
    'product',
    'quantity',
    'unit_price',
    'order_date',
    'status',
]

# Columns that must never be empty after cleaning.
# (email, city and quantity may be empty by decision.)
REQUIRED_COLUMNS = [
    'order_id',
    'customer_name',
    'category',
    'product',
    'unit_price',
    'order_date',
    'status',
]

ALLOWED_CITIES = {'Cairo', 'Giza', 'Alexandria', 'Mansoura', 'Tanta', 'Assiut'}
ALLOWED_STATUSES = {'Pending', 'Shipped', 'Delivered', 'Cancelled'}
ALLOWED_CATEGORIES = {'Kitchen', 'Decor', 'Bathroom', 'Bedding', 'Lighting'}

# Known typos and their correct value.
CATEGORY_CORRECTIONS = {'Kitchn': 'Kitchen'}

# Business rule: an order needs at least this quantity.
MIN_QUANTITY = 1

# Valid order date range.
DATE_MIN = '2026-01-01'
DATE_MAX = '2026-12-31'

# Every date format found in the raw file (all are day first).
DATE_FORMATS = ['%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y', '%b %d, %Y']