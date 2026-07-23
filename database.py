import os
from datetime import datetime
from config import PRICE_PER_MILLION_TOKEN

DATA_FILE = "data/token_history.txt"


def load_history():

    if os.path.exists(DATA_FILE):

        with open(
            DATA_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            return file.readlines()

    return []



def save_record(token):

    now = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    with open(
        DATA_FILE,
        "a",
        encoding="utf-8"
    ) as file:

        file.write(
            f"{now},{token}\n"
        )



def get_stats():

    history = load_history()

    total = 0
    count = 0


    for item in history:

        data = item.strip().split(",")

        if len(data) == 2:

            total += int(data[1])

            count += 1


    cost = (
        total / 1000000
    ) * PRICE_PER_MILLION_TOKEN


    return total, count, cost