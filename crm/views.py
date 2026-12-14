from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import ClientForm, ContactForm, DealForm, TaskForm
from .models import Client, Contact, Deal, Task


# ---------------------------------------------------------------------------
# Вспомогательные функции
# ---------------------------------------------------------------------------

def visible_objects(model, user):
    """Записи, доступные пользователю: свои, а для staff — все."""
    if user.is_staff:
        return model.objects.all()
    return model.objects.filter(owner=user)


def get_visible_object_or_404(model, user, pk):
    return get_object_or_404(visible_objects(model, user), pk=pk)


def register(request):
    """Регистрация нового пользователя."""
    if request.user.is_authenticated:
        return redirect("home")
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Регистрация выполнена. Войдите в систему.")
            return redirect("login")
    else:
        form = UserCreationForm()
    return render(request, "registration/register.html", {"form": form})


# ---------------------------------------------------------------------------
# Главная страница
# ---------------------------------------------------------------------------

@login_required
def home(request):
    clients = visible_objects(Client, request.user)
    deals = visible_objects(Deal, request.user)
    tasks = visible_objects(Task, request.user)
    context = {
        "clients_count": clients.count(),
        "contacts_count": visible_objects(Contact, request.user).count(),
        "deals_count": deals.count(),
        "tasks_count": tasks.count(),
        "open_tasks_count": tasks.filter(is_done=False).count(),
        "deals_total": deals.aggregate(total=Sum("amount"))["total"] or 0,
        "upcoming_tasks": tasks.filter(is_done=False).select_related(
            "client"
        ).order_by("due_date")[:5],
    }
    return render(request, "crm/home.html", context)


# ---------------------------------------------------------------------------
# Клиенты
# ---------------------------------------------------------------------------

@login_required
def client_list(request):
    clients = visible_objects(Client, request.user)
    query = request.GET.get("q", "").strip()
    if query:
        clients = clients.filter(
            Q(name__icontains=query)
            | Q(company__icontains=query)
            | Q(email__icontains=query)
            | Q(phone__icontains=query)
        )
    return render(request, "crm/client_list.html", {"clients": clients, "query": query})


@login_required
def client_create(request):
    if request.method == "POST":
        form = ClientForm(request.POST)
        if form.is_valid():
            client = form.save(commit=False)
            client.owner = request.user
            client.save()
            messages.success(request, "Клиент успешно создан.")
            return redirect("client-detail", pk=client.pk)
    else:
        form = ClientForm()
    return render(
        request,
        "crm/form.html",
        {"form": form, "title": "Создание клиента", "cancel_url": reverse("client-list")},
    )


@login_required
def client_detail(request, pk):
    client = get_visible_object_or_404(Client, request.user, pk)
    context = {
        "client": client,
        "contacts": visible_objects(Contact, request.user).filter(client=client),
        "deals": visible_objects(Deal, request.user).filter(client=client),
        "tasks": visible_objects(Task, request.user).filter(client=client),
    }
    return render(request, "crm/client_detail.html", context)


@login_required
def client_update(request, pk):
    client = get_visible_object_or_404(Client, request.user, pk)
    if request.method == "POST":
        form = ClientForm(request.POST, instance=client)
        if form.is_valid():
            form.save()
            messages.success(request, "Данные клиента обновлены.")
            return redirect("client-detail", pk=client.pk)
    else:
        form = ClientForm(instance=client)
    return render(
        request,
        "crm/form.html",
        {
            "form": form,
            "title": "Редактирование клиента",
            "cancel_url": reverse("client-detail", args=[client.pk]),
        },
    )


@login_required
def client_delete(request, pk):
    client = get_visible_object_or_404(Client, request.user, pk)
    if request.method == "POST":
        client.delete()
        messages.success(request, "Клиент удалён.")
        return redirect("client-list")
    return render(
        request,
        "crm/confirm_delete.html",
        {
            "object": client,
            "title": "Удаление клиента",
            "cancel_url": reverse("client-detail", args=[client.pk]),
        },
    )


# ---------------------------------------------------------------------------
# Контакты
# ---------------------------------------------------------------------------

@login_required
def contact_list(request):
    contacts = visible_objects(Contact, request.user).select_related("client", "owner")
    query = request.GET.get("q", "").strip()
    if query:
        contacts = contacts.filter(
            Q(full_name__icontains=query)
            | Q(position__icontains=query)
            | Q(phone__icontains=query)
            | Q(email__icontains=query)
            | Q(client__name__icontains=query)
        )
    return render(request, "crm/contact_list.html", {"contacts": contacts, "query": query})


@login_required
def contact_create(request):
    if request.method == "POST":
        form = ContactForm(request.POST, user=request.user)
        if form.is_valid():
            contact = form.save(commit=False)
            contact.owner = contact.client.owner
            contact.save()
            messages.success(request, "Контакт успешно создан.")
            return redirect("contact-list")
    else:
        form = ContactForm(user=request.user)
    return render(
        request,
        "crm/form.html",
        {"form": form, "title": "Создание контакта", "cancel_url": reverse("contact-list")},
    )


@login_required
def contact_update(request, pk):
    contact = get_visible_object_or_404(Contact, request.user, pk)
    if request.method == "POST":
        form = ContactForm(request.POST, instance=contact, user=request.user)
        if form.is_valid():
            contact = form.save(commit=False)
            contact.owner = contact.client.owner
            contact.save()
            messages.success(request, "Контакт обновлён.")
            return redirect("contact-list")
    else:
        form = ContactForm(instance=contact, user=request.user)
    return render(
        request,
        "crm/form.html",
        {"form": form, "title": "Редактирование контакта", "cancel_url": reverse("contact-list")},
    )


@login_required
def contact_delete(request, pk):
    contact = get_visible_object_or_404(Contact, request.user, pk)
    if request.method == "POST":
        contact.delete()
        messages.success(request, "Контакт удалён.")
        return redirect("contact-list")
    return render(
        request,
        "crm/confirm_delete.html",
        {
            "object": contact,
            "title": "Удаление контакта",
            "cancel_url": reverse("contact-list"),
        },
    )


# ---------------------------------------------------------------------------
# Сделки
# ---------------------------------------------------------------------------

@login_required
def deal_list(request):
    deals = visible_objects(Deal, request.user).select_related("client", "owner")
    query = request.GET.get("q", "").strip()
    if query:
        deals = deals.filter(
            Q(title__icontains=query) | Q(client__name__icontains=query)
        )
    return render(request, "crm/deal_list.html", {"deals": deals, "query": query})


@login_required
def deal_create(request):
    if request.method == "POST":
        form = DealForm(request.POST, user=request.user)
        if form.is_valid():
            deal = form.save(commit=False)
            deal.owner = deal.client.owner
            deal.save()
            messages.success(request, "Сделка успешно создана.")
            return redirect("deal-detail", pk=deal.pk)
    else:
        form = DealForm(user=request.user)
    return render(
        request,
        "crm/form.html",
        {"form": form, "title": "Создание сделки", "cancel_url": reverse("deal-list")},
    )


@login_required
def deal_detail(request, pk):
    deal = get_visible_object_or_404(Deal, request.user, pk)
    context = {
        "deal": deal,
        "tasks": visible_objects(Task, request.user).filter(deal=deal),
    }
    return render(request, "crm/deal_detail.html", context)


@login_required
def deal_update(request, pk):
    deal = get_visible_object_or_404(Deal, request.user, pk)
    if request.method == "POST":
        form = DealForm(request.POST, instance=deal, user=request.user)
        if form.is_valid():
            deal = form.save(commit=False)
            deal.owner = deal.client.owner
            deal.save()
            messages.success(request, "Сделка обновлена.")
            return redirect("deal-detail", pk=deal.pk)
    else:
        form = DealForm(instance=deal, user=request.user)
    return render(
        request,
        "crm/form.html",
        {
            "form": form,
            "title": "Редактирование сделки",
            "cancel_url": reverse("deal-detail", args=[deal.pk]),
        },
    )


@login_required
def deal_delete(request, pk):
    deal = get_visible_object_or_404(Deal, request.user, pk)
    if request.method == "POST":
        deal.delete()
        messages.success(request, "Сделка удалена.")
        return redirect("deal-list")
    return render(
        request,
        "crm/confirm_delete.html",
        {
            "object": deal,
            "title": "Удаление сделки",
            "cancel_url": reverse("deal-detail", args=[deal.pk]),
        },
    )


# ---------------------------------------------------------------------------
# Задачи
# ---------------------------------------------------------------------------

@login_required
def task_list(request):
    tasks = visible_objects(Task, request.user).select_related("client", "deal", "owner")
    query = request.GET.get("q", "").strip()
    if query:
        tasks = tasks.filter(
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(client__name__icontains=query)
        )
    return render(request, "crm/task_list.html", {"tasks": tasks, "query": query})


@login_required
def task_create(request):
    if request.method == "POST":
        form = TaskForm(request.POST, user=request.user)
        if form.is_valid():
            task = form.save(commit=False)
            task.owner = task.client.owner
            task.save()
            messages.success(request, "Задача успешно создана.")
            return redirect("task-list")
    else:
        form = TaskForm(user=request.user)
    return render(
        request,
        "crm/form.html",
        {"form": form, "title": "Создание задачи", "cancel_url": reverse("task-list")},
    )


@login_required
def task_update(request, pk):
    task = get_visible_object_or_404(Task, request.user, pk)
    if request.method == "POST":
        form = TaskForm(request.POST, instance=task, user=request.user)
        if form.is_valid():
            task = form.save(commit=False)
            task.owner = task.client.owner
            task.save()
            messages.success(request, "Задача обновлена.")
            return redirect("task-list")
    else:
        form = TaskForm(instance=task, user=request.user)
    return render(
        request,
        "crm/form.html",
        {
            "form": form,
            "title": "Редактирование задачи",
            "cancel_url": reverse("task-list"),
        },
    )


@login_required
def task_delete(request, pk):
    task = get_visible_object_or_404(Task, request.user, pk)
    if request.method == "POST":
        task.delete()
        messages.success(request, "Задача удалена.")
        return redirect("task-list")
    return render(
        request,
        "crm/confirm_delete.html",
        {
            "object": task,
            "title": "Удаление задачи",
            "cancel_url": reverse("task-list"),
        },
    )
