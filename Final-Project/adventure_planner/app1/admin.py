
from django.contrib import admin
from .models import Adventure, PackingItem, AdventureLog

admin.site.register(Adventure)
admin.site.register(PackingItem)
admin.site.register(AdventureLog)
