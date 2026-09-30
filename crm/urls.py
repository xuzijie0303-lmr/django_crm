from django.urls import path
from . import views

urlpatterns = [
      # 首页
      path("", views.home, name="home"),

      # 客户
      path("clients/", views.client_list, name="client-list"),
      path("clients/create/", views.client_create, name="client-create"),
      path("clients/<int:pk>/", views.client_detail, name="client-detail"),
      path("clients/<int:pk>/update/", views.client_update, name="client-update"),
      path("clients/<int:pk>/delete/", views.client_delete, name="client-delete"),

      # 联系人
      path("contacts/", views.contact_list, name="contact-list"),
      path("contacts/create/", views.contact_create, name="contact-create"),
      path("contacts/<int:pk>/update/", views.contact_update, name="contact-update"),
      path("contacts/<int:pk>/delete/", views.contact_delete, name="contact-delete"),

      # 商机
      path("deals/", views.deal_list, name="deal-list"),
      path("deals/create/", views.deal_create, name="deal-create"),
      path("deals/<int:pk>/", views.deal_detail, name="deal-detail"),
      path("deals/<int:pk>/update/", views.deal_update, name="deal-update"),
      path("deals/<int:pk>/delete/", views.deal_delete, name="deal-delete"),

      # 任务
      path("tasks/", views.task_list, name="task-list"),
      path("tasks/create/", views.task_create, name="task-create"),
      path("tasks/<int:pk>/update/", views.task_update, name="task-update"),
      path("tasks/<int:pk>/delete/", views.task_delete, name="task-delete"),
]