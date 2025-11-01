from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path("login/", auth_views.LoginView.as_view(template_name="auth/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),

    path("", views.dashboard, name="dashboard"),

    # Employee
    path("expenses/new/", views.submit_expense, name="submit_expense"),
    path("expenses/mine/", views.my_expenses, name="my_expenses"),

    # Approver
    path("approvals/queue/", views.approver_queue, name="approver_queue"),
    path("approvals/<int:expense_id>/approve/", views.approve_expense, name="approve_expense"),
    path("approvals/<int:expense_id>/reject/", views.reject_expense, name="reject_expense"),

    # Admin-ish (in MVP UI) — configure workflows (simple create/update)
    path("workflows/", views.workflow_list, name="workflow_list"),
]