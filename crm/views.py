from django.http import HttpResponse


# Главная страница
def home(request):
    return HttpResponse("Главная страница")


# --- Клиенты ---
def client_list(request):
    return HttpResponse("Список клиентов")


def client_create(request):
    return HttpResponse("Создание клиента")


def client_detail(request, pk):
    return HttpResponse(f"Клиент {pk}")


def client_update(request, pk):
    return HttpResponse(f"Обновление клиента {pk}")


def client_delete(request, pk):
    return HttpResponse(f"Удаление клиента {pk}")


# --- Контакты ---
def contact_list(request):
    return HttpResponse("Список контактов")


def contact_create(request):
    return HttpResponse("Создание контакта")


def contact_update(request, pk):
    return HttpResponse(f"Обновление контакта {pk}")


def contact_delete(request, pk):
    return HttpResponse(f"Удаление контакта {pk}")


# --- Сделки ---
def deal_list(request):
    return HttpResponse("Список сделок")


def deal_create(request):
    return HttpResponse("Создание сделки")


def deal_detail(request, pk):
    return HttpResponse(f"Сделка {pk}")


def deal_update(request, pk):
    return HttpResponse(f"Обновление сделки {pk}")


def deal_delete(request, pk):
    return HttpResponse(f"Удаление сделки {pk}")


# --- Задачи ---
def task_list(request):
    return HttpResponse("Список задач")


def task_create(request):
    return HttpResponse("Создание задачи")


def task_update(request, pk):
    return HttpResponse(f"Обновление задачи {pk}")


def task_delete(request, pk):
    return HttpResponse(f"Удаление задачи {pk}")
