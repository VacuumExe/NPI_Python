from django.db import migrations


def add_cards(apps, schema_editor):
    Card = apps.get_model("cards", "Card")
    items = [
        ("Как создать список в Python?", "Использовать квадратные скобки: [1, 2, 3]."),
        ("Что делает len()?", "Возвращает количество элементов объекта."),
        ("Для чего нужен цикл for?", "Для перебора элементов последовательности."),
        ("Как объявить функцию?", "Использовать ключевое слово def."),
        ("Что такое словарь?", "Коллекция пар ключ — значение."),
    ]
    for question, answer in items:
        Card.objects.create(question=question, answer=answer)


class Migration(migrations.Migration):
    dependencies = [("cards", "0001_initial")]
    operations = [migrations.RunPython(add_cards, migrations.RunPython.noop)]
