from django.contrib.auth.models import User
from rest_framework import serializers
from .models import CalculatorState

class CalculatorStateSerializer(serializers.ModelSerializer):
    """
    Serializer for the CalculatorState model.
    """
    class Meta:
        model = CalculatorState
        fields = ['id', 'result']
        read_only_fields = ['id']

class CalculationSerializer(serializers.Serializer):
    """
    Serializer for input data for calculations.
    """
    a = serializers.FloatField(required=True)
    b = serializers.FloatField(required=True)
    operation = serializers.CharField(max_length=10, required=True)

    def validate_operation(self, value):
        """
        Check that the operation is one of the allowed values.
        """
        allowed_operations = ['add', 'subtract', 'multiply', 'divide']
        if value not in allowed_operations:
            raise serializers.ValidationError("Invalid operation. Allowed operations are: add, subtract, multiply, divide.")
        return value