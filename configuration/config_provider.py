import configparser


global_config = configparser.ConfigParser()
global_config.sections()
global_config.read('test_config.ini')


class ConfigProvider:
    def __init__(self) -> None:
        """
        Конструктор класса ConfigProvider.
        """
        self.config = global_config

    def get(self, section: str, prop: str) -> str:
        """
        Возвращает строковое значение.
        :param section: str — Название секции.
        :param prop: str — Название ключа из секции.

        :return: str — Значение ключа из секции в строковом формате.
        """
        return self.config[section].get(prop)

    def getint(self, section: str, prop: str) -> int:
        """
        Возвращает целое число.
        :param section: str — Название секции.
        :param prop: str — Название ключа из секции.

        :return: int — Значение ключа из секции в целочисленном формате.
        """
        return self.config[section].getint(prop)
