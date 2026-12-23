import allure
from selenium.common import TimeoutException
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait

from pages.base_page import BasePage


class ManagePage(BasePage):
    """
    Класс ManagePage содержит методы для работы со страницей управления
    сообществом от администратора группы.
    Наследует все методы класса BasePage.
    """
    # Локаторы записаны для разных интерфейсов: 'старый, новый' или
    # 'старый | новый (с разными размерами экрана: широкий | узкий)'
    RIGHT_COLUMN = (By.CSS_SELECTOR, '#narrow_column, div[role="main"]+div')
    SECTIONS_MENU = (By.CSS_SELECTOR, '#ui_rmenu_sections, #sections')
    actual_type_old = '//*[@class="idd_selected_value"]'
    actual_type_parent = ('//*[@role="main"]'
                          '//div[.//*[contains(., "Тип сообщества")]]')
    CLICK_ACTUAL_TYPE = (
        By.XPATH, f'{actual_type_old} | {actual_type_parent}/div[2]')
    GET_ACTUAL_TYPE = (By.XPATH, f'{actual_type_old} | '
                                 f'{actual_type_parent}//input |'
                                 f'{actual_type_parent}//div[./select]'
                                 '/div/span[normalize-space(text())]')
    COMMUNITY_TYPES = (By.XPATH,
                       '//*[@class="idd_item_name"] | '
                       '//*[@role="option"]//div[contains(text(), "ое")] | '
                       f'{actual_type_parent}//option[contains(., "ое")]')
    SAVE_MAIN_INFO = (
        By.XPATH, '//div[@class="page_block"]'
                  '[.//*[contains(text(), "Основная информация")]]//button | '
                  '//*[@type="submit"][.//*[contains(text(), "Сохранить")]]')
    MESSAGE_TEXT = (By.CSS_SELECTOR, '.msg_text, .notifier_snackbar_text')

    @allure.step("Нажать на кнопку 'Управление'")
    def click_manage_button(self) -> None:
        """
        Нажимает на кнопку "Управление" в правой части сообщества.
        """
        self.wait.until(EC.element_to_be_clickable(
            (By.ID, "manage_menu_manage"))).click()
        self.wait.until(EC.visibility_of_element_located(self.RIGHT_COLUMN))

    @allure.step("Получить текст активного элемента меню управления "
                 "после нажатия")
    def get_text_active_manage_menu(self) -> str:
        """
        Возвращает текст активного элемента меню управления после нажатия на
        элемент.

        :return: str — Текст активного элемента меню управления.
        """
        elems = self.wait.until(EC.visibility_of_all_elements_located(
            (By.CSS_SELECTOR, '[aria-current="page"]')))
        if elems:
            return elems[0].text
        else:
            elem = self.wait.until(EC.visibility_of_element_located(
                (By.CSS_SELECTOR, '[data-sublist-id]:not(.unshown)')))
            actual_tab_name = elem.get_attribute('data-sublist-id')

            tab_selector = f'#ui_rmenu_{actual_tab_name} .ui_rmenu_label-text'
            actual_tab = self.driver.find_element(
                By.CSS_SELECTOR, tab_selector)
            return actual_tab.text

    @allure.step("Нажать на кнопку 'Разделы'")
    def click_sections_in_manage(self) -> None:
        """
        Нажимает на кнопку "Разделы" в настройках сообщества.
        """
        self.wait.until(EC.element_to_be_clickable(self.SECTIONS_MENU)).click()
        self.wait.until(EC.visibility_of_element_located(
            (By.CSS_SELECTOR, '[title="Разделы"]')))

    @allure.step("Нажать на раздел {section}")
    def click_section(self, section: str) -> str:
        """
        Нажимает на один из переключателей и возвращает его статус
        (True - включен или False - выключен).

        :param section: str — Название раздела, который нужно переключить.

        :return: str —
            Значение измененного раздела ("true" - включен или
            "false" - выключен).
        """
        parent_selector = ('//*[@role="listitem"]'
                           f'[.//*[contains(text(), "{section}")]]')
        selector = (By.XPATH, f'{parent_selector}//label')
        elem = self.wait.until(EC.element_to_be_clickable(selector))
        elem.click()
        input_switch = self.wait.until(EC.presence_of_element_located(
            (By.XPATH, f'{parent_selector}//*[@role="switch"]')
        ))
        return input_switch.get_attribute("aria-checked")

    @allure.step("Получить список выбранных разделов в Настройках без "
                 "Контактов")
    def get_checked_sections_list(self) -> list[str]:
        """
        Возвращает список выбранных разделов в настройках (без Конактов, так
        как они отображаются в другой секции).

        :return: list[str] —
            Список выбранных разделов (без Конактов).
        """
        checked_sections = []
        selector = '[role="listitem"]:has([aria-checked="true"])'
        list_of_sections = self.wait.until(
            EC.visibility_of_all_elements_located((By.CSS_SELECTOR, selector)))

        for section in list_of_sections:
            section_text = section.find_element(
                By.CLASS_NAME, 'vkuiTypography__normalize').text.strip()
            if section_text != 'Контакты':
                checked_sections.append(section_text)
        return checked_sections

    @allure.step("Вернуться на главную страницу сообщества")
    def back_to_main_page(self, short_name: str) -> None:
        """
        Нажимает на кнопку "вернуться к странице" в настройках сообщества.

        :param short_name: str — Короткое имя сообщества.
        """
        self.wait.until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, f'#page_body [href="/{short_name}"]')
        )).click()
        self.wait.until(EC.visibility_of_element_located((By.ID, 'group')))

    @allure.step("Получить список разделов на главной странице сообщества")
    def get_sections_list(self) -> list[str]:
        """
        Возвращает список разделов, отображаемых на главной странице
        сообщества (не более 8 разделов).

        :return: list[str] — Список разделов на главной странице сообщества.
        """
        main_page_sections = []
        selector = ('//section[.//*[contains(., "Разделы")]]//a[@href] | '
                    '//section[.//*[contains(., "Разделы")]]//div'
                    '//*[@role="button"]')
        list_of_sections = self.wait.until(
            EC.visibility_of_all_elements_located((By.XPATH, selector)))
        for section in list_of_sections:
            main_page_sections.append(section.text)
        return main_page_sections

    @allure.step("Нажать на кнопку 'Разделы' на главной странице сообщества")
    def click_sections_in_main_page(self) -> None:
        """
        Нажимает на кнопку "Разделы" на главной странице сообщества для
        просмотра всех выбранных разделов.
        """
        section = self.wait.until(EC.visibility_of_element_located(
            (By.XPATH, '//section[contains(., "Разделы")]')))
        selector = '[role="button"] > span:not([aria-hidden])'
        section.find_element(By.CSS_SELECTOR, selector).click()

    @allure.step("Получить текст модального окна")
    def get_label_additional_info(self) -> str:
        """
        Возвращает название заголовка открытого модального окна после нажатия
        на "Разделы" на главной странице сообщества.

        :return: str — Название заголовка открытого модального окна.
        """
        elem = self.wait.until(EC.visibility_of_element_located(
            (By.CSS_SELECTOR, '[role="dialog"][aria-label]')
        ))
        return elem.get_attribute('aria-label')

    @allure.step("Кликнуть на кнопку для просмотра всех разделов")
    def watch_all_sections(self, sections_list: list[str]) -> None:
        """
        Наводит на разделы и нажимает на кнопку ">" для просмотра всех разделов
        сообщества. Действия выполняются, если после вызова метода
        get_checked_sections_list() вернулся список с количеством элементов
        больше 6.

        :param sections_list: list[str] —
            Список выбранных разделов, полученный после вызова метода
            get_checked_sections_list().
        """
        if len(sections_list) > 7:
            parent = '[role="dialog"]'
            scroller = self.wait.until(EC.presence_of_element_located(
                (By.CSS_SELECTOR, f'{parent} .vkuiHorizontalScroll__host')))
            ActionChains(self.driver).move_to_element(scroller).perform()

            self.wait.until(EC.element_to_be_clickable(
                (By.CSS_SELECTOR, f'{parent} button'))).click()

    @allure.step("Получить список разделов в подробной информации")
    def get_sections_in_add_info(self) -> list[str]:
        """
        Возвращает список разделов, отображаемых в подробной информации
        сообщества.

        :return: list[str] — Список разделов в подробной информации сообщества.
        """
        add_info_sections = []
        selector = '[role="dialog"] .vkuiHorizontalScroll__inWrapper'
        parent_elem = self.wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, selector)))
        list_of_sections = parent_elem.find_elements(
            By.CSS_SELECTOR, ':is(a, [role="button"])')
        for section in list_of_sections:
            add_info_sections.append(section.text)
        return add_info_sections

    @allure.step("Закрыть модальное окно")
    def close_modal_window(self) -> None:
        """
        Закрывает модальное окно нажатием на кнопку "Закрыть".
        """
        selector = '//*[@role="button"][.//span[text()="Закрыть"]]'
        self.wait.until(
            EC.element_to_be_clickable((By.XPATH, selector))).click()
        self.wait.until(EC.visibility_of_element_located((By.ID, 'group')))

    @allure.step("Нажать на актуальный тип сообщества")
    def click_actual_type_of_community(self) -> list[str]:
        """
        Нажимает на актуальный тип сообщества и возвращает список с названиями
        типов сообщества.

        :return: list[str] — Список с названиями типов сообщества.
        """
        self.wait.until(EC.element_to_be_clickable(
            self.CLICK_ACTUAL_TYPE)).click()
        elems = self.wait.until(EC.presence_of_all_elements_located(
            self.COMMUNITY_TYPES))

        labels = [elem.get_attribute('label') for elem in elems]
        non_empty_labels = [label for label in labels if label is not None]

        types_of_groups = (non_empty_labels or
                           [elem.text or '' for elem in elems])

        return types_of_groups

    @allure.step("Выбрать тип сообщества {community_type}")
    def select_community_type(self, community_type: str) -> None:
        """
        Нажимает на кнопку типа сообщества, который нужно выбрать.

        :param community_type: str —
            Название типа сообщества, который нужно выбрать.
        """
        try:
            # Если отображен новый интерфейс на широком экране
            new_selector = (
                f'//*[@label="{community_type}"]'
                f'//div[text()="{community_type}"]')
            WebDriverWait(self.driver, 3).until(
                EC.visibility_of_element_located((By.XPATH, new_selector)))
            self.wait.until(EC.element_to_be_clickable(
                (By.XPATH, new_selector))).click()
        except TimeoutException:
            # Локатор записан для интерфейсов: 'старый | новый (узкий экран)'
            selector = (
                f'//div[@class="idd_item_name"][text()="{community_type}"] | '
                f'{self.actual_type_parent}//option[text()="{community_type}"]'
            )
            self.wait.until(EC.element_to_be_clickable(
                (By.XPATH, selector))).click()

    @allure.step("Получить выбранный тип сообщества")
    def get_selected_type_of_community(self) -> str:
        """
        Возвращает выбранный тип сообщества.

        :return: str — Название выбранного типа сообщества.
        """
        actual_type = self.wait.until(EC.presence_of_element_located(
            self.GET_ACTUAL_TYPE))

        tag = actual_type.tag_name.lower()
        if tag == "input":
            return actual_type.get_attribute('value') or ''
        else:
            return actual_type.text

    @allure.step("Нажать на кнопку 'Сохранить' в основной информации "
                 "сообщества")
    def click_save_main_info(self) -> str:
        """
        Нажимает на кнопку "Сохранить" для сохранения основной информации.
        Возвращает текст сообщения об успешном сохранении изменений.

        :return: str — Текст сообщения об успешном сохранении изменений.
        """
        self.wait.until(EC.element_to_be_clickable(
            self.SAVE_MAIN_INFO)).click()

        elem = self.wait.until(EC.visibility_of_element_located(
            self.MESSAGE_TEXT))
        return elem.text

    @allure.step("Получить текст из секции, информирующей о типе сообщества")
    def get_community_type_in_main_page(self, community_type: str) -> str:
        """
        Возвращает текст из секции, информирующей о типе сообщества.

        :param community_type: str — Текст с указанием типа сообщества.

        :return: str — Текст из секции, информирующей о типе сообщества.
        """
        section_selector = (
            f'//section[.//*[contains(text(), "{community_type}")]]')
        section = self.wait.until(
            EC.visibility_of_element_located((By.XPATH, section_selector)))
        return section.text.strip()
