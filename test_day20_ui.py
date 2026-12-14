from playwright.sync_api import expect

#Задача 1. Базовый переход и проверка заголовка
def test_example_title(page):
    page.goto('https://example.com')
    assert page.title() == 'Example Domain'

#Вопрос: почему для проверки заголовка мы используем обычный assert, а не expect()? Лучше объясни, чем я буду гадать

#Задача 2. Локаторы по тексту и клик
def test_example_link(page):
    page.goto('https://example.com')
    page.get_by_role('link', name='Learn more').click()
    assert "iana.org" in page.url

#Задача 3. Ввод текста в поля (Форма логина)
def test_login_form(page):
    page.goto('https://www.saucedemo.com/')
    page.get_by_placeholder('Username').fill('standard_user')
    page.get_by_placeholder('Password').fill('secret_sauce')
    page.get_by_role('button', name='Login').click()

#Задача 4. Проверка появления элемента (expect)
def test_login_success(page):
    page.goto('https://www.saucedemo.com/')
    page.get_by_placeholder('Username').fill('standard_user')
    page.get_by_placeholder('Password').fill('secret_sauce')
    page.get_by_role('button', name='Login').click()
    expect(page.get_by_text('Products')).to_be_visible()
    expect(page.locator('.title')).to_have_text('Products')

#Задача 5. Строгий режим (Strict Mode)
def test_add_first_item(page):
    page.goto('https://www.saucedemo.com/')
    page.get_by_placeholder('Username').fill('standard_user')
    page.get_by_placeholder('Password').fill('secret_sauce')
    page.get_by_role('button', name='Login').click()
    expect(page.get_by_text('Products')).to_be_visible()
    page.get_by_text('Add to cart').first.click()

#Задача 6 (Комплексная). Поиск по test_id и проверка значения в поле
def test_test_id_usage(page):
    page.goto('https://www.saucedemo.com/')
    page.get_by_test_id('username').fill('test_user')
    expect(page.get_by_test_id('username')).to_have_value('test_user')