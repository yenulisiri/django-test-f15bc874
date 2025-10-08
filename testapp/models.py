from django.db import models
from django.contrib.auth.models import User

class CalculatorState(models.Model):
    """
    Stores the current state of the calculator.
    """
    result = models.FloatField(default=0.0)

    def __str__(self):
        return f"Current Result: {self.result}"