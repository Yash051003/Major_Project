from django.db import models

class PredictionHistory(models.Model):
    timestamp = models.DateTimeField(auto_now_add=True)
    current_1 = models.FloatField()
    p_l_1 = models.FloatField()
    current_2 = models.FloatField()
    p_l_2 = models.FloatField()
    current_3 = models.FloatField()
    p_l_3 = models.FloatField()
    current_ideal = models.FloatField()
    p_l_ideal = models.FloatField()
    time_value = models.IntegerField()
    prediction_result = models.CharField(max_length=50)
    confidence = models.FloatField()

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.prediction_result} - {self.timestamp.strftime('%Y-%m-%d %H:%M')}"
