from playwright.sync_api import expect
import re
#Задача 1. wait_until + expect после логина
# Вопрос: почему здесь не нужен page.wait_for_timeout(3000) после клика по Login? На моей машине загрузится быстрее, нет смысла ждать 3 секунды
def test_login_with_wait_until(page):
    page.goto('https://www.saucedemo.com/', wait_until='domcontentloaded')
    page.get_by_placeholder('Username').fill('standard_user')
    page.get_by_placeholder('Password').fill('secret_sauce')
    page.get_by_role('button', name='Login').click()
    expect(page.get_by_text('Products')).to_be_visible()
    expect(page.get_by_test_id('title')).to_have_text('Products')


# Задача 2. wait_for_url (regex и glob)
# Вопрос: чем glob-шаблон "**iana.org**" отличается от regex re.compile(r"iana\.org")?
# Во-первых написанием кода.Во-вторых в первом мы ожидаем любые символы включая / до и после iana.org. в regex мы ищем подстроку в любом месте url
def test_wait_for_url_after_click(page):
    page.goto('https://example.com', wait_until='domcontentloaded')
    page.get_by_role('link', name='Learn more').click()
    page.wait_for_url(re.compile(r"iana\.org"), wait_until='domcontentloaded')
    assert 'iana.org' in page.url

def test_wait_for_url_after_click_glob(page):
    page.goto('https://example.com', wait_until='domcontentloaded')
    page.get_by_role('link', name='Learn more').click()
    page.wait_for_url('**iana.org**', wait_until='commit')
    assert 'iana.org' in page.url


# Задача 3. locator.wait_for + go_back
# Вопрос: почему после go_back() нельзя сразу делать assert "example.com" in page.url без ожидания?
# Потому что assert не будет ждать загрузки страницы и тест упадет
def test_go_back_and_wait(page):
    page.goto('https://example.com')
    page.get_by_role('link', name='Learn more').click()
    page.wait_for_url('**iana.org**', wait_until='commit')
    page.go_back()
    page.wait_for_url('**example.com**', wait_until='domcontentloaded')
    link = page.get_by_role('link', name='Learn more')
    link.wait_for(state='visible')
    expect(link).to_be_visible()


# Задача 4. Новая вкладка (expect_popup)
# Вопрос: что произойдёт, если поставить with page.expect_popup() после клика? Упадет по таймауту, ожидать нечего
def test_new_tab_popup(page):
    page.goto('https://the-internet.herokuapp.com/windows')
    with page.expect_popup() as popup_info:
        page.get_by_role("link", name="Click Here").click()
    new_page = popup_info.value
    new_page.wait_for_load_state('load')
    assert '/windows/new' in new_page.url
    expect(new_page.get_by_text('New Window')).to_be_visible()
    assert len(page.context.pages) >= 2 #тест падает, не знаю


# Задача 5. reload + проверка сохранения состояния
# Вопрос: зачем в шаге 4 указывать wait_until="domcontentloaded"? Что может пойти не так, если после reload() сразу проверять бейдж?
# Не знаю
def test_reload_keeps_cart(page):
    page.goto('https://www.saucedemo.com/')
    page.get_by_placeholder('Username').fill('standard_user')
    page.get_by_placeholder('Password').fill('secret_sauce')
    page.get_by_role('button', name='Login').click()
    page.get_by_text('Add to cart').first.click()
    expect(page.locator('.shopping_cart_badge')).to_have_text('1')
    page.reload(wait_until="domcontentloaded")
    expect(page.locator('.shopping_cart_badge')).to_have_text('1')


# Задача 6. JS-диалог (page.on("dialog"))
# Вопрос: почему обработчик page.on("dialog", ...) нужно повесить до клика по кнопке?
def test_js_confirm_dialog(page):
    page.goto('https://the-internet.herokuapp.com/javascript_alerts')
    messages = []
    def handle_dialog(dialog):
        messages.append(dialog.message)
        dialog.accept()
    page.on('dialog', handle_dialog)
    page.get_by_role('button', name='Click for JS Confirm').click()
    expect(page.locator('#result')).to_have_text('You clicked: Ok')
    assert len(messages) == 1


# Задача 7 (комплексная). Всё вместе
# Вопрос: какие два разных механизма ожиданий ты использовал в этом тесте (назови их и в чём разница)?
def test_navigation_waits_complex(page):
    page.goto('https://example.com', wait_until='domcontentloaded')
    expect(page).to_have_url(re.compile(r'example\.com/?$'))
    page.get_by_role('link', name='Learn more').click()
    page.wait_for_url('**iana.org**')
    expect(page.locator("h1")).to_be_visible()
    page.go_back()
    page.wait_for_url('**example.com**')