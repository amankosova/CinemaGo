"""Browser coverage for ticket, profile, and admin user flows."""

import os
import re
import socket
import subprocess
import sys
import time
import urllib.request
import uuid
from pathlib import Path

import pytest
from playwright.sync_api import expect, sync_playwright

from test_frontend import login, page


ROOT = Path(__file__).resolve().parent.parent
ADMIN_USER = "flow_admin"
ADMIN_PASS = "FlowAdmin!2026x9"
USER_PASS = "FlowUser!2026x9"


@pytest.fixture(scope="session")
def browser(request):
    """Share the original suite's browser when both files are collected."""
    frontend_path = ROOT / "tests" / "test_frontend.py"
    for item in request.session.items:
        if item.path != frontend_path:
            continue
        # The original fixture is module-local. Use its session cache so that
        # Playwright's sync event loop is started only once in a combined run.
        fixturedef = item._fixtureinfo.name2fixturedefs["browser"][-1]
        if fixturedef.cached_result is None:
            fixturedef.execute(request)
        yield fixturedef.cached_result[0]
        return

    with sync_playwright() as playwright:
        instance = playwright.chromium.launch(
            headless=os.environ.get("HEADED") != "1",
            slow_mo=int(os.environ.get("SLOWMO", "0")),
        )
        yield instance
        instance.close()


@pytest.fixture(scope="session")
def base_url(tmp_path_factory):
    """Run the existing browser fixtures against a separate seeded database."""
    db_file = tmp_path_factory.mktemp("user_flows_db") / "user_flows.sqlite3"
    settings_dir = tmp_path_factory.mktemp("user_flows_settings")
    (settings_dir / "cinemago_user_flows_settings.py").write_text(
        "from config.settings import *\n"
        "import os\n"
        "DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', "
        "'NAME': os.environ['CINEMAGO_TEST_DB']}}\n"
        "MEDIA_ROOT = os.environ['CINEMAGO_TEST_MEDIA']\n",
        encoding="utf-8",
    )
    env = {
        **os.environ,
        "PYTHONPATH": str(settings_dir) + os.pathsep + str(ROOT) + os.pathsep + os.environ.get("PYTHONPATH", ""),
        "CINEMAGO_TEST_MEDIA": str(tmp_path_factory.mktemp("user_flows_media")),
        "DJANGO_SETTINGS_MODULE": "cinemago_user_flows_settings",
        "CINEMAGO_TEST_DB": str(db_file),
        "PYTHONIOENCODING": "utf-8",
    }

    def manage(*args):
        subprocess.run(
            [sys.executable, "manage.py", *args],
            cwd=ROOT, env=env, check=True, capture_output=True,
        )

    manage("migrate", "--noinput")
    manage("seed_cinemago")
    manage(
        "shell", "-c",
        "from django.contrib.auth.models import User;"
        f"User.objects.create_superuser('{ADMIN_USER}', 'flow_admin@example.com', '{ADMIN_PASS}')",
    )

    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    log = open(tmp_path_factory.mktemp("user_flows_log") / "server.log", "w+", encoding="utf-8")
    server = subprocess.Popen(
        [sys.executable, "manage.py", "runserver", f"127.0.0.1:{port}", "--noreload"],
        cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT,
    )
    url = f"http://127.0.0.1:{port}"
    try:
        for _ in range(120):
            try:
                urllib.request.urlopen(url + "/", timeout=2)
                break
            except Exception:
                if server.poll() is not None:
                    log.seek(0)
                    raise RuntimeError("Django server did not start:\n" + log.read())
                time.sleep(0.5)
        else:
            raise RuntimeError("Django server start timeout")
        yield url
    finally:
        server.terminate()
        try:
            server.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server.kill()
        log.close()


def register_user(page):
    username = "flow_" + uuid.uuid4().hex[:10]
    page.goto("/accounts/register/")
    page.locator("#id_username").fill(username)
    page.locator("#id_email").fill(f"{username}@example.com")
    page.locator("#id_password1").fill(USER_PASS)
    page.locator("#id_password2").fill(USER_PASS)
    page.locator("main form button[type=submit]").click()
    expect(page).to_have_url(re.compile(r"/$"))
    return username


def pay_for_seat(page, movie, seat="A1"):
    open_movie_seat_map(page, movie)
    page.locator(f'label.seat[title="{seat}"]').click()
    page.locator("#continue").click()
    expect(page).to_have_url(re.compile(r"/checkout/[0-9a-f-]{36}/$"))
    page.locator("#pay-submit").click()
    expect(page).to_have_url(re.compile(r"/my-tickets/$"))
    ticket = page.locator("article.ticket", has=page.get_by_role("heading", name=movie))
    expect(ticket.locator(".seat-big")).to_have_text(seat)
    expect(ticket.locator(".tag.ok")).to_have_text("Paid")
    return ticket


def open_movie_seat_map(page, movie):
    page.goto("/movies/")
    tile = page.locator(".poster-tile", has=page.locator(".poster-title", has_text=movie)).first
    page.goto(tile.get_attribute("href"))
    expect(page.locator("h1")).to_have_text(movie)
    page.locator("a.time-btn").first.click()
    expect(page).to_have_url(re.compile(r"/showtimes/\d+/seats/"))


def refund_ticket(page, ticket):
    page.once("dialog", lambda dialog: dialog.accept())
    ticket.get_by_role("button", name="Refund ticket").click()
    expect(page).to_have_url(re.compile(r"/my-tickets/$"))


def test_refund_paid_ticket(page):
    register_user(page)
    ticket = pay_for_seat(page, "Qudiret")
    badge = ticket.locator(".tag.ok")
    refund = ticket.get_by_role("button", name="Refund ticket")
    expect(ticket.locator(":scope > form")).to_have_count(0)
    expect(ticket.locator(".ticket-main form")).to_have_attribute("method", "post")
    expect(ticket.locator(".ticket-main input[name=csrfmiddlewaretoken]")).to_have_count(1)
    for width in (1440, 390, 320):
        page.set_viewport_size({"width": width, "height": 760})
        badge_box = badge.bounding_box()
        refund_box = refund.bounding_box()
        assert badge_box["y"] + badge_box["height"] / 2 == pytest.approx(
            refund_box["y"] + refund_box["height"] / 2, abs=1
        )
        assert refund_box["x"] + refund_box["width"] <= badge_box["x"]
        if width == 1440:
            assert ticket.locator(".ticket-stub").bounding_box()["height"] == ticket.bounding_box()["height"]

    page.once("dialog", lambda dialog: dialog.dismiss())
    refund.click()
    expect(badge).to_have_text("Paid")
    refund_ticket(page, ticket)

    refunded = page.locator("article.ticket", has=page.get_by_role("heading", name="Qudiret"))
    expect(page.get_by_role("heading", name="Refunded tickets")).to_be_visible()
    expect(refunded.locator(".tag")).to_have_text("Refunded")
    expect(refunded.get_by_role("button", name="Refund ticket")).to_have_count(0)
    expect(refunded.get_by_role("button", name="Show ticket QR")).to_have_count(0)
    expect(page.locator(".cg-ticket-modal")).to_have_count(0)


def test_ticket_qr_dialog_on_desktop_and_mobile(page):
    register_user(page)
    first = pay_for_seat(page, "Qudiret", "A2")
    second = pay_for_seat(page, "Bauyr", "A3")
    page.emulate_media(reduced_motion="reduce")
    for width, height in [(1280, 900), (390, 420)]:
        page.set_viewport_size({"width": width, "height": height})
        for card, movie, seat in [(first, "Qudiret", "A2"), (second, "Bauyr", "A3")]:
            trigger = card.get_by_role("button", name="Show ticket QR")
            trigger.scroll_into_view_if_needed()
            before = card.bounding_box()
            trigger.click()
            dialog = page.get_by_role("dialog", name="Ticket QR", exact=True)
            expect(dialog).to_have_attribute("id", trigger.get_attribute("aria-controls"))
            expect(dialog.get_by_role("heading", name=movie)).to_be_visible()
            expect(dialog.locator("dd", has_text=re.compile(f"^{seat}$"))).to_be_visible()
            expect(dialog.locator("dd", has_text=card.locator(".ticket-code").inner_text())).to_be_visible()
            expect(dialog.locator("dd", has_text="Paid")).to_be_visible()
            close = dialog.get_by_role("button", name="Close")
            expect(close).to_be_focused()
            expect(page.locator("html")).to_have_css("overflow", "hidden")
            assert card.bounding_box() == before

            qr = dialog.get_by_role("img")
            page.wait_for_function(
                "img => img.complete && img.naturalWidth > 0", arg=qr.element_handle()
            )
            expect(qr).to_have_css("object-fit", "contain")
            expect(qr).to_have_css("aspect-ratio", "1 / 1")
            image_box = qr.bounding_box()
            assert image_box["width"] == pytest.approx(image_box["height"])
            bounds = dialog.bounding_box()
            assert bounds["width"] == pytest.approx(min(440, width * .92), abs=1)
            assert bounds["height"] <= height * .9 + 1

            if width == 1280:
                page.keyboard.press("Escape")
            else:
                assert dialog.evaluate("el => el.scrollHeight > el.clientHeight")
                page.mouse.click(2, 2)
            expect(dialog).to_have_count(0)
            expect(trigger).to_be_focused()
            expect(page.locator("html")).not_to_have_css("overflow", "hidden")

    second.get_by_role("button", name="Show ticket QR").click()
    page.get_by_role("dialog").get_by_role("button", name="Close").click()
    expect(page.get_by_role("dialog")).to_have_count(0)


def test_rebook_refunded_seat_as_another_user(page):
    register_user(page)
    ticket = pay_for_seat(page, "Bauyr")
    refund_ticket(page, ticket)
    page.get_by_role("button", name="Log out").click()

    register_user(page)
    open_movie_seat_map(page, "Bauyr")
    expect(page.locator('label.seat[title="A1"]')).to_be_visible()
    page.locator('label.seat[title="A1"]').click()
    page.locator("#continue").click()
    expect(page).to_have_url(re.compile(r"/checkout/[0-9a-f-]{36}/$"))
    page.locator("#pay-submit").click()
    expect(page).to_have_url(re.compile(r"/my-tickets/$"))
    ticket = page.locator("article.ticket", has=page.get_by_role("heading", name="Bauyr"))
    expect(ticket.locator(".seat-big")).to_have_text("A1")
    expect(ticket.locator(".tag.ok")).to_have_text("Paid")


def test_edit_profile_persists(page):
    username = register_user(page)
    email = f"updated_{username}@example.com"
    page.goto("/accounts/profile/")
    page.get_by_role("link", name="Edit Profile").click()
    page.locator("#id_first_name").fill("Flow")
    page.locator("#id_last_name").fill("Tester")
    page.locator("#id_email").fill(email)
    page.get_by_role("button", name="Save Changes").click()
    expect(page).to_have_url(re.compile(r"/accounts/profile/$"))
    expect(page.locator("body")).to_contain_text("Profile updated successfully.")
    page.reload()
    expect(page.locator(".my-profile-info")).to_contain_text(email)
    page.get_by_role("link", name="Edit Profile").click()
    expect(page.locator("#id_first_name")).to_have_value("Flow")
    expect(page.locator("#id_last_name")).to_have_value("Tester")
    expect(page.locator("#id_email")).to_have_value(email)


def test_admin_access_requires_superuser(page):
    register_user(page)
    response = page.goto("/panel/")
    assert response.status == 403
    expect(page.get_by_role("heading", name="This page is for staff only")).to_be_visible()
    page.get_by_role("button", name="Log out").click()

    login(page, ADMIN_USER, ADMIN_PASS)
    page.goto("/panel/")
    expect(page.get_by_role("heading", name="Overview")).to_be_visible()


def test_admin_genre_create_edit_delete(page):
    login(page, ADMIN_USER, ADMIN_PASS)
    genre = "AAA Flow " + uuid.uuid4().hex[:8]
    edited = genre + " Edited"
    page.goto("/panel/genres/")
    page.get_by_role("link", name="Add new").click()
    page.locator("#id_name_en").fill(genre)
    page.locator("#id_name_ru").fill(genre)
    page.locator("#id_name_kk").fill(genre)
    page.get_by_role("button", name="Save").click()
    expect(page).to_have_url(re.compile(r"/panel/genres/$"))
    row = page.locator("table.data tbody tr", has_text=genre)
    expect(row).to_have_count(1)

    row.get_by_role("link", name="Edit").click()
    page.locator("#id_name_en").fill(edited)
    page.get_by_role("button", name="Save").click()
    expect(page).to_have_url(re.compile(r"/panel/genres/$"))
    row = page.locator("table.data tbody tr", has_text=edited)
    expect(row).to_have_count(1)

    row.get_by_role("link", name="Delete").click()
    expect(page.get_by_text("Are you sure you want to delete this item?")).to_be_visible()
    page.get_by_role("button", name="Yes, delete").click()
    expect(page).to_have_url(re.compile(r"/panel/genres/$"))
    expect(page.locator("table.data tbody tr", has_text=edited)).to_have_count(0)


def test_responsive_pages_in_all_languages(page, browser, base_url):
    guest_context = browser.new_context(base_url=base_url, locale="en-US")
    guest = guest_context.new_page()
    try:
        audit_responsive_pages(page, guest, base_url)
    finally:
        guest_context.close()


def audit_responsive_pages(page, guest, base_url):
    localized_labels = {
        "en": ("Movie trailer", "Demo QR", "Ticket QR", "Time expired"),
        "ru": ("Трейлер фильма", "Демо QR", "QR-код билета", "Время вышло"),
        "kk": ("Фильм трейлері", "Демо QR", "Билеттің QR-коды", "Уақыт аяқталды"),
    }
    for tab in (page, guest):
        tab.emulate_media(reduced_motion="reduce")
        tab.route(re.compile(r"^https://"), lambda route: route.abort())

    login(page, ADMIN_USER, ADMIN_PASS)
    pay_for_seat(page, "Qudiret", "A4")
    open_movie_seat_map(page, "Bauyr")
    seats_url = page.url
    movie = page.locator(".summary h3").inner_text()
    page.locator('label.seat[title="A4"]').click()
    page.locator("#continue").click()
    expect(page).to_have_url(re.compile(r"/checkout/"))
    checkout_url = page.url
    page.goto("/movies/")
    movie_url = page.locator(".poster-tile", has=page.locator(".poster-title", has_text=movie)).first.get_attribute("href")

    errors = []

    def check(tab, name):
        violations = tab.evaluate("""() => {
            const width = document.documentElement.clientWidth;
            const problems = [];
            if (document.documentElement.scrollWidth > width + 1) {
                problems.push('page overflow: ' + document.documentElement.scrollWidth);
            }
            const elements = document.querySelectorAll(
                '.header-row .user-box, .lang-switch, .movie-filters, .movie-filter-actions, .poster-meta, ' +
                '.movie-preview, .cinema-home-card, .auth-wrap, .auth-wrap input:not([type=hidden]), ' +
                '.trailer-play-button, .cg-modal[open], .cg-video-frame, .payment-choice, .qr-wrapper img, ' +
                '.countdown-panel, .summary, .checkout-summary, .my-profile-top, .field, .panel-top'
            );
            for (const el of elements) {
                const rect = el.getBoundingClientRect();
                if (!rect.width || !rect.height || !el.checkVisibility()) continue;
                if (rect.left < -1 || rect.right > width + 1 || el.scrollWidth > el.clientWidth + 1) {
                    problems.push(el.className + ': ' + Math.round(rect.left) + '..' +
                        Math.round(rect.right) + ', content ' + el.scrollWidth + '/' + el.clientWidth);
                }
            }
            const image = document.querySelector('#qr-panel:not([hidden]) img');
            if (image && Math.abs(image.width - image.height) > 1) problems.push('checkout QR distorted');
            const trailer = document.querySelector('.trailer-play-button');
            if (trailer) {
                const poster = document.querySelector('.movie-poster-wrap .poster-img').getBoundingClientRect();
                const button = trailer.getBoundingClientRect();
                if (Math.abs((button.left + button.right) - (poster.left + poster.right)) > 2) {
                    problems.push('trailer button off-center on poster');
                }
            }
            const hall = document.querySelector('.hall-box');
            const legend = hall?.querySelector('.legend');
            if (hall && legend && hall.scrollWidth > hall.clientWidth + 1) {
                problems.push('scrolling the seats also moves the legend');
            }
            const sort = document.querySelector('select[name="sort"]');
            if (sort && sort.value === 'duration_long') {
                const style = getComputedStyle(sort);
                const canvas = document.createElement('canvas').getContext('2d');
                canvas.font = style.font;
                const labelWidth = canvas.measureText(sort.selectedOptions[0].textContent.trim()).width;
                const available = sort.clientWidth - parseFloat(style.paddingLeft) -
                    parseFloat(style.paddingRight) - 16;
                if (labelWidth > available + 1) problems.push('selected sort label clipped');
            }
            return problems;
        }""")
        if violations:
            errors.append(f"{language}/{width}/{name}: {', '.join(violations)}")

    for width in (320, 375, 390, 430, 768, 1024, 1440):
        for tab in (page, guest):
            tab.set_viewport_size({"width": width, "height": 760})
        for language in ("en", "ru", "kk"):
            trailer_label, payment_label, ticket_label, expired_label = localized_labels[language]
            for tab in (page, guest):
                tab.context.add_cookies([{"name": "django_language", "value": language, "url": base_url}])

            for url, name in [
                ("/", "home"), ("/movies/", "catalogue"),
                ("/movies/?q=bauyr&sort=duration_long", "search and sort"),
                (movie_url, "details and showtimes"), (seats_url, "seats"),
                (checkout_url, "checkout"), ("/my-tickets/", "tickets"),
                ("/accounts/profile/", "profile"), ("/accounts/profile/edit/", "edit profile"),
                ("/panel/", "admin dashboard"), ("/panel/movies/", "admin table"),
                ("/panel/movies/new/", "admin form"),
            ]:
                assert page.goto(url, wait_until="domcontentloaded").ok
                expect(page.locator("html")).to_have_attribute("lang", language)
                check(page, name)
                if name == "home":
                    toggle = page.locator(".mobile-nav-toggle")
                    if toggle.is_visible():
                        toggle.click()
                    language_toggle = page.locator(".lang-menu summary")
                    language_toggle.click()
                    choice = page.locator(".lang-switch button[aria-pressed=true]")
                    expect(choice).to_be_visible()
                    check(page, "open navigation and language menu")
                    choice.focus()
                    page.keyboard.press("Escape")
                    expect(language_toggle).to_be_focused()
                    if toggle.is_visible():
                        page.keyboard.press("Escape")
                        expect(toggle).to_be_focused()
                        expect(toggle).to_have_attribute("aria-expanded", "false")
                    else:
                        card = page.locator(".home-poster-grid .movie-card").nth(1 if width == 1024 else 3)
                        card.locator(".poster-tile").focus()
                        expect(card.locator(".movie-preview")).to_be_visible()
                        check(page, "home poster preview")
                elif name == "catalogue" and width >= 1024:
                    card = page.locator(".poster-grid .movie-card").nth(3 if width == 1024 else 4)
                    card.locator(".poster-tile").focus()
                    expect(card.locator(".movie-preview")).to_be_visible()
                    check(page, "catalogue poster preview")
                elif name == "details and showtimes":
                    expect(page.locator(".time-btn").first).to_be_visible()
                    page.locator("[data-trailer-open]").click()
                    iframe = page.locator(".cg-video-frame iframe")
                    expect(iframe).to_be_visible()
                    expect(iframe).to_have_attribute("title", trailer_label)
                    check(page, "trailer")
                    page.keyboard.press("Escape")
                    expect(page.locator(".cg-trailer-modal")).not_to_be_visible()
                elif name == "seats":
                    seat = page.locator("label.seat").last
                    viewport = page.locator(".seat-viewport")
                    legend_x = page.locator(".legend").bounding_box()["x"]
                    seat.click()
                    expect(page.locator("#chosen")).to_have_text(seat.get_attribute("title"))
                    expect(page.locator("#continue")).to_be_enabled()
                    if width <= 390:
                        assert viewport.evaluate("el => el.scrollLeft") > 0
                        assert page.locator(".legend").bounding_box()["x"] == legend_x
                    check(page, "seat selected")
                elif name == "checkout":
                    expect(page.locator("#checkout-clock")).to_have_text(re.compile(r"^\d{2}:\d{2}$"))
                    expect(page.locator(".countdown-panel")).to_have_attribute("data-expired-text", expired_label)
                    expect(page.locator(".payment-choice[data-method=qr] small")).to_have_text(f"CinemaGo · {payment_label}")
                    page.locator(".payment-choice[data-method=qr]").click()
                    expect(page.locator("#qr-panel img")).to_be_visible()
                    check(page, "checkout QR")
                elif name == "tickets":
                    page.locator("[data-ticket-qr-open]").click()
                    expect(page.get_by_role("dialog", name=ticket_label, exact=True)).to_be_visible()
                    check(page, "ticket QR")
                    page.keyboard.press("Escape")
                elif name == "admin table" and width <= 768:
                    table = page.locator(".table-wrap")
                    table.focus()
                    expect(table).to_be_focused()
                    if width <= 430:
                        table.press("ArrowRight")
                        page.wait_for_function("el => el.scrollLeft > 0", arg=table.element_handle())

            for url in ("/accounts/login/", "/accounts/register/", "/accounts/password/reset/"):
                assert guest.goto(url, wait_until="domcontentloaded").ok
                expect(guest.locator("html")).to_have_attribute("lang", language)
                check(guest, url)

    assert not errors, "\n" + "\n".join(errors)

    # Advance only the browser clock. The server's test reservation stays intact.
    page.clock.install()
    page.goto(checkout_url)
    page.clock.fast_forward("10:01")
    expect(page.locator("#checkout-clock")).to_have_text(localized_labels["kk"][3])
    expect(page.locator("#pay-submit")).to_be_disabled()
