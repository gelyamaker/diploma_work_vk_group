import allure
from selenium.common import TimeoutException
from selenium.webdriver import Keys, ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from pages.base_page import BasePage
from common.helpers_common import tokenize_text, normalize_special_text


class MainPostPage(BasePage):
    """
    Класс MainPostPage содержит методы для работы с постами от администратора
    группы.
    Наследует все методы класса BasePage.
    """

    POSTING_MODAL_BOX = (By.CSS_SELECTOR,
                         '[aria-label="Форма постинга"]')

    @allure.step("Нажать кнопку 'Создать'")
    def click_create_button(self) -> WebElement:
        """
        Нажимает на кнопку 'Создать'. Получает веб-элемент выпадающего меню.

        :return: WebElement — Веб-элемент выпадающего меню.
        """
        create_button_selector = '//button[.//span[text()="Создать"]]'
        self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, create_button_selector))).click()

        dropdown_menu_selector = ('//*[@role="dialog"][.//*[@role="button"]'
                                  '[.//span[contains(., "Пост")]]]')
        dropdown_menu = self.wait.until(EC.visibility_of_element_located(
            (By.XPATH, dropdown_menu_selector)))

        return dropdown_menu

    @allure.step("Кликнуть на кнопку 'Пост'")
    def click_create_post_button(self) -> WebElement:
        """
        Нажимает на кнопку 'Пост'. Получает веб-элемент окна создания поста.

        :return: WebElement — Веб-элемент окна создания поста.
        """
        create_post_selector = '//*[@role="button"][.//span[text()="Пост"]]'
        self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, create_post_selector))).click()

        modal_box = self.wait.until(EC.visibility_of_element_located(
            self.POSTING_MODAL_BOX))

        return modal_box

    @allure.step("Ввести текст в поле создания поста")
    def write_text_to_post(self, all_post_text: str) -> str:
        """
        Вводит текст поста в текстовое поле.
        Получает содержимое из текстового поля.

        :param all_post_text: str — Текст поста, который нужно ввести.

        :return: str — Текст поста, отображаемый в текстовом поле.
        """
        field_selector = '[aria-label="Напишите что-нибудь..."]'
        text_field = self.wait.until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, field_selector)))
        ActionChains(self.driver).move_to_element(text_field).click().perform()
        text_field.send_keys(all_post_text)

        text_in_field = self.driver.find_element(
            By.CSS_SELECTOR, field_selector).text
        return text_in_field

    @allure.step("Нажать кнопку 'Далее'")
    def click_next_button(self) -> WebElement:
        """
        Нажимает на кнопку 'Далее'. Получает веб-элемент окна настроек
        создаваемого поста.

        :return: WebElement — Веб-элемент окна настроек создаваемого поста.
        """
        next_button_selector = '//button[.//*[text()="Далее"]]'
        self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, next_button_selector))).click()

        self.wait.until(EC.text_to_be_present_in_element(
            (By.CSS_SELECTOR, '[aria-label="Форма постинга"] [role="button"]'),
            'Редактировать'))
        modal_box = self.wait.until(EC.visibility_of_element_located(
            self.POSTING_MODAL_BOX))
        return modal_box

    @allure.step("Отключить тумблер 'Опубликовать в истории', если он включен")
    def off_post_to_story(self):
        """
        Отключает тумблер "Опубликовать в истории", если он включен.
        """
        modal_box = '[aria-label="Форма постинга"]'

        story_input = self.driver.find_elements(
            By.CSS_SELECTOR, f'{modal_box} input')
        if story_input:
            story_checked = story_input[0].get_attribute('aria-checked')
            if story_checked == "true":
                self.wait.until(EC.element_to_be_clickable(
                    (By.CSS_SELECTOR, f'{modal_box} label:has(>input)')
                )).click()

    @allure.step("Нажать кнопку 'Опубликовать'")
    def click_publish_button(self, all_post_text: str):
        """
        Нажимает на кнопку 'Опубликовать'. Ожидает закрытие окна публикации и
        появление текста поста.

        :param all_post_text: str — Текст созданного поста.
        """
        publish_button_selector = '//button[.//span[text()="Опубликовать"]]'
        self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, publish_button_selector))).click()
        self.wait.until(EC.invisibility_of_element_located(
            self.POSTING_MODAL_BOX))
        self.wait.until(EC.presence_of_element_located(
            (By.XPATH, f'//*[contains(text(), "{all_post_text}")]')))

    @allure.step("Получить идентификатор созданного поста")
    def get_created_post_id(self, owner_id: int) -> int:
        """
        Получает идентификатор созданного поста в списке постов.
        Список постов выводится из одной прокрутки, так как расположены от
        самого свежего поста (за исключением закрепленного).
        Последний созданный пост имеет самый большой идентификатор поста.

        :param owner_id: int — Идентификатор сообщества (со знаком -).

        :return: int — Идентификатор созданного поста.
        """
        posts = self.wait.until(EC.presence_of_all_elements_located(
            (By.CSS_SELECTOR, f'div[data-post-id^="{owner_id}_"]')))
        list_of_ids = [int(p.get_attribute('data-post-id').split("_")[1])
                       for p in posts]
        return max(list_of_ids)

    @allure.step("Получить идентификатор первого не закрепленного поста")
    def get_first_unpinned_post_id(self, owner_id: int) -> int:
        """
        Получает идентификатор первого не закрепленного поста в списке постов.

        :param owner_id: int — Идентификатор сообщества (со знаком -).

        :return: int — Идентификатор первого не закрепленного поста.
        """
        posts = self.wait.until(EC.visibility_of_all_elements_located(
            (By.CSS_SELECTOR, f'div[data-post-id^="{owner_id}_"]')))
        first_post = posts[0]
        second_post = posts[1]
        data_post_id = first_post.get_attribute('data-post-id')
        first_post_id = int(data_post_id.split("_")[1])
        data_post_id = second_post.get_attribute('data-post-id')
        second_post_id = int(data_post_id.split("_")[1])
        post_id = (first_post_id
                   if first_post_id > second_post_id
                   else second_post_id)

        return post_id

    @allure.step("Получить информацию о посте: отображение лайков, "
                 "комментариев, даты публикации и блока комментариев")
    def get_post_info(self, post_id: int) -> dict:
        """
        Получает словарь, состоящий из следующих элементов:
            - аватар и название сообщества;
            - ссылка на сообщество;
            - содержимое поста;
            - кнопка лайка, есть ли лайки;
            - кнопка репоста, есть ли репосты;
            - текст относительной временной метки публикации;
            - кнопка комментария, есть ли комментарии, блок комментариев.

        :param post_id: int — ID поста.

        :return: dict — Словарь с полученными элементами в значениях.
        """
        parent_elem = f'div[data-post-id$="{post_id}"]'
        my_post = self.wait.until(EC.visibility_of_element_located(
            (By.CSS_SELECTOR, parent_elem)))

        avatar_selector = 'a:not([href*="photo"]) img'
        avatar = my_post.find_element(By.CSS_SELECTOR, avatar_selector)
        avatar_link = avatar.get_attribute('src') or ''
        title_selector = 'a[title]'
        title_element = my_post.find_element(By.CSS_SELECTOR, title_selector)
        title = title_element.text
        title_link = title_element.get_attribute('href')

        post_content_selector = f'{parent_elem} > div:nth-child(2)'
        post_content = self.driver.find_element(
            By.CSS_SELECTOR, post_content_selector)

        likes_selector = '[aria-label$="реакцию «Лайк»"]'
        likes = my_post.find_element(By.CSS_SELECTOR, likes_selector)

        num_likes = my_post.find_elements(
            By.CSS_SELECTOR, f'{likes_selector} > span')
        has_likes = True if len(num_likes) == 2 else False
        reposts_selector = '[aria-label$="Поделиться"]'
        reposts = my_post.find_element(By.CSS_SELECTOR, reposts_selector)
        reposts_text = reposts.text
        num_of_reposts = int(reposts_text) if reposts_text else 0
        has_reposts = True if num_of_reposts > 0 else False
        date = my_post.find_element(
            By.CSS_SELECTOR, f'[href$="{post_id}"]').text
        comments_selector = '[role="button"][aria-label*="комментари"]'
        comments = my_post.find_element(By.CSS_SELECTOR, comments_selector)
        comments_text = comments.text
        num_of_comments = int(comments_text) if comments_text else 0
        has_comments = True if num_of_comments > 0 else False
        comments_block = None
        if has_comments:
            comments_block = my_post.find_element(
                By.CSS_SELECTOR, '[class^="CommentsContainer__container"]')

        info = {
            "avatar_link": avatar_link,
            "title": title,
            "title_link": title_link,
            "post_content": post_content,
            "likes": likes,
            "has_likes": has_likes,
            "reposts": reposts,
            "has_reposts": has_reposts,
            "date": date,
            "comments": comments,
            "has_comments": has_comments,
            "comments_block": comments_block
        }
        return info

    @allure.step("Нажать кнопку '...' в посте")
    def click_post_context_menu_toggle(self, post_id: int):
        """
        Нажимает на кнопку '...' для открытия выпадающего меню действий с
        постом.

        :param post_id: int — ID поста.
        """
        my_post = self.wait.until(EC.visibility_of_element_located(
            (By.CSS_SELECTOR, f'[data-post-id$="{post_id}"]')))

        context_menu = my_post.find_element(
            By.XPATH, '//*[@type="button"][contains(., "Действия")]')
        context_menu.click()

    @allure.step("Нажать кнопку 'Удалить' в выпадающем меню")
    def click_delete_post_button(self):
        """
        Нажимает на кнопку 'Удалить' в выпадающем меню.
        """
        delete_post_selector = '//*[@role="button"][contains(., "Удалить")]'
        self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, delete_post_selector))).click()

    @allure.step("Нажать на иконку лупы для поиска постов")
    def click_search_post_button(self) -> WebElement:
        """
        Нажимает на иконку лупы для поиска постов по тексту.

        :return: WebElement — Веб-элемент окна поиска постов по тексту.
        """
        search_selector = '//button[contains(., "Поиск")]'

        btn = self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, search_selector)))
        ActionChains(self.driver).scroll_to_element(btn).perform()

        btn = self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, search_selector)))
        ActionChains(self.driver).move_to_element(btn).click().perform()

        search_input_selector = '//form[contains(., "Поиск по постам")]'
        search_input = self.wait.until(EC.visibility_of_element_located(
            (By.XPATH, search_input_selector)))
        return search_input

    @allure.step("Ввести текст в поле для поиска поста")
    def write_text_to_search_post(self, all_post_text: str) -> str:
        """
        Вводит текст поста в текстовое поле для поиска поста по тексту.
        Получает содержимое из текстового поля.

        :param all_post_text: str — Текст поста, который нужно ввести.

        :return: str — Текст поста, отображаемый в текстовом поле.
        """
        field_selector = '[name="search"]'
        text_field = self.wait.until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, field_selector)))
        text_field.click()
        text_field.send_keys(all_post_text)

        input_element = self.driver.find_element(
            By.CSS_SELECTOR, field_selector)
        text_in_field = self.driver.execute_script(
            "return arguments[0].value;", input_element)

        return text_in_field

    @allure.step("Нажать на кнопку 'Enter'")
    def click_enter(self) -> None:
        """
        Нажимает на кнопку 'Enter'.
        """
        field_selector = '[name="search"]'
        text_field = self.wait.until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, field_selector)))
        text_field.send_keys(Keys.ENTER)

    @allure.step("Получить идентификаторы постов без скролла")
    def get_no_scroll_post_ids(self, owner_id: int) -> list[int]:
        """
        Получает список с идентификаторами постов  без скролла.

        :param owner_id: int — Идентификатор сообщества (со знаком -).

        :return: list[int] — Список идентификаторов постов без скролла.
        """
        posts = self.wait.until(EC.presence_of_all_elements_located(
            (By.CSS_SELECTOR, f'div[data-post-id^="{owner_id}_"]')))
        list_of_ids = [int(p.get_attribute('data-post-id').split("_")[1])
                       for p in posts]
        return list_of_ids

    @allure.step("Получить идентификаторы постов без скролла с текстовым "
                 "содержимым")
    def get_no_scroll_post_ids_and_text(self, owner_id: int) -> dict:
        """
        Получает список с идентификаторами постов (ключи) и множеством слов
        (текстовым содержимым) постов (значения) без скролла.

        :param owner_id: int — Идентификатор сообщества (со знаком -).

        :return: dict —
            Словарь с идентификаторами постов (ключи) и полным текстовым
            содержимым постов (значения) без скролла.
        """
        try:
            posts = self.wait.until(EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, f'div[data-post-id^="{owner_id}_"]')))
            list_of_ids = [int(p.get_attribute('data-post-id').split("_")[1])
                           for p in posts]
            post_ids_and_text = {}
            for post_id in list_of_ids:
                my_post = self.wait.until(EC.presence_of_element_located(
                    (By.CSS_SELECTOR, f'div[data-post-id$="{post_id}"]')))
                data_post_id = my_post.get_attribute('data-post-id')
                post_id = data_post_id.split('_')[1] if data_post_id else None
                all_post_text = set()
                all_special_text = set()

                clips = my_post.find_elements(By.TAG_NAME, 'video')
                if clips:
                    my_post.find_element(
                        By.CSS_SELECTOR, '[class="vkit-VPuXG4"]').click()
                    content = self.wait.until(EC.visibility_of_element_located(
                        (By.CSS_SELECTOR, '[aria-label="Modal"]')
                    ))
                    sidebar = content.find_element(
                        By.CSS_SELECTOR, '[class^="ClipSidebar__clipSidebar"]')

                    more_selector = './/div[span[normalize-space() = "Ещё"]]'
                    more = sidebar.find_elements(By.XPATH, more_selector)
                    if more:
                        more[0].click()

                    text_selector = 'div:has([href$="group"])+div .vkit-w4UWAv'
                    clip_text = sidebar.find_element(
                        By.CSS_SELECTOR, text_selector).text
                    all_post_text |= tokenize_text(clip_text)
                    all_special_text |= normalize_special_text(clip_text)
                    close_selector = ('//*[@role="button"]'
                                      '[contains(., "Закрыть")]')
                    self.driver.find_element(By.XPATH, close_selector).click()
                else:
                    # смотрим плейлисты в посте - текст у них не берется
                    playlist_selector = '[aria-label="название плейлиста"]'
                    playlists = my_post.find_elements(
                        By.CSS_SELECTOR, playlist_selector)
                    if not playlists:
                        one_track_selector = (
                            './/*[@aria-label="Воспроизвести"]'
                            '//span[contains(., " — ") and not(*)]')
                        span_one_track = my_post.find_elements(
                            By.XPATH, one_track_selector)
                        and_more_tracks_selector = (
                            './/*[@aria-label="название трека"]'
                            '//span[contains(., "и ещё")]')
                        and_more = my_post.find_elements(
                            By.XPATH, and_more_tracks_selector)
                        if span_one_track:
                            # смотрим пост нового формата с 1 треком
                            track_name = span_one_track[0].text
                            all_post_text |= tokenize_text(track_name)
                            all_special_text |= normalize_special_text(
                                track_name)
                        elif and_more:
                            # смотрим пост нового формата с 2 и > треками
                            button_and_more = my_post.find_element(
                                By.CSS_SELECTOR,
                                '[aria-label="название трека"]')
                            button_and_more.click()
                            artist_song_selector = (
                                '#box_layer_wrap [role="button"] '
                                'div:has(> div):has(> span) span:not(:has(*))')
                            artist_song = self.wait.until(
                                EC.visibility_of_all_elements_located(
                                    (By.CSS_SELECTOR, artist_song_selector)))
                            for elem in artist_song:
                                elem_text = elem.text
                                all_post_text |= tokenize_text(elem_text)
                                all_special_text |= normalize_special_text(
                                    elem_text)
                            close_btn = self.driver.find_element(
                                By.XPATH,
                                '//*[@role="button"][contains(.,"Закрыть")]')
                            close_btn.click()
                        else:
                            # смотрим пост старого формата
                            show_more_selector = (
                                './/*[@role="button"]'
                                '//*[contains(., "Показать ещё")]')
                            show_more = my_post.find_elements(
                                By.XPATH, show_more_selector)
                            if show_more:
                                show_more[0].click()
                            elems = my_post.find_elements(
                                By.CSS_SELECTOR,
                                '[aria-label^="Воспроизвести"]')
                            for elem in elems:
                                aria_label = elem.get_attribute('aria-label')
                                track_name = (aria_label[14:]
                                              if aria_label else '')
                                all_post_text |= tokenize_text(track_name)
                                all_special_text |= normalize_special_text(
                                    track_name)

                    post_text = my_post.find_elements(
                        By.CSS_SELECTOR, '[id^="text"]')
                    if post_text:
                        show_more = my_post.find_elements(
                            By.CSS_SELECTOR, '[data-id="showMoreButton"]')
                        if show_more:
                            show_more[0].click()
                        my_text = my_post.find_element(
                            By.CSS_SELECTOR, '[id^="text"]').text
                        all_post_text |= tokenize_text(my_text)
                        all_special_text |= normalize_special_text(my_text)

                if post_id is not None:
                    post_ids_and_text[post_id] = {
                        "post_text": all_post_text,
                        "special_text": all_special_text
                    }
            return post_ids_and_text
        except TimeoutException:
            return {}

    @allure.step("Нажать на иконку крестика для закрытия поля поиска")
    def click_close_search_post(self) -> None:
        """
        Нажимает на иконку крестика для закрытия поля поиска.
        """
        self.driver.execute_script("window.scrollTo(0, 0);")
        self.wait.until(EC.visibility_of_element_located(
            (By.XPATH, '//form[contains(., "Поиск по постам")]')))

        close_selector = '//*[@type="button"][contains(., "Отмена")]'
        close_btn = self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, close_selector)))
        close_btn.click()
        self.wait.until(EC.invisibility_of_element_located(
            (By.XPATH, close_selector)))
