import re
from pathlib import Path


# Все файлы находятся в папке с программой.
FOLDER = Path(__file__).resolve().parent
PRIORITY = {"MAX": 0, "MIDDLE": 1, "LOW": 2}
PHONE_PATTERN = r"\+[0-9]-[0-9]{3}-[0-9]{3}-[0-9]{2}-[0-9]{2}"


def count_products(products):
    """Подсчёт количества каждого продукта."""
    counts = {}
    for product in products.split(", "):
        counts[product] = counts.get(product, 0) + 1

    result = []
    for product, count in counts.items():
        if count > 1:
            result.append(f"{product} x{count}")
        else:
            result.append(product)
    return ", ".join(result)


def country_key(country):
    """Россия первая, остальные страны по алфавиту."""
    country = country.casefold()
    if country in ("россия", "российская федерация"):
        return (0, "")
    return (1, country)


def main():
    valid_orders = []
    errors = []
    invalid_count = 0

    with (FOLDER / "orders.txt").open("r", encoding="utf-8-sig") as file:
        for line in file:
            if not line.strip():
                continue

            number, products, name, address, phone, priority = line.rstrip("\r\n").split(";")
            address_parts = [part.strip() for part in address.split(".")]
            has_error = False

            # Ошибка 2: номер телефона отсутствует или не соответствует шаблону.
            if not re.fullmatch(PHONE_PATTERN, phone):
                errors.append(f"{number};2;{phone if phone.strip() else 'no data'}")
                has_error = True

            # Ошибка 1: адрес должен содержать четыре непустые части.
            if len(address_parts) != 4 or not all(address_parts):
                errors.append(f"{number};1;{address if address.strip() else 'no data'}")
                has_error = True

            if has_error:
                invalid_count += 1
                continue

            country = address_parts[0]
            short_address = ". ".join(address_parts[1:])
            products = count_products(products)
            result = ";".join([number, products, name, short_address, phone, priority])
            valid_orders.append((country, priority, result))

    # Сначала по стране, затем по приоритету внутри страны.
    valid_orders.sort(key=lambda order: (country_key(order[0]), PRIORITY[order[1]]))

    with (FOLDER / "order_country.txt").open("w", encoding="utf-8") as file:
        for country, priority, result in valid_orders:
            file.write(result + "\n")

    with (FOLDER / "non_valid_orders.txt").open("w", encoding="utf-8") as file:
        for error in errors:
            file.write(error + "\n")

    print(f"Всего заказов: {len(valid_orders) + invalid_count}")
    print(f"Корректных заказов: {len(valid_orders)}")
    print(f"Некорректных заказов: {invalid_count}")
    print(f"Найдено ошибок: {len(errors)}")
    print("Файлы order_country.txt и non_valid_orders.txt созданы.")


if __name__ == "__main__":
    main()
