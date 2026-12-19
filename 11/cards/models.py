from django.db import models


class Card(models.Model):
    question = models.CharField("Вопрос", max_length=250)
    answer = models.TextField("Ответ")

    def __str__(self):
        return self.question

    class Meta:
        ordering = ["id"]
        verbose_name = "карточка"
        verbose_name_plural = "карточки"
