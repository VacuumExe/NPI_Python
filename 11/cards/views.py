from django.core.paginator import Paginator
from django.shortcuts import render, redirect
from .forms import CardForm
from .models import Card


def index(request):
    cards = Card.objects.all()
    page = Paginator(cards, 1).get_page(request.GET.get("page"))
    card = page.object_list.first()
    return render(request, "cards/index.html", {
        "card": card, "page": page
    })


def add_card(request):
    if request.method == "POST":
        form = CardForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("index")
    else:
        form = CardForm()
    return render(request, "cards/add.html", {"form": form})
