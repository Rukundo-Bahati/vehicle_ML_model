import csv
import random
from faker import Faker
from random import randint, choice

fake = Faker("en_US")
Faker.seed(42)

FILENAME = "vehicles_ml_dataset.csv"
NUM_ENTRIES = 100000

CURRENT_YEAR = 2025

BODY_TYPES = ["Sedan","SUV","Truck","Coupe","Hatchback","Van"]
ENGINE_TYPES = ["petrol","diesel","electric","hybrid"]
TRANSMISSIONS = ["manual","automatic"]
FUEL_TYPES = ["gasoline","diesel","electric","hybrid"]

VEHICLE_STATUS = ["active","inactive"]

# Base manufacturer prices
MANUFACTURER_BASE_PRICE = {
    "Toyota":20000,
    "Ford":22000,
    "BMW":40000,
    "Mercedes-Benz":45000,
    "Honda":21000,
    "Nissan":20000,
    "Volkswagen":25000,
    "Audi":38000,
    "Hyundai":19000,
    "Kia":18000
}

MANUFACTURERS = list(MANUFACTURER_BASE_PRICE.keys())

BODY_TYPE_PRICE_FACTOR = {
    "Sedan":1.0,
    "SUV":1.2,
    "Truck":1.3,
    "Coupe":1.15,
    "Hatchback":0.9,
    "Van":1.1
}

ENGINE_PRICE_FACTOR = {
    "petrol":1.0,
    "diesel":1.05,
    "electric":1.4,
    "hybrid":1.25
}

# Province -> District
RWANDA_MAP = {
    "Kigali City": ["Gasabo","Kicukiro","Nyarugenge"],
    "Northern Province": ["Burera","Gakenke","Gicumbi","Musanze","Rulindo"],
    "Southern Province": ["Gisagara","Huye","Kamonyi","Muhanga","Nyamagabe","Nyanza","Nyaruguru","Ruhango"],
    "Eastern Province": ["Bugesera","Gatsibo","Kayonza","Kirehe","Ngoma","Nyagatare","Rwamagana"],
    "Western Province": ["Karongi","Ngororero","Nyabihu","Nyamasheke","Rubavu","Rusizi","Rutsiro"]
}

headers = [
    "manufacturer","year","color","body_type","engine_type",
    "transmission","fuel_type","seating_capacity","kilometers_driven",
    "vehicle_condition","wholesale_price","selling_price",
    "client_name","client_age","client_gender",
    "province","district","income_level",
    "client_profession","estimated_income",
    "client_retail_date","season"
]

print("Generating ML optimized dataset...")

with open(FILENAME,'w',newline='',encoding='utf-8') as file:

    writer = csv.DictWriter(file,fieldnames=headers)
    writer.writeheader()

    for _ in range(NUM_ENTRIES):

        province = choice(list(RWANDA_MAP.keys()))
        district = choice(RWANDA_MAP[province])

        manufacturer = choice(MANUFACTURERS)
        body_type = choice(BODY_TYPES)
        engine = choice(ENGINE_TYPES)

        year = randint(2005,2025)

        vehicle_age = CURRENT_YEAR - year

        # Kilometers depend on vehicle age
        km = vehicle_age * random.uniform(8000,20000)

        # Base price
        base_price = MANUFACTURER_BASE_PRICE[manufacturer]

        # Apply body and engine factors
        price = base_price * BODY_TYPE_PRICE_FACTOR[body_type] * ENGINE_PRICE_FACTOR[engine]

        # Depreciation
        depreciation = vehicle_age * 0.05

        price_after_age = price * (1 - depreciation)

        # KM depreciation
        km_penalty = km * 0.02

        selling_price = price_after_age - km_penalty

        selling_price = max(8000, round(selling_price))

        wholesale_price = selling_price * random.uniform(0.75,0.9)

        # Income correlated with price
        estimated_income = int(selling_price * random.uniform(0.1,0.25))

        if estimated_income > 4000:
            income_level = "high"
        elif estimated_income > 1500:
            income_level = "medium"
        else:
            income_level = "low"

        retail_date = fake.date_between(start_date="-5y",end_date="today")

        month = retail_date.month

        if month in [6,7,8]:
            season = "tourism_peak"
        elif month in [11,12]:
            season = "holiday_sales"
        else:
            season = "normal"

        writer.writerow({

            "manufacturer": manufacturer,
            "year": year,
            "color": fake.color_name(),
            "body_type": body_type,
            "engine_type": engine,
            "transmission": choice(TRANSMISSIONS),
            "fuel_type": choice(FUEL_TYPES),
            "seating_capacity": randint(2,8),
            "kilometers_driven": round(km,2),
            "vehicle_condition": choice(VEHICLE_STATUS),
            "wholesale_price": round(wholesale_price),
            "selling_price": selling_price,
            "client_name": fake.name(),
            "client_age": randint(20,70),
            "client_gender": fake.random_element(("Male","Female")),
            "province": province,
            "district": district,
            "income_level": income_level,
            "client_profession": fake.job(),
            "estimated_income": estimated_income,
            "client_retail_date": retail_date,
            "season": season
        })

print("Dataset generated successfully:",FILENAME)