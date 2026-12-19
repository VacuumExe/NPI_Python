from django.test import TestCase
from django.urls import reverse
from .models import Card


class CardTests(TestCase):
    def test_list_and_navigation(self):
        first = Card.objects.first()
        second = Card.objects.all()[1]
        response = self.client.get(reverse("index"))
        self.assertContains(response, first.question)
        self.assertContains(response, "Показать ответ")
        response = self.client.get(reverse("index"), {"page": 2})
        self.assertContains(response, second.question)

    def test_create_card(self):
        response = self.client.post(reverse("add_card"), {
            "question": "Что такое tuple?", "answer": "Кортеж"
        })
        self.assertRedirects(response, reverse("index"))
        self.assertTrue(Card.objects.filter(question="Что такое tuple?").exists())

    def test_invalid_card(self):
        count = Card.objects.count()
        response = self.client.post(reverse("add_card"), {
            "question": "", "answer": ""
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Card.objects.count(), count)
