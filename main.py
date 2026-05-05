import sqlite3
from datetime import datetime

import pandas as pd
import requests


DB_NAME = "crypto_prices.db"
CSV_FILE = "crypto_prices_export.csv"


def create_database():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS prices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            price_usd REAL NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def get_bitcoin_price():
    url = "https://api.coingecko.com/api/v3/simple/price"

    params = {
        "ids": "bitcoin",
        "vs_currencies": "usd"
    }

    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()

    data = response.json()
    return data["bitcoin"]["usd"]


def save_price_to_database(symbol, price):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
        INSERT INTO prices (symbol, price_usd, created_at)
        VALUES (?, ?, ?)
    """, (symbol, price, created_at))

    conn.commit()
    conn.close()

    print("Saved to database successfully")


def export_database_to_csv():
    conn = sqlite3.connect(DB_NAME)

    df = pd.read_sql_query("SELECT * FROM prices", conn)

    conn.close()

    df.to_csv(CSV_FILE, index=False, encoding="utf-8-sig")

    print(f"Exported to CSV: {CSV_FILE}")


def show_all_records():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM prices")
    rows = cursor.fetchall()

    conn.close()

    print("\nAll Records:")
    for row in rows:
        print(row)


def main():
    create_database()

    price = get_bitcoin_price()
    print(f"Current BTC price: ${price}")

    save_price_to_database("BTC", price)

    show_all_records()

    export_database_to_csv()


if __name__ == "__main__":
    main()