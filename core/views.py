from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group, User
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import ExpenseForm
from .models import Expense, ExpenseApproval, EmployeeProfile, ApprovalWorkflow

def home(request):
    return HttpResponse("Hello, world! This is the core homepage.")

@login_required
def dashboard(request):
    # Simple role-aware landing
    my_profile = EmployeeProfile.objects.filter(user=request.user).first()
    return render(request, "dashboard.html", {"profile": my_profile})

@login_required
def submit_expense(request):
    if request.method == "POST":
        form = ExpenseForm(request.POST, request.FILES)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.employee = request.user
            # Initial state: submitted; after save we’ll set in_review if a workflow exists.
            expense.save()

            # Determine workflow by job_title
            profile = EmployeeProfile.objects.filter(user=request.user).first()
            workflow = None
            if profile:
                workflow = ApprovalWorkflow.objects.filter(job_title=profile.job_title).first()

            if workflow and workflow.steps.exists():
                expense.status = "in_review"
                expense.current_step_index = 0
                expense.save()
            else:
                # No workflow → auto-approve (MVP behavior, tweak as needed)
                expense.status = "approved"
                expense.save()

            return redirect("my_expenses")
    else:
        form = ExpenseForm()
    return render(request, "expenses/submit_expense.html", {"form": form})

@login_required
def my_expenses(request):
    qs = Expense.objects.filter(employee=request.user).order_by("-created_at")
    return render(request, "expenses/my_expenses.html", {"expenses": qs})

def _user_groups(user):
    return set(user.groups.values_list("name", flat=True))

def _current_required_group(expense):
    """Return Group name required for the current step, or None."""
    profile = EmployeeProfile.objects.filter(user=expense.employee).first()
    if not profile:
        return None
    workflow = ApprovalWorkflow.objects.filter(job_title=profile.job_title).first()
    if not workflow:
        return None
    steps = list(workflow.steps.all())
    if expense.current_step_index >= len(steps):
        return None
    return steps[expense.current_step_index].group.name

@login_required
def approver_queue(request):
    """
    Approver sees expenses whose current required group matches any of their groups.
    """
    my_group_names = _user_groups(request.user)
    pending = []
    for exp in Expense.objects.filter(status__in=["submitted", "in_review"]).order_by("-created_at"):
        grp = _current_required_group(exp)
        if grp and grp in my_group_names and exp.status in ("submitted", "in_review"):
            pending.append(exp)
    return render(request, "approvals/queue.html", {"expenses": pending})

def _ensure_can_act(user, expense):
    grp = _current_required_group(expense)
    if not grp:
        raise Http404("No approval required or workflow missing.")
    if grp not in _user_groups(user):
        raise Http404("You are not an approver for the current step.")

@login_required
@transaction.atomic
def approve_expense(request, expense_id):
    expense = get_object_or_404(Expense, pk=expense_id)
    _ensure_can_act(request.user, expense)

    # Record approval for current step
    ea, _ = ExpenseApproval.objects.get_or_create(
        expense=expense,
        step_index=expense.current_step_index,
        defaults={"approver": request.user}
    )
    ea.decision = "approved"
    ea.decided_at = timezone.now()
    ea.save()

    # Move to next step or finish
    profile = EmployeeProfile.objects.filter(user=expense.employee).first()
    workflow = ApprovalWorkflow.objects.filter(job_title=profile.job_title).first() if profile else None
    total_steps = workflow.steps.count() if workflow else 0

    if expense.current_step_index + 1 < total_steps:
        expense.current_step_index += 1
        expense.status = "in_review"
    else:
        expense.status = "approved"
    expense.save()

    return redirect("approver_queue")

@login_required
@transaction.atomic
def reject_expense(request, expense_id):
    expense = get_object_or_404(Expense, pk=expense_id)
    _ensure_can_act(request.user, expense)

    ea, _ = ExpenseApproval.objects.get_or_create(
        expense=expense,
        step_index=expense.current_step_index,
        defaults={"approver": request.user}
    )
    ea.decision = "rejected"
    ea.decided_at = timezone.now()
    ea.save()

    expense.status = "rejected"
    expense.save()
    return redirect("approver_queue")

@login_required
def workflow_list(request):
    """
    Minimal read-only list for admins (editing via Django admin).
    """
    if not request.user.is_staff:
        raise Http404()
    workflows = ApprovalWorkflow.objects.all().prefetch_related("steps__group")
    return render(request, "workflows/list.html", {"workflows": workflows})