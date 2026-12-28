import json
from configuration.paths import TEST_DATA_PATH


my_file = open(TEST_DATA_PATH)
global_data = json.load(my_file)


class DataProvider:
    def __init__(self) -> None:
        """
        Конструктор класса DataProvider.
        """
        self.data = global_data

    def get(self, prop: str) -> str:
        """
        Возвращает строковое значение.
        :param prop: str — Ключ JSON-файла.

        :return: str — Значение в строковом формате.
        """
        return self.data.get(prop)

    def getint(self, prop: str) -> int:
        """
        Возвращает целое число.
        :param prop: str — Ключ JSON-файла.

        :return: str — Значение в целочисленном формате.
        """
        val = self.data.get(prop)
        return int(val)
