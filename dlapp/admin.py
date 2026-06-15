from django.contrib import admin
from .models import Expense, Anomaly

admin.site.register(Expense)
admin.site.register(Anomaly)
