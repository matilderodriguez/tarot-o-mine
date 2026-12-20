"""Run against Streamlit. Requires Playwright and Chromium or WebKit."""
import argparse
import json
import re
from pathlib import Path
from statistics import median
from time import perf_counter

from playwright.sync_api import expect, sync_playwright


def button(page, name):
    return page.get_by_role('button', name=name, exact=True)


def view(page, name):
    page.locator('.st-key-view').get_by_text(name, exact=True).click()


def check_layout(page):
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert page.locator('[data-testid="stException"]').count() == 0
    assert page.locator('.card-caption').evaluate_all(
        'items => items.every(item => item.scrollWidth <= item.clientWidth + 1)')


def capture(page, output, name, full=False):
    page.evaluate('document.fonts.ready')
    images = page.locator('.aperture img')
    for card in images.all():
        card.scroll_into_view_if_needed()
        card.evaluate('img => img.decode()')
    check_layout(page)
    page.evaluate("document.querySelector('.stMain').scrollTop = 0")
    original_size = page.viewport_size
    if full:
        height = page.locator('.stMain').evaluate('el => el.scrollHeight')
        page.set_viewport_size(dict(width=original_size['width'], height=height))
    page.screenshot(path=output / f'{name}.png', animations='disabled')
    if full:
        page.set_viewport_size(original_size)


def copy_and_open_chatgpt(page, touch=False):
    with page.expect_popup() as opened:
        control = button(page, 'Copy & Open ChatGPT')
        if touch:
            control.tap()
        else:
            control.click()
    popup = opened.value
    popup.wait_for_url('https://chatgpt.com/')
    popup.close()
    expect(page.locator('.copy-primary [role=status]')).to_have_text(
        'Copied. Paste the prompt in ChatGPT.')
    expect(page.get_by_role('link', name='Open ChatGPT')).to_have_count(0)


def verify_guide(page, output):
    button(page, 'User Guide').click()
    guide = page.get_by_role('dialog', name='User Guide')
    expect(guide).to_be_visible()
    guide.get_by_text('Español', exact=True).click()
    expect(guide).to_contain_text('Inicio y tiradas rápidas')
    expect(guide).to_contain_text('Preguntas de seguimiento')
    expect(guide).to_contain_text('Hermathena e interpretación')
    page.screenshot(path=output / '17-user-guide-390.png', animations='disabled')
    guide.get_by_role('button', name='Cerrar guía').click()
    expect(guide).to_have_count(0)


def verify_foundations(page, payload, output):
    page.get_by_text('Symbolic foundations · Book T', exact=True).click()
    selector = page.get_by_role('combobox', name='Revealed card')
    target = payload['spreads'][0]['cards'][0]
    expect(selector).to_have_value(f'Spread 1 · 01 Main · {target["card"]}')
    expect(page.locator('.foundation-title')).to_have_text(target['golden_dawn']['Golden Dawn'])
    expect(page.get_by_role('link', name='Title table', exact=False)).to_have_attribute(
        'href', re.compile(r'/IAPSOP-equinox_v1_n8_1912_Sep.pdf#page=19[346]$'))
    if 'Decan' in target['golden_dawn']:
        expect(page.locator('.foundation-card')).to_have_count(2)
        expect(page.get_by_text(target['golden_dawn']['Decan'], exact=True)).to_be_visible()
        expect(page.get_by_text('Traditional sign ruler', exact=True)).to_be_visible()
    capture(page, output, '14-symbolic-foundations-390', full=True)
    page.get_by_text('Symbolic foundations · Book T', exact=True).click()


def verify_export(page, clarifier_question):
    page.get_by_text('Session export', exact=True).click()
    with page.expect_download() as downloaded:
        page.get_by_text('Download session JSON', exact=True).click()
    export = json.loads(downloaded.value.path().read_text())
    assert export['questions'][0]['count'] == 3
    assert len(export['questions'][0]['cards']) == 1
    assert export['questions'][0]['cards'][0]['orientation'] == 'Upright'
    assert not {'piles', 'remaining'} & export.keys()
    actions = [entry['action'] for entry in export['log']]
    assert actions == ['select_pile', 'main', 'clarifier']
    assert export['log'][-1]['position'] == 1
    main = export['questions'][0]['cards'][0]
    assert len(main['clarifiers']) == 1 and main['clarifiers'][0]['question'] == clarifier_question
    return main


def verify_comparison(page, original_prompt):
    page.get_by_text('Compare with additional context', exact=True).click()
    expect(page.get_by_text('The comparison uses your last prepared prompt', exact=False)).to_be_visible()
    original = 'Original symbolic response.\nA second line.'
    page.get_by_role('textbox', name='Original ChatGPT response').fill(original)
    button(page, 'Save original').click()
    context = page.get_by_role('textbox', name='Additional context')
    context.fill('Only a short trip is being considered.')
    context.blur()
    button(page, 'Copy comparison prompt').click()
    expect(page.locator('.copy-control [role=status]').last).to_have_text('Copied.')
    copied = page.evaluate('navigator.clipboard.readText()')
    data = json.loads(copied.split('\n\n', 1)[1])
    assert data == {
        'original_prompt': original_prompt, 'original_response': original,
        'additional_context': 'Only a short trip is being considered.', 'language': 'English',
    }


def scroll_to_last_group(page):
    main = page.locator('.stMain')
    main.evaluate('el => el.scrollTop = el.scrollHeight')
    expect(page.locator('.toolbar-position')).to_have_text('05 / 05')
    assert page.locator('.st-key-reading_controls').bounding_box()['y'] < 2
    assert 0 < button(page, 'Copy reading').bounding_box()['y'] < 150
    assert main.evaluate('el => el.scrollTop') > 1000
    return main


def verify_pinned_controls(page, output):
    main = scroll_to_last_group(page)
    page.screenshot(path=output / '16-pinned-controls-390.png', animations='disabled')
    button(page, 'Copy reading').click()
    expect(page.locator('.copy-control [role=status]')).to_have_text('Copied.')
    assert main.evaluate('el => el.scrollTop') > 1000
    copied = page.evaluate('navigator.clipboard.readText()')
    view(page, 'Text')
    expect(page.locator('.terminal')).to_have_text(copied)
    view(page, 'Cards')
    expect(page.locator('.aperture img')).to_have_count(15)


def verify_mobile(context, url, output):
    context.grant_permissions(['clipboard-read', 'clipboard-write'])
    context.route('https://chatgpt.com/', lambda route: route.fulfill(body='ChatGPT destination'))
    page = context.new_page()
    off_origin = []
    errors = []
    page.on('request', lambda request: off_origin.append(request.url)
            if not request.url.startswith((url, 'data:', 'blob:',
                'https://raw.githubusercontent.com/matilderodriguez/tarot-o-mine/374b0a1d047b2585a7259e98340ae7fcfc174310/static/cards/')) else None)
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(url)
    expect(button(page, "Major Arcana · 3+3")).to_be_visible()
    question = page.get_by_role('textbox', name='Question (optional)')
    expect(question).to_be_visible()
    page.keyboard.press('Tab')
    button(page, 'TAROT O’ MINE').focus()
    assert page.evaluate("getComputedStyle(document.activeElement).outlineStyle !== 'none'")
    button(page, 'TAROT O’ MINE').blur()
    for label in ('Major Arcana · 3+3', 'Full Deck · 3+3', 'Full Deck · 5+10', 'Interactive Reading'):
        assert button(page, label).bounding_box()['height'] >= 44
    capture(page, output, '01-home-390')
    verify_guide(page, output)

    readings = []
    for label in ('Major Arcana · 3+3', 'Full Deck · 3+3', 'Full Deck · 5+10'):
        start = perf_counter()
        button(page, label).click()
        terminal = page.locator('.terminal')
        expect(terminal).to_contain_text('Selected pile:')
        readings.append(round((perf_counter() - start) * 1000))
        if label == 'Full Deck · 3+3':
            text = terminal.inner_text()
            capture(page, output, '02-quick-text-390')
            view(page, 'Cards')
            expect(page.locator('.aperture img')).to_have_count(6)
            carrier = page.locator('.carrier').first.bounding_box()
            assert carrier['width'] >= 365 and carrier['y'] <= 185, carrier
            assert all(name in text for name in page.locator('.aperture img').evaluate_all(
                'imgs => imgs.map(img => img.alt)'))
            capture(page, output, '03-illustrated-3-plus-3-390')
            for _ in range(3):
                view(page, 'Text')
                expect(terminal).to_have_text(text)
                view(page, 'Cards')
                expect(page.locator('.aperture img')).to_have_count(6)
                for img in page.locator('.aperture img').all():
                    img.evaluate('img => img.decode()')
            view(page, 'Text')
            expect(terminal).to_have_text(text)
            button(page, 'Copy reading').click()
            expect(page.locator('.copy-control [role=status]')).to_have_text('Copied.')
            assert page.evaluate('navigator.clipboard.readText()') == text
        if label == 'Full Deck · 5+10':
            view(page, 'Cards')
            expect(page.locator('.aperture img')).to_have_count(15)
            capture(page, output, '04-illustrated-5-plus-10-390')
            capture(page, output, '04-illustrated-5-plus-10-full-390', full=True)
            verify_pinned_controls(page, output)
            button(page, 'Hermathena').click()
            expect(page.get_by_role('heading', name='Hermathena')).to_be_visible()
            artworks = page.locator('.st-key-hermathena_spread .aperture img')
            expect(artworks).to_have_count(15)
            expect(page.get_by_text('Current reading · 15 revealed cards')).to_be_visible()
            capture(page, output, '06-hermathena-390')
            copy_and_open_chatgpt(page)
            prompt = page.evaluate('navigator.clipboard.readText()')
            payload = json.loads(prompt.split('Revealed spread data (JSON):\n', 1)[1])
            assert payload['language'] == 'English'
            mains = payload['spreads'][0]['cards']
            assert len(mains) == 5
            assert artworks.evaluate_all('imgs => imgs.map(img => img.alt)') == [
                card['card'] for main in mains for card in [main, *main['clarifiers']]
            ]
            verify_foundations(page, payload, output)
            button(page, 'Back to reading').click()
            expect(page.locator('.st-key-hermathena_spread')).to_have_count(0)
            expect(page.locator('.aperture img')).to_have_count(15)
        page.locator('.st-key-reading_controls').get_by_role('button', name='TAROT O’ MINE').click()
        expect(question).to_have_value('')

    long_question = 'What does this transition bring into focus? ' * 6 + 'A' * 70
    question.fill(long_question)
    # This click intentionally follows typing with no submit or Enter.
    button(page, 'Full Deck · 3+3').click()
    expect(page.locator('.terminal')).to_contain_text(long_question)
    check_layout(page)
    view(page, 'Cards')
    expect(page.locator('.question-line')).to_have_text(long_question)
    check_layout(page)
    page.locator('.st-key-reading_controls').get_by_role('button', name='TAROT O’ MINE').click()
    expect(question).to_have_value('')
    expect(page.locator('summary').get_by_text('History for this visit').first).to_be_visible()

    question.fill('What shapes the next step?')
    button(page, 'Interactive Reading').click()
    page.get_by_role('heading', name='Interactive Reading').wait_for()
    setup_question = page.get_by_role('textbox', name='Question (optional)').and_(page.locator('textarea'))
    expect(setup_question).to_have_value('What shapes the next step?')
    page.get_by_text('Minor Arcana', exact=True).click()
    expect(setup_question).to_have_value('What shapes the next step?')
    page.get_by_text('Manual', exact=True).click()
    button(page, 'Shuffle & Cut').click()
    page.get_by_role('button').filter(has_text='Pile 1 ·').click()
    expect(button(page, 'Hermathena')).to_have_count(0)
    button(page, 'Reveal card 1').click()
    expect(page.locator('.terminal')).to_contain_text('2 main cards pending')
    capture(page, output, '05-interactive-reveal-390')
    page.get_by_text('Clarify 01', exact=False).click()
    clarifying_question = 'What helps with this first step?'
    editor = page.get_by_role('textbox', name='Clarifier question (optional)')
    editor.fill(clarifying_question)
    button(page, 'Add clarifier').click()
    expect(page.locator('.terminal')).to_contain_text(clarifying_question)
    expect(editor).to_have_value('')
    main = verify_export(page, clarifying_question)
    view(page, 'Cards')
    expect(page.locator('.aperture img')).to_have_count(2)
    assert page.locator('.aperture img').evaluate_all('imgs => imgs.map(img => img.alt)') == [
        main['card'], main['clarifiers'][0]['card'],
    ]
    expect(page.locator('.clarifier-question')).to_have_text(clarifying_question)
    capture(page, output, '15-interactive-clarifier-390', full=True)
    view(page, 'Text')
    expect(page.locator('.terminal')).to_contain_text(clarifying_question)
    button(page, 'Hermathena').click()
    expect(page.locator('.st-key-hermathena_spread .aperture img')).to_have_count(2)
    copy_and_open_chatgpt(page)
    prompt = page.evaluate('navigator.clipboard.readText()')
    payload = json.loads(prompt.split('Revealed spread data (JSON):\n', 1)[1])
    assert len(payload['spreads'][0]['cards']) == 1
    assert payload['spreads'][0]['question'] == 'What shapes the next step?'
    assert payload['spreads'][0]['cards'][0]['clarifiers'][0]['question'] == clarifying_question
    assert '"remaining"' not in prompt and '"piles"' not in prompt
    button(page, 'Back to reading').click()
    button(page, 'Reveal card 2').click()
    expect(page.locator('.terminal')).to_contain_text('1 main card pending')
    button(page, 'Hermathena').click()
    page.get_by_text('Spanish', exact=True).click()
    verify_comparison(page, prompt)
    button(page, 'Back to reading').click()
    button(page, 'Reveal all 1').click()
    expect(page.locator('.terminal')).to_contain_text('03')
    expect(page.get_by_test_id('stApp')).to_have_attribute('data-test-script-state', 'notRunning')
    page.get_by_text('Ask a follow-up question', exact=True).click()
    page.get_by_role('textbox', name='Follow-up question (optional)').fill('What follows?')
    button(page, 'Add question').click()
    expect(page.locator('.terminal').last).to_contain_text('Follow-up to spread 1')
    button(page, 'Hermathena').click()
    expect(page.get_by_role('radio', name='Spanish')).to_be_checked()
    assert not off_origin, off_origin
    assert not errors, errors
    print(f'Mobile quick click to visible text (ms): {readings}; median {median(readings)}')


def verify_desktop(browser, url, output):
    page = browser.new_page(viewport={'width': 1440, 'height': 1000})
    page.add_init_script(
        "Object.defineProperty(navigator, 'clipboard', {get: () => undefined})")
    page.goto(url)
    expect(button(page, "Major Arcana · 3+3")).to_be_visible()
    capture(page, output, '07-home-desktop')
    button(page, 'Full Deck · 3+3').click()
    expect(page.locator('.terminal')).to_be_visible()
    capture(page, output, '09-quick-text-desktop')
    view(page, 'Cards')
    expect(page.locator('.aperture img')).to_have_count(6)
    capture(page, output, '08-illustrated-desktop')
    button(page, 'Hermathena').click()
    expect(page.get_by_role('heading', name='Hermathena')).to_be_visible()
    expect(page.locator('.st-key-hermathena_spread .aperture img')).to_have_count(6)
    capture(page, output, '10-hermathena-desktop')
    button(page, 'Copy & Open ChatGPT').click()
    field = page.get_by_role('textbox', name='Copy & Open ChatGPT text')
    expect(field).to_be_visible()
    assert field.evaluate('el => el.selectionEnd - el.selectionStart === el.value.length')
    expect(page.get_by_text('Use your device’s Copy command', exact=False)).to_be_visible()
    expect(page.get_by_role('link', name='Open ChatGPT')).to_have_attribute('href', 'https://chatgpt.com/')


def verify_webkit(browser, device, url, output):
    context = browser.new_context(**device)
    context.route('https://chatgpt.com/', lambda route: route.fulfill(body='ChatGPT destination'))
    page = context.new_page()
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(url)
    button(page, 'Full Deck · 3+3').wait_for()
    capture(page, output, '11-home-webkit-390')
    question = page.get_by_role('textbox', name='Question (optional)')
    question.fill('What should I pay attention to?')
    button(page, 'Full Deck · 3+3').tap()
    expect(page.locator('.terminal')).to_contain_text('What should I pay attention to?')
    view(page, 'Cards')
    expect(page.locator('.aperture img')).to_have_count(6)
    capture(page, output, '12-illustrated-webkit-390')
    button(page, 'Hermathena').tap()
    expect(page.get_by_role('heading', name='Hermathena')).to_be_visible()
    expect(page.locator('.st-key-hermathena_spread .aperture img')).to_have_count(6)
    capture(page, output, '13-hermathena-webkit-390')
    copy_and_open_chatgpt(page, touch=True)
    print('WebKit: direct touch copied the prompt and opened ChatGPT.')
    assert not errors, errors
    button(page, 'TAROT O’ MINE').tap()
    button(page, 'Full Deck · 5+10').tap()
    expect(page.locator('.terminal')).to_be_visible()
    view(page, 'Cards')
    expect(page.locator('.aperture img')).to_have_count(15)
    scroll_to_last_group(page)
    view(page, 'Text')
    expect(page.locator('.terminal')).to_be_visible()
    context.close()

    fallback = browser.new_context(**device)
    page = fallback.new_page()
    page.add_init_script("Object.defineProperty(navigator, 'clipboard', {get: () => undefined})")
    page.goto(url)
    button(page, 'Major Arcana · 3+3').tap()
    button(page, 'Hermathena').tap()
    button(page, 'Copy & Open ChatGPT').tap()
    field = page.get_by_role('textbox', name='Copy & Open ChatGPT text')
    expect(field).to_be_visible()
    assert field.evaluate('el => el.selectionEnd - el.selectionStart === el.value.length')
    expect(page.locator('.copy-primary [role=status]')).to_contain_text('Copy command')
    page.get_by_text('Spanish', exact=True).tap()
    page.get_by_text('Compare with additional context', exact=True).tap()
    expect(page.get_by_text('The comparison uses your last prepared prompt', exact=False)).to_be_visible()
    check_layout(page)
    fallback.close()


def verify_narrow(browser, device, url):
    narrow = dict(device, viewport={'width': 320, 'height': 640})
    with browser.new_context(**narrow) as context:
        page = context.new_page()
        page.goto(url)
        button(page, 'Major Arcana · 3+3').tap()
        expect(page.locator('.terminal')).to_be_visible()
        view(page, 'Cards')
        expect(page.locator('.aperture img')).to_have_count(6)
        check_layout(page)
        toolbar = page.locator('.st-key-reading_tools').bounding_box()
        for control in (button(page, 'Copy reading'), button(page, 'Hermathena')):
            bounds = control.bounding_box()
            assert bounds['height'] >= 44 and bounds['y'] + bounds['height'] <= toolbar['y'] + toolbar['height']
        button(page, 'Hermathena').tap()
        expect(page.get_by_role('heading', name='Hermathena')).to_be_visible()
        expect(page.locator('.st-key-hermathena_spread .aperture img')).to_have_count(6)
        check_layout(page)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', default='http://127.0.0.1:3000')
    parser.add_argument('--chromium', default='/usr/bin/chromium')
    parser.add_argument('--webkit', nargs='?', const='',
                        help='Run iPhone-size WebKit checks with an optional executable path')
    parser.add_argument('--output', type=Path, default=Path('docs/review'))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        mobile = pw.devices['iPhone 13'].copy()
        mobile.update(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
        if args.webkit is not None:
            with pw.webkit.launch(executable_path=args.webkit or None) as browser:
                verify_webkit(browser, mobile, args.url, args.output)
                verify_narrow(browser, mobile, args.url)
        else:
            with pw.chromium.launch(executable_path=args.chromium) as browser:
                verify_mobile(browser.new_context(**mobile), args.url, args.output)
                verify_desktop(browser, args.url, args.output)
                verify_narrow(browser, mobile, args.url)


if __name__ == '__main__':
    main()
