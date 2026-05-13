from django.db import models
from django.contrib.auth.models import User
from django_countries.fields import CountryField
from django.contrib.auth.models import User
from django.conf import settings

from django.contrib.auth.models import User
from django_countries.fields import CountryField

class Regulation(models.Model):
    REGION_CHOICES = [
        ('EU', 'Europe'),
        ('NA', 'North America'),
        ('SA', 'South America'),
        ('AF', 'Africa'),
        ('AS', 'Asia'),
        ('OC', 'Australia'),
    ]

    STATUS_CHOICES = [
        ('todo', 'To do'),
        ('pending', 'In progress'),
        ('done', 'Done'),
    ]

    title = models.CharField(max_length=255, verbose_name="Title")
    short = models.CharField(max_length=50, blank=True, verbose_name="Short name")
    type = models.CharField(max_length=50, blank=True, verbose_name="Regulation type")
    description = models.TextField(blank=True, verbose_name="Description")
    
    action_required = models.TextField(blank=True, verbose_name="What needs to be done? (Action Plan)")

    responsible_person = models.CharField(max_length=255, verbose_name="Person responsible", blank=True)
    region = models.CharField(max_length=2, choices=REGION_CHOICES, verbose_name="Region")
    country = CountryField(blank_label='Select country', verbose_name="Country")
    
    effective_date = models.DateField(verbose_name="Effective date")
    
    last_legal_update = models.DateField(null=True, blank=True, verbose_name="Last legal update")

    url = models.URLField(verbose_name="Source link", blank=True)
    
    is_active = models.BooleanField(default=True, verbose_name="Active")
    is_relevant = models.BooleanField(default=True, verbose_name="Relevant")
    
    implementation_status = models.CharField(
        max_length=10, 
        choices=STATUS_CHOICES, 
        default='todo', 
        verbose_name="Implementation status"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    added_by = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Added by")

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "Regulation"
        verbose_name_plural = "Regulations"
    

class AuditLog(models.Model):
    ACTION_CHOICES = [
        ("create", "Create"),
        ("edit", "Edit"),
        ("delete", "Delete"),
        ("import", "Import"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    regulation_title = models.CharField(max_length=255)
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.timestamp} | {self.user} | {self.action}"
