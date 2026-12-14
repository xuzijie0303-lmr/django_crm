from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Client, Contact, Deal, Task

User = get_user_model()


class CRMTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user("alice", password="pass12345")
        self.bob = User.objects.create_user("bob", password="pass12345")
        self.staff = User.objects.create_user(
            "staff", password="pass12345", is_staff=True
        )
        self.alice_client = Client.objects.create(
            name="ООО Альфа", company="Альфа", owner=self.alice
        )
        self.bob_client = Client.objects.create(
            name="ООО Бета", company="Бета", owner=self.bob
        )

    def test_anonymous_redirected_to_login(self):
        for name in ("home", "client-list", "contact-list", "deal-list", "task-list"):
            response = self.client.get(reverse(name))
            self.assertEqual(response.status_code, 302)
            self.assertIn("/accounts/login/", response.url)

    def test_user_sees_only_own_clients(self):
        self.client.force_login(self.alice)
        response = self.client.get(reverse("client-list"))
        self.assertContains(response, "ООО Альфа")
        self.assertNotContains(response, "ООО Бета")
        response = self.client.get(
            reverse("client-detail", args=[self.bob_client.pk])
        )
        self.assertEqual(response.status_code, 404)

    def test_staff_sees_all_clients(self):
        self.client.force_login(self.staff)
        response = self.client.get(reverse("client-list"))
        self.assertContains(response, "ООО Альфа")
        self.assertContains(response, "ООО Бета")

    def test_registration_creates_user(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "newuser",
                "password1": "Qwerty12345!",
                "password2": "Qwerty12345!",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username="newuser").exists())

    def test_login_page_available(self):
        self.assertEqual(self.client.get(reverse("login")).status_code, 200)
        response = self.client.post(
            reverse("login"),
            {"username": "alice", "password": "pass12345"},
        )
        self.assertEqual(response.status_code, 302)

    def test_full_crud_chain(self):
        self.client.force_login(self.alice)

        response = self.client.post(
            reverse("client-create"),
            {
                "name": "Иван Петров",
                "phone": "+7 900 000-00-00",
                "email": "ivan@example.com",
                "company": "ИП Петров",
                "status": "active",
            },
        )
        self.assertEqual(response.status_code, 302)
        client = Client.objects.get(name="Иван Петров")
        self.assertEqual(client.owner, self.alice)

        response = self.client.post(
            reverse("contact-create"),
            {
                "client": client.pk,
                "full_name": "Пётр Сидоров",
                "position": "Директор",
                "phone": "+7 900 111-11-11",
                "email": "petr@example.com",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Contact.objects.get(full_name="Пётр Сидоров").owner, self.alice)

        response = self.client.post(
            reverse("deal-create"),
            {
                "title": "Поставка оборудования",
                "client": client.pk,
                "amount": "150000.00",
                "stage": "new",
                "description": "Тестовая сделка",
            },
        )
        self.assertEqual(response.status_code, 302)
        deal = Deal.objects.get(title="Поставка оборудования")
        self.assertEqual(deal.owner, self.alice)

        response = self.client.post(
            reverse("task-create"),
            {
                "title": "Позвонить клиенту",
                "description": "Обсудить условия",
                "client": client.pk,
                "deal": deal.pk,
                "due_date": "2026-12-31",
                "priority": "high",
            },
        )
        self.assertEqual(response.status_code, 302)
        task = Task.objects.get(title="Позвонить клиенту")
        self.assertEqual(task.owner, self.alice)

        response = self.client.post(
            reverse("task-update", args=[task.pk]),
            {
                "title": "Позвонить клиенту",
                "description": "Обсудить условия",
                "client": client.pk,
                "deal": deal.pk,
                "due_date": "2026-12-31",
                "priority": "high",
                "is_done": "on",
            },
        )
        self.assertEqual(response.status_code, 302)
        task.refresh_from_db()
        self.assertTrue(task.is_done)

        contact = Contact.objects.get(full_name="Пётр Сидоров")
        for name, pk in (
            ("task-delete", task.pk),
            ("contact-delete", contact.pk),
            ("deal-delete", deal.pk),
            ("client-delete", client.pk),
        ):
            response = self.client.post(reverse(name, args=[pk]))
            self.assertEqual(response.status_code, 302)

    def test_foreign_objects_cannot_be_changed(self):
        self.client.force_login(self.alice)
        for name in ("client-update", "client-delete"):
            response = self.client.get(reverse(name, args=[self.bob_client.pk]))
            self.assertEqual(response.status_code, 404)
        bob_deal = Deal.objects.create(
            title="Сделка Боба", client=self.bob_client, owner=self.bob
        )
        self.assertEqual(
            self.client.get(reverse("deal-detail", args=[bob_deal.pk])).status_code,
            404,
        )
