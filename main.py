import click
from rostender_parser import RostenderParser
from csv_storage import CSVStorage


@click.command()
@click.option(
    "--max",
    "-m",
    "max_count",
    default=100,
    type=int,
    help="Максимальное количество тендеров для парсинга",
)
@click.option(
    "--output", "-o", default="tenders.csv", type=str, help="Путь к файлу для сохранения данных"
)

def main(max_count: int = 100, output: str = "tenders.csv"):
    """
    Парсинг тендеров с сайта и сохранение в файл
    Примеры использования:
    python main.py --max 10 --output tenders.csv
    """

    print("Запуск парсинга тендеров...")
    print(f" Максимум тендеров: {max_count}")
    print(f" Файл вывода: {output}")
    print("-" * 50)

    try:
        print("Начинаем парсинг...")
        tenders = RostenderParser().parse_tenders(max_count)
        if not tenders:
            print("Не удалось найти тендеры")
            return
        print(f"Найдено {len(tenders)} тендеров")

        storage = CSVStorage(output)
        print("Сохраняем данные...")
        storage.save_tenders(tenders)

        print("Парсинг завершен успешно!")

    except KeyboardInterrupt:
        print("\nПарсинг прерван пользователем")
    except Exception as e:
        print(f"Ошибка при парсинге: {e}")
        raise


if __name__ == "__main__":
    main()
