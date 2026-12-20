"""Run against the Streamlit server. Requires Playwright and local Chromium."""
import argparse
import json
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
    images = page.locator('.aperture img, .hermathena-pair img')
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


def verify_mobile(context, url, output):
    context.grant_permissions(['clipboard-read', 'clipboard-write'])
    page = context.new_page()
    off_origin = []
    errors = []
    page.on('request', lambda request: off_origin.append(request.url)
            if not request.url.startswith((url, 'data:', 'blob:')) else None)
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
            assert all(name in text for name in page.locator('.aperture img').evaluate_all(
                'imgs => imgs.map(img => img.alt)'))
            capture(page, output, '03-illustrated-3-plus-3-390')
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
            button(page, 'Hermathena').click()
            expect(page.get_by_role('heading', name='Hermathena')).to_be_visible()
            capture(page, output, '06-hermathena-390')
            button(page, 'Copy for ChatGPT').click()
            expect(page.locator('.copy-primary [role=status]')).to_have_text('Copied.')
            prompt = page.evaluate('navigator.clipboard.readText()')
            payload = json.loads(prompt.split('Revealed spread data (JSON):\n', 1)[1])
            assert payload['language'] == 'English'
            assert len(payload['spreads'][0]['cards']) == 5
            expect(page.get_by_role('link', name='Open ChatGPT')).to_have_attribute('href', 'https://chatgpt.com/')
            button(page, 'Back to reading').click()
            expect(page.locator('.aperture img')).to_have_count(15)
        button(page, 'TAROT O’ MINE').click()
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
    button(page, 'TAROT O’ MINE').click()
    expect(question).to_have_value('')
    expect(page.locator('summary').get_by_text('History for this visit').first).to_be_visible()

    button(page, 'Interactive Reading').click()
    page.get_by_role('heading', name='Interactive Reading').wait_for()
    page.get_by_text('Minor Arcana', exact=True).click()
    setup_question = page.get_by_role('textbox', name='Question (optional)').and_(page.locator('textarea'))
    setup_question.fill('What shapes the next step?')
    page.get_by_text('Manual', exact=True).click()
    button(page, 'Shuffle & Cut').click()
    page.get_by_role('button').filter(has_text='Pile 1 ·').click()
    expect(button(page, 'Hermathena')).to_have_count(0)
    button(page, 'Reveal card 1').click()
    expect(page.locator('.terminal')).to_contain_text('2 main cards pending')
    capture(page, output, '05-interactive-reveal-390')
    button(page, 'Hermathena').click()
    button(page, 'Copy for ChatGPT').click()
    expect(page.locator('.copy-primary [role=status]')).to_have_text('Copied.')
    prompt = page.evaluate('navigator.clipboard.readText()')
    payload = json.loads(prompt.split('Revealed spread data (JSON):\n', 1)[1])
    assert len(payload['spreads'][0]['cards']) == 1
    assert payload['spreads'][0]['question'] == 'What shapes the next step?'
    assert '"remaining"' not in prompt and '"piles"' not in prompt
    button(page, 'Back to reading').click()
    button(page, 'Reveal all 2').click()
    expect(page.locator('.terminal')).to_contain_text('03')
    page.get_by_text('Ask a follow-up question', exact=True).click()
    page.get_by_role('textbox', name='Follow-up question (optional)').fill('What follows?')
    button(page, 'Add question').click()
    expect(page.locator('.terminal').last).to_contain_text('Follow-up to spread 1')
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
    capture(page, output, '10-hermathena-desktop')
    button(page, 'Copy for ChatGPT').click()
    field = page.get_by_role('textbox', name='Copy for ChatGPT text')
    expect(field).to_be_visible()
    assert field.evaluate('el => el.selectionEnd - el.selectionStart === el.value.length')
    expect(page.get_by_text('Use your device’s Copy command', exact=False)).to_be_visible()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', default='http://127.0.0.1:3000')
    parser.add_argument('--chromium', default='/usr/bin/chromium')
    parser.add_argument('--output', type=Path, default=Path('docs/review'))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chromium)
        mobile = pw.devices['iPhone 13'].copy()
        mobile.update(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
        verify_mobile(browser.new_context(**mobile), args.url, args.output)
        verify_desktop(browser, args.url, args.output)
        browser.close()


if __name__ == '__main__':
    main()
