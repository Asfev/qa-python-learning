from playwright.sync_api import expect

#Задача 1. Чекбоксы (check, uncheck, set_checked, expect)
def test_checkboxes(page):
    page.goto('https://the-internet.herokuapp.com/checkboxes', wait_until='domcontentloaded')
    first = page.get_by_role("checkbox").nth(0)
    second = page.get_by_role("checkbox").nth(1)
    expect(first).not_to_be_checked()
    expect(second).to_be_checked()
    first.check()
    expect(first).to_be_checked()
    second.uncheck()
    expect(second).not_to_be_checked()
    first.set_checked(False)
    expect(first).not_to_be_checked()
    assert first.is_checked() is False

#Вопрос: почему в шагах 3–6 используется expect(...).to_be_checked(), а не assert checkbox.is_checked() сразу после действия?
#Ответ: expect будет ждать загрузки страницы, а assert нет, и тест упадет

#Задача 2. Выпадающий список (select_option)
def test_dropdown(page):
    page.goto('https://the-internet.herokuapp.com/dropdown')
    select = page.locator('#dropdown')
    select.select_option('1')
    assert select.input_value() == '1'
    select.select_option(label='Option 2')
    expect(select).to_have_value('2')

#Вопрос: какой способ выбора (value, label, index) надёжнее в реальных тестах и почему?
#Ответ: value, т.к. остальные пункты могут измениться, value берется из БД

#Задача 3. Наведение (hover) и клавиатура (focus, press, press_sequentially)
def test_hover(page):
    page.goto('https://the-internet.herokuapp.com/hovers', wait_until='domcontentloaded')
    page.locator('.figure').nth(0).hover()
    expect(page.get_by_text('name: user1')).to_be_visible()


def test_key_presses(page):
    page.goto('https://the-internet.herokuapp.com/key_presses')
    page.keyboard.press('Enter')
    # target = page.locator('#target')
    # target.focus()
    # target.press('Enter') тест падает, т.к. при нажатии Enter в поле ввода страница перезагружается
    expect(page.locator('#result')).to_have_text('You entered: ENTER')


def test_key_sequentially(page):
    page.goto('https://www.saucedemo.com/', wait_until='domcontentloaded')
    login = page.get_by_placeholder('Username')
    login.press_sequentially('standard_user', delay=20)
    assert login.input_value() == 'standard_user'
#Вопрос: чем press_sequentially отличается от fill и зачем в нём параметр delay?
#Ответ: первый вводит символы имитируя нажатия клавиш человеком, второй вставляет целиком. delay для задержки между нажатиями, чтобы срабатывал JS

#Задача 4. Загрузка файла (set_input_files с файлом из памяти)
def test_upload_file(page):
    page.goto('https://the-internet.herokuapp.com/upload', wait_until='domcontentloaded')
    page.locator('#file-upload').set_input_files({
    'name': 'test.txt',
    'mimeType': 'text/plain',
    'buffer': b'hello qa'
    })
    page.locator('#file-submit').click()
    expect(page.locator('#uploaded-files')).to_have_text('test.txt')
#Вопрос: почему для теста удобно использовать файл из памяти (buffer), а не реальный файл на диске? Что означает ошибка ENOENT?
#Ответ: файл из памяти берется на лету и тест будет работать в независимо от наличия файла. Error NO ENTries, нет входящего файла

#Задача 5. iframe (frame_locator)
def test_iframe(page):
    page.goto('https://the-internet.herokuapp.com/iframe')
    frame = page.frame_locator('iframe[title*="Rich Text Area"]')
    editor = frame.locator('#tinymce')
    expect(editor).to_contain_text('Your content goes here.')
    editor.click()
    editor.press('Control+a')
    editor.press('Backspace')
    editor.fill('QA test')
    expect(editor).to_have_text('QA test')
#Вопрос: почему page.locator('#tinymce') не найдёт этот элемент? Как правильно до него добраться?
#Ответ: потому что он будет искать на главной странице. Добираться нужно через frame

#Задача 6. Drag-and-drop (drag_to) и прокрутка (scroll_into_view_if_needed)
def test_drag_and_drop(page):
    page.goto('https://the-internet.herokuapp.com/drag_and_drop')
    source = page.locator('#column-a')
    target = page.locator('#column-b')
    source.drag_to(target)
    expect(source).to_contain_text('B')
    expect(target).to_contain_text('A')
#Вопрос: в каком случае drag_to может не сработать и что тогда делать? (Подсказка: кастомный JS drag-and-drop на mouse-событиях.)
#Ответ: если на страницу сделан кастомный JS drag-and-drop на mouse-событиях. Тогда нужно делать все передвижения через mouse

#Задача 7 (комплексная). Saucedemo: press_sequentially, select_option, scroll_into_view_if_needed
def test_saucedemo_sort_and_scroll(page):
    page.goto('https://www.saucedemo.com/', wait_until='domcontentloaded')
    login = page.get_by_placeholder('Username')
    password = page.get_by_placeholder('Password')
    login.press_sequentially('standard_user', delay=20)
    password.fill('secret_sauce')
    page.get_by_role('button', name='Login').click()
    expect(page).to_have_title('Swag Labs')
    select = page.locator('[data-test="product-sort-container"]')
    select.select_option(value='lohi')
    expect(select).to_have_value('lohi')
    footer = page.locator('footer')
    footer.scroll_into_view_if_needed()
    expect(footer).to_be_visible()
#Вопрос: зачем явно вызывать scroll_into_view_if_needed() перед проверкой футера, если Playwright и так умеет автоматически прокручивать при действиях?
#Ответ: чтобы футер был виден полностью, например, для скриншотов