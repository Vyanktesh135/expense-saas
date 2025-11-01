from django.contrib import admin
from .models import EmployeeProfile, ApprovalWorkflow, ApprovalStep, Expense, ExpenseApproval

class ApprovalStepInline(admin.TabularInline):
    model = ApprovalStep
    extra = 1

@admin.register(ApprovalWorkflow)
class ApprovalWorkflowAdmin(admin.ModelAdmin):
    list_display = ("job_title",)
    inlines = [ApprovalStepInline]

@admin.register(EmployeeProfile)
class EmployeeProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "job_title")

@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ("title", "employee", "amount", "status", "current_step_index", "created_at")
    list_filter = ("status",)

@admin.register(ExpenseApproval)
class ExpenseApprovalAdmin(admin.ModelAdmin):
    list_display = ("expense", "step_index", "approver", "decision", "decided_at")
