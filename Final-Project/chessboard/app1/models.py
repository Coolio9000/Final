from django.db import models

# Create your models here.

from django.contrib.auth.models import User

class Chessboard(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    location = models.CharField(max_length=2)
    piece = models.CharField(max_length=1, blank=True, default="")

    class Meta:
        unique_together = ("user", "location")

    def __str__(self):
        return f"{self.user.username}: {self.location} - {self.piece}"

class GameState(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    last_source = models.CharField(max_length=2, blank=True, default="")
    last_destination = models.CharField(max_length=2, blank=True, default="")
    last_piece = models.CharField(max_length=1, blank=True, default="")