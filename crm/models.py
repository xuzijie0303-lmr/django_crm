from django.conf import settings
from django.db import models
from django.urls import reverse


class OwnedModel(models.Model):
    """Абстрактная база: у каждой записи есть владелец и дата создания."""

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="%(app_label)s_%(class)s_set",
        verbose_name="Ответственный",
    )
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)

    class Meta:
        abstract = True
        ordering = ["-created_at"]


class Client(OwnedModel):
    """Клиент компании."""

    STATUS_CHOICES = [
        ("new", "Новый"),
        ("active", "Активный"),
        ("vip", "VIP"),
        ("inactive", "Неактивный"),
    ]

    name = models.CharField("Имя клиента", max_length=200)
    phone = models.CharField("Телефон", max_length=30, blank=True)
    email = models.EmailField("Email", blank=True)
    company = models.CharField("Компания", max_length=200, blank=True)
    status = models.CharField(
        "Статус", max_length=20, choices=STATUS_CHOICES, default="new"
    )

    class Meta(OwnedModel.Meta):
        verbose_name = "Клиент"
        verbose_name_plural = "Клиенты"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("client-detail", args=[self.pk])


class Contact(OwnedModel):
    """Контактное лицо клиента."""

    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        related_name="contacts",
        verbose_name="Клиент",
    )
    full_name = models.CharField("ФИО", max_length=200)
    position = models.CharField("Должность", max_length=150, blank=True)
    phone = models.CharField("Телефон", max_length=30, blank=True)
    email = models.EmailField("Email", blank=True)

    class Meta(OwnedModel.Meta):
        verbose_name = "Контакт"
        verbose_name_plural = "Контакты"

    def __str__(self):
        return f"{self.full_name} ({self.client.name})"


class Deal(OwnedModel):
    """Сделка с клиентом."""

    STAGE_CHOICES = [
        ("new", "Новая"),
        ("negotiation", "Переговоры"),
        ("won", "Успешно завершена"),
        ("lost", "Проиграна"),
    ]

    title = models.CharField("Название сделки", max_length=200)
    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        related_name="deals",
        verbose_name="Клиент",
    )
    amount = models.DecimalField(
        "Сумма", max_digits=12, decimal_places=2, default=0
    )
    stage = models.CharField(
        "Стадия", max_length=20, choices=STAGE_CHOICES, default="new"
    )
    description = models.TextField("Описание", blank=True)
    updated_at = models.DateTimeField("Дата обновления", auto_now=True)

    class Meta(OwnedModel.Meta):
        verbose_name = "Сделка"
        verbose_name_plural = "Сделки"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("deal-detail", args=[self.pk])


class Task(OwnedModel):
    """Задача менеджера."""

    PRIORITY_CHOICES = [
        ("low", "Низкий"),
        ("medium", "Средний"),
        ("high", "Высокий"),
    ]

    title = models.CharField("Название задачи", max_length=200)
    description = models.TextField("Описание", blank=True)
    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        related_name="tasks",
        verbose_name="Клиент",
    )
    deal = models.ForeignKey(
        Deal,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tasks",
        verbose_name="Сделка",
    )
    due_date = models.DateField("Срок выполнения")
    priority = models.CharField(
        "Приоритет", max_length=10, choices=PRIORITY_CHOICES, default="medium"
    )
    is_done = models.BooleanField("Выполнена", default=False)

    class Meta(OwnedModel.Meta):
        ordering = ["is_done", "due_date"]
        verbose_name = "Задача"
        verbose_name_plural = "Задачи"

    def __str__(self):
        return self.title
