from django.db import models
from django.conf import settings
from django.contrib.auth.models import Group , User
from django.utils import timezone

class EmployeeProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete = models.CASCADE)
    job_title = models.CharField(max_length = 100)

    def __str__(self):
        return f"{self.user.get_username()} ({self.job_title})"

class ApprovalWorkflow(models.Model):
    job_title = models.CharField(max_length = 200,unique = True)

    def __str__(self):
        return f"Workflow for {self.job_title}"

class ApprovalStep(models.Model):
    workflow = models.ForeignKey(ApprovalWorkflow, on_delete = models.CASCADE , related_name = "steps")
    order = models.PositiveIntegerField()
    group = models.ForeignKey(Group, on_delete = models.PROTECT)

    class Meta:
        ordering = ["order"]
        unique_together = [("workflow","order")]
    
    def __str__(self):
        return f"{self.workflow.job_title} -> {self.group.name} (#{self.order})"

class Expense(models.Model):
    STATUS_CHOICES = [
        ("submitted", "Submitted"),
        ("in_review", "In Review"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
    ]

    employee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete = models.CASCADE, related_name = "expense")
    title = models.CharField(max_length = 200)
    description = models.TextField(blank = True)
    amount = models.DecimalField(max_digits = 10 , decimal_places =2)
    receipt = models.FileField(upload_to = "receipts/", blank= True, null = True)
    created_at = models.DateTimeField(default = timezone.now)
    status = models.CharField(max_length = 20 , choices = STATUS_CHOICES, default = "submitted")
    current_step_index = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.title} - {self.employee.username} - {self.status}"

class ExpenseApproval(models.Model):
    DECISION_CHOICES = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
    ]
    expense = models.ForeignKey(Expense, on_delete=models.CASCADE, related_name="approvals")
    step_index = models.PositiveIntegerField()
    approver = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    decision = models.CharField(max_length=20, choices=DECISION_CHOICES, default="pending")
    comment = models.TextField(blank=True)
    decided_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        unique_together = [("expense", "step_index")]

    def __str__(self):
        return f"{self.expense} / step {self.step_index} / {self.decision}"


