# CRM — система управления клиентами

Учебный проект на Django по дисциплине «CRM — система управления клиентами»
(Владимирский государственный университет, группа ПРИк-223).

Веб-приложение предназначено для учёта клиентов, контактных лиц, сделок и задач
менеджеров. Каждый пользователь работает только со своими записями, а
пользователи с признаком `is_staff` видят все записи и имеют доступ к
административной панели.

## Возможности

- регистрация, вход и выход пользователя;
- CRUD-операции для клиентов, контактов, сделок и задач;
- поиск по спискам записей;
- главная страница со сводкой и ближайшими задачами;
- формы Django `ModelForm` с проверкой данных;
- разграничение доступа по владельцу записи (`owner`);
- административная панель Django Admin.

## Модели данных

| Модель | Назначение | Основные связи |
|---|---|---|
| `Client` | Клиент компании | `owner → User` |
| `Contact` | Контактное лицо клиента | `client → Client`, `owner → User` |
| `Deal` | Сделка с клиентом | `client → Client`, `owner → User` |
| `Task` | Задача менеджера | `client → Client`, `deal → Deal`, `owner → User` |

## Страницы приложения

| Адрес | Назначение |
|---|---|
| `/` | Главная страница со сводкой |
| `/clients/` | Список клиентов |
| `/clients/create/` | Создание клиента |
| `/clients/<int:pk>/` | Просмотр клиента |
| `/clients/<int:pk>/update/` | Редактирование клиента |
| `/clients/<int:pk>/delete/` | Удаление клиента |
| `/contacts/` | Список контактов |
| `/contacts/create/` | Создание контакта |
| `/contacts/<int:pk>/update/` | Редактирование контакта |
| `/contacts/<int:pk>/delete/` | Удаление контакта |
| `/deals/` | Список сделок |
| `/deals/create/` | Создание сделки |
| `/deals/<int:pk>/` | Просмотр сделки |
| `/deals/<int:pk>/update/` | Редактирование сделки |
| `/deals/<int:pk>/delete/` | Удаление сделки |
| `/tasks/` | Список задач |
| `/tasks/create/` | Создание задачи |
| `/tasks/<int:pk>/update/` | Редактирование задачи |
| `/tasks/<int:pk>/delete/` | Удаление задачи |
| `/accounts/register/` | Регистрация |
| `/accounts/login/` | Вход в систему |
| `/accounts/logout/` | Выход из системы (POST) |
| `/admin/` | Административная панель |

## Требования

- Python 3.13;
- Django 6.1.1;
- SQLite (входит в состав Python).

## Инструкция по запуску

### Windows (PowerShell)

```powershell
git clone https://github.com/xuzijie0303-lmr/django_crm.git
cd django_crm
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

### Linux / macOS

```bash
git clone https://github.com/xuzijie0303-lmr/django_crm.git
cd django_crm
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

После запуска откройте в браузере:

- приложение — <http://127.0.0.1:8000/>;
- регистрация — <http://127.0.0.1:8000/accounts/register/>;
- вход — <http://127.0.0.1:8000/accounts/login/>;
- административная панель — <http://127.0.0.1:8000/admin/>.

База данных SQLite (`db.sqlite3`) создаётся автоматически при выполнении
команды `python manage.py migrate`.

## Проверка приложения

```bash
python manage.py check
python manage.py test crm
```

## Структура проекта

```
django_crm/
├── manage.py
├── requirements.txt
├── db.sqlite3            # создаётся после migrate, не хранится в git
├── django_crm/           # настройки и корневые маршруты проекта
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
└── crm/                  # приложение CRM
    ├── models.py
    ├── admin.py
    ├── forms.py
    ├── views.py
    ├── urls.py
    ├── tests.py
    ├── migrations/
    └── templates/
        ├── crm/
        └── registration/
```

## Автор

Сюй Цзыцзе, группа ПРИк-223, ВлГУ, 2026.
