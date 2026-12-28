# diploma_work_vk_group

## Автоматизация тестирования на Python (Сообщество ВКонтакте)
### Отчет о работе
https://angelina-study-skypro.yonote.ru/share/350ba7da-96f5-4673-bc94-fa5cf7715559

### Шаги:
1. Склонировать проект `git clone https://github.com/gelyamaker/diploma_work_vk_group.git`
2. Установить все зависимости `pip install -r requirements.txt`
3. Переименовать файл test_data_example.json на test_data.json и заполнить данными соответствующих типов:
   - `"token"`: str (токен),
   - `"owner_id"`: int (идентификатор сообщества со знаком "-"),
   - `"group_id"`: int (идентификатор сообщества без знака "-": owner_id = -group_id),
   - `"post_id"`: int (идентификатор поста),
   - `"admin_id"`: str (идентификатор или короткое имя администратора),
   - `"short_name"`: str (короткое имя сообщества),
   - `"title"`: str (название сообщества),
   - `"subscribers"`: str (формат: "0 подписчиков"),
   - `"post_date"`: str (формат: "5 минут назад" или "15 ноя" или "8 янв 2025").
4. Запустить тесты в трёх режимах: `pytest`, `pytest -m "ui"` и `pytest -m "api"`
5. Сгенерировать отчет `allure generate allure-files -o allure-report`
6. Открыть отчет `allure open allure-report`

### Стек:
- pytest
- selenium
- requests
- allure
- configparser
- json

### Структура:
- ./tests - тесты
- ./pages - описание страниц для UI
- ./api - хелперы для работы с API
- ./configuration - конфигурации
  - config_provider.py - провайдер настроек
  - paths.py - абсолютные пути к файлам и директориям проекта, вычисляемые относительно его корня
- ./common - общие файлы
  - helpers_common.py - файл-хелпер (используется для работы с текстом постов и шкалой историй)
- ./files - список файлов
  - video_story.mp4 - видео для публикации истории
- ./testdata - провайдер тестовых данных
- test_config.ini - настройки для тестов
- test_data_example.json - образец файла test_data.json с пустыми значениями.