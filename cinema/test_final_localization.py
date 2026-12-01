from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils.translation import override, gettext
from cinema.models import Cinema, Genre, Ticket
from panel.forms import CinemaForm


class FinalLocalizationTests(TestCase):
    def set_language(self, language):
        self.client.post(reverse("set_language"), {"language": language, "next": "/"})

    def test_cinema_kazakh_fields_and_fallback(self):
        cinema = Cinema(name="Demo", city_en="Almaty", city_ru="Алматы", city_kk="Алматы", address_en="Abay Ave", address_ru="пр. Абая", address_kk="Абай даңғылы")
        with override("kk"):
            self.assertEqual(cinema.address, "Абай даңғылы")
            cinema.address_kk = ""
            self.assertEqual(cinema.address, "пр. Абая")
        with override("en"):
            self.assertEqual(cinema.address, "Abay Ave")
        self.assertIn("city_kk", CinemaForm().fields)
        self.assertIn("address_kk", CinemaForm().fields)

    def test_genres_panel_shows_kazakh_column(self):
        Genre.objects.create(name_en="Comedy", name_ru="Комедия", name_kk="Күлкілі жанр")
        self.client.force_login(User.objects.create_superuser("localization-admin", "test@example.com", "SafePass123!"))
        self.set_language("kk")
        response = self.client.get(reverse("panel_list", args=["genres"]))
        self.assertContains(response, "Атауы (қазақша)")
        self.assertContains(response, "Күлкілі жанр")

    def test_ticket_status_translations(self):
        for language, pending, refunded in [("ru", "Ожидает оплаты", "Возвращено"), ("kk", "Төлем күтілуде", "Қайтарылды")]:
            with override(language):
                self.assertEqual(Ticket(status=Ticket.PENDING).get_status_display(), pending)
                self.assertEqual(Ticket(status=Ticket.REFUNDED).get_status_display(), refunded)
                self.assertNotEqual(gettext("Account created successfully."), "Account created successfully.")

    def test_profile_pages_in_kazakh(self):
        self.client.force_login(User.objects.create_user("localized-profile", password="SafePass123!"))
        self.set_language("kk")
        for name, text in [("profile", "Менің профилім"), ("edit_profile", "Профильді өзгерту"), ("delete_account", "Аккаунтты өшіру")]:
            self.assertContains(self.client.get(reverse(name)), text)
