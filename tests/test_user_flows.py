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
    refund_ticket(page, ticket)

    refunded = page.locator("article.ticket", has=page.get_by_role("heading", name="Qudiret"))
    expect(page.get_by_role("heading", name="Refunded tickets")).to_be_visible()
    expect(refunded.locator(".tag")).to_have_text("Refunded")
    expect(refunded.get_by_role("button", name="Refund ticket")).to_have_count(0)
    expect(refunded.locator(".ticket-qr-details")).to_have_count(0)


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
