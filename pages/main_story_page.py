import allure
from selenium.common import TimeoutException
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait

from common.helpers_common import get_translate_x
from pages.base_page import BasePage


class MainStoryPage(BasePage):
    """
    Класс MainStoryPage содержит методы для работы с историями от
    администратора группы.
    Наследует все методы класса BasePage.
    """
    @allure.step("Кликнуть на аватар сообщества")
    def click_community_avatar(self) -> WebElement:
        """
        Нажимает на аватар сообщества. Получает веб-элемент выпадающего меню.

        :return: WebElement — Веб-элемент выпадающего меню.
        """
        avatar_selector = 'div[id^="community_avatar"]'
        self.wait.until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, avatar_selector))).click()

        dropdown_menu_selector = ('//*[@role="dialog"][.//*[@role="button"]'
                                  '[.//span[contains(., "Новая история")]]]')
        dropdown_menu = self.wait.until(EC.visibility_of_element_located(
            (By.XPATH, dropdown_menu_selector)))
        return dropdown_menu

    @allure.step("Кликнуть на кнопку 'Новая история'")
    def click_new_story(self) -> None:
        """
        Нажимает на кнопку 'Новая история'.
        """
        new_story_selector = (
            '//*[@role="dialog"]//span[contains(., "Новая") and not(.//span)]')
        self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, new_story_selector))).click()

        self.wait.until(EC.visibility_of_element_located(
            (By.CSS_SELECTOR, '[aria-label="Редактор историй"]')))

    @allure.step("Кликнуть на кнопку 'Выбрать фон'")
    def click_choose_background(self):
        """
        Нажимает на кнопку 'Выбрать фон'.
        """
        self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, '//button[contains(., "Выбрать фон")]'))).click()

        self.wait.until(EC.visibility_of_element_located(
            (By.CSS_SELECTOR, '[data-material-state="ready"]')))

    @allure.step("Кликнуть на кнопку 'Опубликовать'")
    def click_publish_button(self):
        """
        Нажимает на кнопку 'Опубликовать'.
        """
        self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, '//button[contains(., "Опубликовать")]'))).click()
        self.wait.until(EC.invisibility_of_element_located(
            (By.CSS_SELECTOR, '[aria-label="Редактор историй"]')))

    @allure.step("Получить кольцо историй сообщества")
    def get_story_ring(self) -> WebElement | None:
        """
        Получает кольцо историй сообщества.

        :return: WebElement | None —
            Веб-элемент истории сообщества. При отсутствии возвращает None.
        """
        story_ring_selector = (
            'div[id^="community_avatar"]>div>div:not(:has(button))')
        try:
            story_ring = WebDriverWait(self.driver, 3).until(
                EC.visibility_of_element_located(
                    (By.CSS_SELECTOR, story_ring_selector)))
        except TimeoutException:
            story_ring = None
        return story_ring

    @allure.step("Кликнуть на кнопку 'Смотреть историю' "
                 "или 'Смотреть истории'")
    def click_watch_story(self, title: str) -> WebElement:
        """
        Нажимает на кнопку 'Смотреть историю' или 'Смотреть истории' (если
        она не одна). Получает веб-элемент окна просмотра истории.

        :param title: str — Название сообщества.

        :return: WebElement — Веб-элемент окна просмотра истории.
        """
        watch_story_selector = ('//*[@role="dialog"]//span'
                                '[contains(., "Смотреть") and not(.//span)]')
        self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, watch_story_selector))).click()

        story_watcher_selector = f'[aria-label="{title}"]'
        story_watcher = self.wait.until(EC.visibility_of_element_located(
            (By.CSS_SELECTOR, story_watcher_selector)))
        return story_watcher

    # Получаем инфу об истории для проверок
    @allure.step("Получить информацию об истории: отображение и заполнение "
                 "индикатора прогресса, информации о сообществе, кнопок "
                 "громкости (для видео), действий с историей, ")
    def get_story_info(self, short_name: str, title: str) -> dict:
        """
        Получает словарь, состоящий из следующих элементов:
            - содержимое истории;
            - индикаторов прогресса (два значения для проверки его
              заполняемости);
            - информации о сообществе (ссылки в виде аватара с названием
              сообщества);
            - кнопок громкости (для видео) и “…”;
            - кнопки “Посмотреть статистику” в виде глаза;
            - кнопок “Добавить в момент” и “Поделиться”.

        :param short_name: str — Короткое имя сообщества.
        :param title: str — Название сообщества.

        :return: dict — Словарь с полученными элементами в значениях.
        """
        story_content_selector = f'[aria-label="{title}"]'
        story_content = self.wait.until(EC.visibility_of_element_located(
            (By.CSS_SELECTOR, story_content_selector)))

        progress_bar_selector = '[role="button"]:not([aria-label]) div[style]'
        progress_bar = story_content.find_element(
            By.CSS_SELECTOR, progress_bar_selector)
        progress_bar_start = get_translate_x(progress_bar)

        avatar_selector = f'[href$="{short_name}"] img'
        avatar = story_content.find_element(By.CSS_SELECTOR, avatar_selector)
        avatar_link = avatar.get_attribute('src') or ''
        title_selector = '[href]:has(span[title])'
        title_element = story_content.find_element(
            By.CSS_SELECTOR, title_selector)
        title = title_element.text
        title_link = title_element.get_attribute('href')

        volume_selector = (f'//*[@aria-label="{title}"]'
                           '//button[.//span[contains(., "звук")]]')
        try:
            volume = WebDriverWait(self.driver, 2).until(
                EC.visibility_of_element_located(
                    (By.XPATH, volume_selector)))
        except TimeoutException:
            volume = None
        more_options_selector = '//button[.//span[contains(., "menu")]]'
        more_options = story_content.find_element(
            By.XPATH, more_options_selector)

        watch_stats_selector = (
            '[aria-label$="Нажмите, чтобы открыть полную статистику истории"]')
        elems = story_content.find_elements(
            By.CSS_SELECTOR, watch_stats_selector)
        if elems:
            watch_stats = elems[0]
        else:
            watch_stats = story_content.find_element(
                By.CSS_SELECTOR, 'div:has(>img):has(>span)')

        add_to_moment_selector = '[aria-label$="момент"]'
        add_to_moment = story_content.find_element(
            By.CSS_SELECTOR, add_to_moment_selector)

        share_selector = '[aria-label="Поделиться"]'
        share = story_content.find_element(
            By.CSS_SELECTOR, share_selector)

        progress_bar = story_content.find_element(
            By.CSS_SELECTOR, progress_bar_selector)
        progress_bar_finish = get_translate_x(progress_bar)

        info = {
            "story_content": story_content,
            "progress_bar_start": progress_bar_start,
            "progress_bar_finish": progress_bar_finish,
            "avatar_link": avatar_link,
            "title": title,
            "title_link": title_link,
            "volume": volume,
            "more_options": more_options,
            "watch_stats": watch_stats,
            "add_to_moment": add_to_moment,
            "share": share
        }
        return info

    @allure.step("Кликнуть на кнопку '...'")
    def click_more_options(self, title: str) -> WebElement:
        """
        Нажимает на кнопку '...' для открытия выпадающего меню действий с
        историей. Получает веб-элемент выпадающего меню действий с историей.

        :param title: str — Название сообщества.

        :return: WebElement — Веб-элемент выпадающего меню.
        """
        button_selector = (f'//*[@aria-label="{title}"]'
                           '//button[.//span[contains(., "menu")]]')
        button = self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, button_selector)))
        ActionChains(self.driver).move_to_element(button).click().perform()

        dropdown_menu = self.wait.until(EC.visibility_of_element_located(
            (By.XPATH,
             '//*[@role="button"][.//span[contains(., "Удалить")]]')))
        return dropdown_menu

    @allure.step("Кликнуть на кнопку 'Удалить историю'")
    def click_delete_story(self) -> WebElement:
        """
        Нажимает на кнопку 'Удалить историю' для удаления истории.
        Получает веб-элемент выпадающего меню действий с историей.

        :return: WebElement — Веб-элемент окна удадения истории.
        """
        button_selector = (
            '//*[@role="button"][.//span[contains(., "Удалить")]]')
        self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, button_selector))).click()

        modal_box_selector = '[aria-label="Удалить историю?"]'
        modal_box = self.wait.until(EC.visibility_of_element_located(
            (By.CSS_SELECTOR, modal_box_selector)))
        return modal_box

    @allure.step("Кликнуть на кнопку 'Продолжить'")
    def confirm_delete_story(self, title: str):
        """
        Нажимает на кнопку 'Продолжить' для подтверждения удаления истории.

        :param title: str — Название сообщества.
        """
        delete_selector = '//button[.//span[contains(., "Продолжить")]]'
        self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, delete_selector))).click()
        self.wait.until(EC.invisibility_of_element_located(
            (By.CSS_SELECTOR, '[aria-label="Удалить историю?"]')))
        self.wait.until(EC.invisibility_of_element_located(
            (By.CSS_SELECTOR, f'[aria-label="{title}"]')))
