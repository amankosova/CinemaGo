from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase
from django.urls import reverse
from django.utils.translation import override, gettext
from cinema.models import Cinema, Genre, Movie, Ticket
from panel.forms import CinemaForm, MovieForm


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

    def test_password_reset_email_uses_request_language(self):
        user = User.objects.create_user("recovery", email="recovery@example.com", password="ExamplePass23!")
        for language, subject, greeting in [
            ("ru", "Восстановление пароля CinemaGo", "Здравствуйте, recovery!"),
            ("kk", "CinemaGo құпиясөзін қалпына келтіру", "Сәлеметсіз бе, recovery!"),
        ]:
            with self.subTest(language=language):
                self.set_language(language)
                response = self.client.post(reverse("password_reset"), {"email": user.email})
                self.assertRedirects(response, reverse("password_reset_done"))
                self.assertEqual(mail.outbox[-1].subject, subject)
                self.assertIn(greeting, mail.outbox[-1].body)
                self.assertRegex(mail.outbox[-1].body, r"/accounts/password/reset/[^/]+/[^/]+/")

    def test_kazakh_registration_help_and_validation(self):
        self.set_language("kk")
        url = reverse("register")
        self.assertContains(self.client.get(url), "Құпиясөз кемінде 8 таңбадан тұруы керек.")
        data = {"username": "newuser", "email": "test@example.com", "password1": "abc", "password2": "abc"}
        response = self.client.post(url, data)
        self.assertContains(response, "Құпиясөз тым қысқа.")
        data["password2"] = "different"
        self.assertContains(self.client.post(url, data), "Екі құпиясөз бірдей емес.")

    def test_metadata_form_and_interpolated_messages_in_kazakh(self):
        with override("kk"):
            movie = Movie(country="США, Великобритания, Custom")
            self.assertEqual(movie.country_display, "АҚШ, Ұлыбритания, Custom")
            self.assertEqual(movie.country, "США, Великобритания, Custom")
            self.assertEqual(MovieForm().fields["genres"].label, "Жанрлар")
            self.assertEqual(gettext("You can book up to %(max)s seats at once.") % {"max": 6},
                             "Бір ретте 6 орынға дейін брондауға болады.")
            self.assertEqual(gettext("Warning: %(count)s active booking(s) will be deleted too.") % {"count": 2},
                             "Ескерту: 2 белсенді бронь да жойылады.")
