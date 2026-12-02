
import json
from datetime import date, timedelta
from pathlib import Path


# Период истории продаж: 28 дней
START_DATE = date(2026, 10, 14)
END_DATE = date(2026, 11, 10)

# Настройки синтетических продаж.
# base_quantity — базовое количество проданных единиц в день.
PRODUCTS = [
    {
        "marketplace": "OZON",
        "sku": "SKU-105",
        "base_quantity": 8,
        "unit_price": 1500,
        "offset": 0,
    },
    {
        "marketplace": "OZON",
        "sku": "SKU-106",
        "base_quantity": 3,
        "unit_price": 4500,
        "offset": 1,
    },
    {
        "marketplace": "OZON",
        "sku": "SKU-107",
        "base_quantity": 5,
        "unit_price": 2300,
        "offset": 2,
    },
    {
        "marketplace": "WB",
        "sku": "SKU-105",
        "base_quantity": 10,
        "unit_price": 1550,
        "offset": 3,
    },
    {
        "marketplace": "WB",
        "sku": "SKU-106",
        "base_quantity": 4,
        "unit_price": 4500,
        "offset": 4,
    },
    {
        "marketplace": "WB",
        "sku": "SKU-108",
        "base_quantity": 6,
        "unit_price": 3200,
        "offset": 5,
    },
]

# Коэффициенты спроса по дням недели:
# Понедельник ... Воскресенье
WEEKDAY_FACTORS = [
    1.00,
    1.10,
    1.05,
    1.15,
    1.20,
    1.35,
    1.25,
]


def generate_sales_history():
    records = []
    current_date = START_DATE
    day_index = 0

    while current_date <= END_DATE:
        weekday_factor = WEEKDAY_FACTORS[current_date.weekday()]

        for product in PRODUCTS:
            # Небольшие повторяемые колебания спроса.
            cycle = ((day_index + product["offset"]) % 5 - 2) * 0.10

            quantity = round(
                product["base_quantity"]
                * weekday_factor
                * (1 + cycle)
            )

            records.append({
                "date": current_date.isoformat(),
                "marketplace": product["marketplace"],
                "sku": product["sku"],
                "quantity_sold": max(0, quantity),
                "unit_price": product["unit_price"],
            })

        current_date += timedelta(days=1)
        day_index += 1

    return records


def main():
    output_path = Path(__file__).with_name("sales_history.json")

    sales_history = generate_sales_history()

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(
            sales_history,
            file,
            ensure_ascii=False,
            indent=4
        )

    print("Sales history generated successfully!")
    print(f"Records: {len(sales_history)}")
    print(f"Products: {len(PRODUCTS)}")
    print(f"Period: {START_DATE} - {END_DATE}")
    print(f"File: {output_path}")


if __name__ == "__main__":
    main()
