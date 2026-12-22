"""Database layer (SQLite) for Veloce Haus — Luxury Pre-Owned Automobiles."""

import os
import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "instance"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = Path(os.environ.get("DATABASE_PATH", DATA_DIR / "veloce_haus.db"))


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS cars (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT UNIQUE NOT NULL,
    brand TEXT NOT NULL,
    model TEXT NOT NULL,
    title TEXT NOT NULL,
    year INTEGER NOT NULL,
    price_inr INTEGER NOT NULL,
    odometer_km INTEGER NOT NULL,
    fuel_type TEXT NOT NULL,
    transmission TEXT NOT NULL,
    body_type TEXT NOT NULL,
    ownership TEXT NOT NULL,
    registration TEXT NOT NULL,
    color TEXT NOT NULL,
    location TEXT NOT NULL DEFAULT 'Edappally, Kochi',
    engine TEXT NOT NULL,
    horsepower TEXT NOT NULL,
    inspection_score INTEGER NOT NULL DEFAULT 194,
    featured INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'Available',
    image_url TEXT NOT NULL,
    description TEXT NOT NULL,
    highlights TEXT NOT NULL,
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS test_drives (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    car_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    phone TEXT NOT NULL,
    preferred_date TEXT NOT NULL,
    preferred_time TEXT NOT NULL,
    message TEXT DEFAULT '',
    status TEXT NOT NULL DEFAULT 'Pending',
    created_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (car_id) REFERENCES cars (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS reservations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    car_id INTEGER NOT NULL,
    buyer_name TEXT NOT NULL,
    email TEXT NOT NULL,
    phone TEXT NOT NULL,
    purchase_mode TEXT NOT NULL,
    token_amount_inr INTEGER NOT NULL DEFAULT 100000,
    notes TEXT DEFAULT '',
    status TEXT NOT NULL DEFAULT 'Requested',
    created_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (car_id) REFERENCES cars (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS sell_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_name TEXT NOT NULL,
    email TEXT NOT NULL,
    phone TEXT NOT NULL,
    reg_number TEXT NOT NULL,
    brand_model TEXT NOT NULL,
    year INTEGER NOT NULL,
    odometer_km INTEGER NOT NULL,
    expected_price_inr INTEGER NOT NULL,
    condition TEXT NOT NULL,
    city TEXT NOT NULL DEFAULT 'Kochi',
    status TEXT NOT NULL DEFAULT 'New',
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS admin_users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    created_at TEXT DEFAULT (datetime('now'))
);
"""


SEED_CARS = [
    {
        "slug": "porsche-911-carrera-4s-991",
        "brand": "Porsche",
        "model": "911 Carrera 4S",
        "title": "Porsche 911 Carrera 4S (991)",
        "year": 2021,
        "price_inr": 19900000,
        "odometer_km": 14200,
        "fuel_type": "Petrol",
        "transmission": "PDK Automatic",
        "body_type": "Coupe",
        "ownership": "1st Owner",
        "registration": "KL-07",
        "color": "Racing Silver",
        "location": "Edappally, Kochi",
        "engine": "3.8L Flat-Six",
        "horsepower": "400 hp",
        "inspection_score": 198,
        "featured": 1,
        "status": "Available",
        "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/c/c6/2013_Porsche_911_Carrera_4S_%28991%29_%289626546987%29.jpg/1280px-2013_Porsche_911_Carrera_4S_%28991%29_%289626546987%29.jpg",
        "description": "Collector-grade all-wheel-drive Porsche 911 Carrera 4S maintained exclusively at authorised Porsche Centres with complete documented service records and Sport Chrono package.",
        "highlights": "Sport Chrono Package|PASM Active Suspension|BOSE Surround Audio|Complete Authorised History|Ceramic Paint Shield",
    },
    {
        "slug": "range-rover-autobiography-loire-blue",
        "brand": "Land Rover",
        "model": "Range Rover Autobiography",
        "title": "Range Rover Autobiography LWB",
        "year": 2022,
        "price_inr": 26000000,
        "odometer_km": 19500,
        "fuel_type": "Diesel",
        "transmission": "8-Speed Automatic",
        "body_type": "SUV",
        "ownership": "1st Owner",
        "registration": "KL-07",
        "color": "Loire Blue",
        "location": "Edappally, Kochi",
        "engine": "3.0L Inline-6",
        "horsepower": "346 hp",
        "inspection_score": 197,
        "featured": 1,
        "status": "Available",
        "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/9/93/2016_Range_Rover_Autobiography_in_Loire_Blue%2C_front_left.jpg/1280px-2016_Range_Rover_Autobiography_in_Loire_Blue%2C_front_left.jpg",
        "description": "Commanding Loire Blue Range Rover Autobiography with semi-aniline executive seating, panoramic sliding roof, Meridian Signature sound system, and verified non-accidental history.",
        "highlights": "Executive Rear Seating|Meridian Signature Audio|Air Suspension Pro|Panoramic Glass Roof|360° Terrain Camera",
    },
    {
        "slug": "audi-s-e-tron-gt-quattro",
        "brand": "Audi",
        "model": "S e-tron GT",
        "title": "Audi S e-tron GT quattro",
        "year": 2024,
        "price_inr": 17200000,
        "odometer_km": 6800,
        "fuel_type": "Electric",
        "transmission": "Single-Speed AWD",
        "body_type": "Sedan",
        "ownership": "1st Owner",
        "registration": "KL-01",
        "color": "Kemora Grey",
        "location": "Vyttila, Kochi",
        "engine": "Dual-Motor EV",
        "horsepower": "670 hp",
        "inspection_score": 199,
        "featured": 1,
        "status": "Available",
        "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/8/89/2024_Audi_S_e-tron_GT_DSC_2915.jpg/1280px-2024_Audi_S_e-tron_GT_DSC_2915.jpg",
        "description": "Flagship electric grand tourer with razor-sharp quattro dynamics, ultra-rapid DC charging, and under 7,000 km on the clock. Factory battery warranty valid through 2032.",
        "highlights": "800V Rapid Charging|Matrix LED Laser Lights|Adaptive Air Suspension|Carbon Interior Inlays|Factory EV Warranty",
    },
    {
        "slug": "bmw-ix-xdrive50-m-sport",
        "brand": "BMW",
        "model": "iX xDrive50",
        "title": "BMW iX xDrive50 M Sport",
        "year": 2023,
        "price_inr": 13950000,
        "odometer_km": 11400,
        "fuel_type": "Electric",
        "transmission": "Automatic AWD",
        "body_type": "SUV",
        "ownership": "1st Owner",
        "registration": "KL-07",
        "color": "Black Sapphire",
        "location": "Edappally, Kochi",
        "engine": "Dual-Motor EV",
        "horsepower": "523 hp",
        "inspection_score": 196,
        "featured": 1,
        "status": "Available",
        "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/3/33/BMW_I20_iX_xDrive50_Sport_Black_Sapphire_Metallic_%2824%29.jpg/1280px-BMW_I20_iX_xDrive50_Sport_Black_Sapphire_Metallic_%2824%29.jpg",
        "description": "Whisper-quiet flagship electric SUV finished in Black Sapphire Metallic with Bowers & Wilkins Diamond audio, Sky Lounge electrochromic glass roof, and rear-axle steering.",
        "highlights": "Sky Lounge Glass Roof|Bowers & Wilkins 4D Audio|Rear-Axle Steering|580+ km Real Range|Soft-Close Doors",
    },
    {
        "slug": "mercedes-benz-e300e-w214",
        "brand": "Mercedes-Benz",
        "model": "E-Class E300e",
        "title": "Mercedes-Benz E-Class E300e",
        "year": 2024,
        "price_inr": 8250000,
        "odometer_km": 8900,
        "fuel_type": "Hybrid",
        "transmission": "9G-TRONIC Auto",
        "body_type": "Sedan",
        "ownership": "1st Owner",
        "registration": "KL-07",
        "color": "High-Tech Silver",
        "location": "Edappally, Kochi",
        "engine": "2.0L Turbo PHEV",
        "horsepower": "312 hp",
        "inspection_score": 195,
        "featured": 1,
        "status": "Available",
        "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/0/08/Mercedes-Benz_W214_1X7A0885.jpg/1280px-Mercedes-Benz_W214_1X7A0885.jpg",
        "description": "Next-generation W214 E-Class plug-in hybrid pairing effortless electric city driving with long-distance executive touring comfort and MBUX Superscreen cabin tech.",
        "highlights": "MBUX Superscreen|Burmester 4D Surround|Active Ambient Lighting|Digital Light Headlamps|Rear Chauffeur Pack",
    },
    {
        "slug": "tesla-model-3-long-range",
        "brand": "Tesla",
        "model": "Model 3 Long Range",
        "title": "Tesla Model 3 Long Range AWD",
        "year": 2024,
        "price_inr": 5990000,
        "odometer_km": 5200,
        "fuel_type": "Electric",
        "transmission": "Single-Speed AWD",
        "body_type": "Sedan",
        "ownership": "1st Owner",
        "registration": "KA-03",
        "color": "Stealth Grey",
        "location": "Vyttila, Kochi",
        "engine": "Dual-Motor EV",
        "horsepower": "498 hp",
        "inspection_score": 194,
        "featured": 1,
        "status": "Available",
        "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/9/97/Tesla_Model_3%2C_EMS_2024%2C_Essen_%28P1032260%29.jpg/1280px-Tesla_Model_3%2C_EMS_2024%2C_Essen_%28P1032260%29.jpg",
        "description": "Updated Highland generation dual-motor electric saloon featuring acoustic glass, ventilated seats, rear passenger display, and crisp minimalist luxury.",
        "highlights": "Highland Facelift|Ventilated Front Seats|Rear 8-inch Display|Acoustic Glass Cabin|629 km WLTP Range",
    },
    {
        "slug": "volkswagen-golf-gti-mk8",
        "brand": "Volkswagen",
        "model": "Golf GTI",
        "title": "Volkswagen Golf GTI Mk8",
        "year": 2023,
        "price_inr": 5290000,
        "odometer_km": 12700,
        "fuel_type": "Petrol",
        "transmission": "7-Speed DSG",
        "body_type": "Hatchback",
        "ownership": "1st Owner",
        "registration": "KL-07",
        "color": "Kings Red",
        "location": "Edappally, Kochi",
        "engine": "2.0L TSI Turbo",
        "horsepower": "265 hp",
        "inspection_score": 193,
        "featured": 0,
        "status": "Reserved",
        "image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/3/3d/VW_Golf_GTI%2C_BAS_24%2C_Brussels_%28P1170273-RR%29.jpg/1280px-VW_Golf_GTI%2C_BAS_24%2C_Brussels_%28P1170273-RR%29.jpg",
        "description": "Enthusiast-owned hot hatchback with adaptive DCC chassis control, signature tartan sport seats, IQ.Light matrix LEDs, and immaculate service documentation.",
        "highlights": "Adaptive DCC Chassis|IQ.Light Matrix LEDs|Harman Kardon Audio|Electronic Diff Lock|Full VW Service History",
    },
]


def init_db():
    conn = get_db()
    conn.executescript(SCHEMA_SQL)

    # Seed vehicles only when table is empty
    car_count = conn.execute("SELECT COUNT(*) FROM cars").fetchone()[0]
    if car_count == 0:
        conn.executemany(
            """
            INSERT INTO cars (
                slug, brand, model, title, year, price_inr, odometer_km,
                fuel_type, transmission, body_type, ownership, registration,
                color, location, engine, horsepower, inspection_score,
                featured, status, image_url, description, highlights
            ) VALUES (
                :slug, :brand, :model, :title, :year, :price_inr, :odometer_km,
                :fuel_type, :transmission, :body_type, :ownership, :registration,
                :color, :location, :engine, :horsepower, :inspection_score,
                :featured, :status, :image_url, :description, :highlights
            )
            """,
            SEED_CARS,
        )

    # Seed default admin user (override with ADMIN_USERNAME / ADMIN_PASSWORD env vars)
    admin_user = os.environ.get("ADMIN_USERNAME", "admin")
    admin_pass = os.environ.get("ADMIN_PASSWORD", "veloce2026")
    exists = conn.execute("SELECT id FROM admin_users WHERE username = ?", (admin_user,)).fetchone()
    if not exists:
        conn.execute(
            "INSERT INTO admin_users (username, password_hash) VALUES (?, ?)",
            (admin_user, generate_password_hash(admin_pass)),
        )

    conn.commit()
    conn.close()
