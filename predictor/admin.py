from django.contrib import admin
from .models import PredictionHistory

@admin.register(PredictionHistory)
class PredictionHistoryAdmin(admin.ModelAdmin):
    list_display = ['timestamp', 'prediction_result', 'confidence', 'time_value']
    list_filter = ['prediction_result', 'timestamp']
    search_fields = ['prediction_result']
    readonly_fields = ['timestamp']
    ordering = ['-timestamp']