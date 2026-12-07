import threading
import time
from datetime import timedelta

from django.contrib.auth.models import User
from django.db import OperationalError, connection
from django.test import Client, TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from .models import Cinema, Hall, Movie, Showtime, Ticket


class ConcurrentBookingTest(TransactionTestCase):
    def setUp(self):
        movie = Movie.objects.create(
            title_en="Film", title_ru="Фильм", description_en="d", description_ru="о", duration=100, year=2020
        )
        cinema = Cinema.objects.create(name="C", city_en="A", city_ru="А", address_en="a", address_ru="а")
        hall = Hall.objects.create(cinema=cinema, name="1", rows_count=2, seats_per_row=3)
        self.showtime = Showtime.objects.create(
            movie=movie, hall=hall, starts_at=timezone.now() + timedelta(days=1), price=1000
        )
        self.seat = hall.seats.first()
        self.users = [User.objects.create_user(n, password="pass12345") for n in ("alice", "bob")]

    def test_two_users_same_seat_only_one_active_ticket(self):
        url = reverse('booking_confirm', args=[self.showtime.pk])
        clients = {}
        for user in self.users:
            client = Client()
            client.force_login(user)
            clients[user.username] = client

        start = threading.Event()
        results = {}

        def worker(name):
            try:
                start.wait(timeout=10) 
                for _ in range(10):
                    try:
                        response = clients[name].post(url, {'seats': [self.seat.id]})
                        results[name] = response.status_code
                        break
                    except OperationalError:
                        results[name] = 'locked'
                        time.sleep(0.2)
            finally:
                connection.close()

        threads = [threading.Thread(target=worker, args=(u.username,)) for u in self.users]
        for t in threads:
            t.start()
        start.set()
        for t in threads:
            t.join(timeout=30)

        active = Ticket.objects.filter(seat=self.seat, status__in=[Ticket.PENDING, Ticket.BOOKED])
        self.assertEqual(active.count(), 1, results)
