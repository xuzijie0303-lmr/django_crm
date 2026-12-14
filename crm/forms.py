from django import forms

from .models import Client, Contact, Deal, Task


def clients_for(user):
    """Клиенты, доступные пользователю для выбора в формах."""
    if user is None:
        return Client.objects.none()
    if user.is_staff:
        return Client.objects.all()
    return Client.objects.filter(owner=user)


def deals_for(user):
    """Сделки, доступные пользователю для выбора в формах."""
    if user is None:
        return Deal.objects.none()
    if user.is_staff:
        return Deal.objects.all()
    return Deal.objects.filter(owner=user)


class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ("name", "phone", "email", "company", "status")
        widgets = {
            "phone": forms.TextInput(attrs={"placeholder": "+7 (999) 000-00-00"}),
        }


class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ("client", "full_name", "position", "phone", "email")

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["client"].queryset = clients_for(user)


class DealForm(forms.ModelForm):
    class Meta:
        model = Deal
        fields = ("title", "client", "amount", "stage", "description")

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["client"].queryset = clients_for(user)


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = (
            "title",
            "description",
            "client",
            "deal",
            "due_date",
            "priority",
            "is_done",
        )
        widgets = {"due_date": forms.DateInput(attrs={"type": "date"})}

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["client"].queryset = clients_for(user)
        self.fields["deal"].queryset = deals_for(user)
