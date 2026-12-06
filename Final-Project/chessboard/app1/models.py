
from django.db import models
from django.contrib.auth.models import User


class Adventure(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    destination = models.CharField(max_length=200)
    date = models.DateField()
    activity_type = models.CharField(max_length=50)
    planned_duration = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    is_completed = models.BooleanField(default=False)
    is_public = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class PackingItem(models.Model):
    adventure = models.ForeignKey(
        Adventure,
        on_delete=models.CASCADE,
        related_name="packing_items"
    )
    name = models.CharField(max_length=100)
    quantity = models.PositiveIntegerField(default=1)
    category = models.CharField(max_length=50, blank=True)
    is_packed = models.BooleanField(default=False)

    def __str__(self):
        return self.name


class AdventureLog(models.Model):
    adventure = models.OneToOneField(
        Adventure,
        on_delete=models.CASCADE,
        related_name="log"
    )
    actual_duration = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    lessons_learned = models.TextField(blank=True)
    completed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return "Log: " + self.adventure.name
