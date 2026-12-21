import os
from api import fetch_countries_and_aeroplanes
from db_manager import DBManager

DB_PARAMS = {
    "dbname": os.getenv("DB_NAME", "sky_db"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "postgres"),
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432"),
}

COUNTRIES = ["Canada", "Switzerland", "Germany", "Japan"]


def main() -> None:
    db = DBManager(DB_PARAMS)
    db.create_tables()

    dataset = fetch_countries_and_aeroplanes(COUNTRIES)
    db.save_data(dataset)

    print("Страны и число самолётов:", db.get_countries_and_aeroplanes_count())
    print("Всего записей:", len(db.get_all_aeroplanes()))
    print("Средняя скорость (м/с):", db.get_avg_speed())
    print("Выше средней скорости:", len(db.get_aeroplanes_with_higher_speed()))
    print("Позывной содержит 'ACA':", db.get_aeroplanes_with_keyword("ACA"))


if __name__ == "__main__":
    main()
