from django.test import TestCase
from rest_framework.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import CalculatorState
from testapp.serializers import CalculatorStateSerializer, CalculationSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculator_state = CalculatorState.objects.create(result=5.0)

    def test_calculator_state_serializer_valid_data(self):
        """Test CalculatorStateSerializer with valid data."""
        data = {'result': 10.0}
        serializer = CalculatorStateSerializer(instance=self.calculator_state, data=data)
        self.assertTrue(serializer.is_valid())
        serializer.save()
        self.calculator_state.refresh_from_db()
        self.assertEqual(self.calculator_state.result, 10.0)

    def test_calculator_state_serializer_invalid_data(self):
        """Test CalculatorStateSerializer with invalid data."""
        data = {'result': 'abc'}
        serializer = CalculatorStateSerializer(instance=self.calculator_state, data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('result', serializer.errors)

    def test_calculation_serializer_valid_data(self):
        """Test CalculationSerializer with valid data."""
        data = {'a': 2.5, 'b': 3.7, 'operation': 'add'}
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        self.assertEqual(serializer.validated_data['a'], 2.5)
        self.assertEqual(serializer.validated_data['b'], 3.7)
        self.assertEqual(serializer.validated_data['operation'], 'add')

    def test_calculation_serializer_invalid_data(self):
        """Test CalculationSerializer with invalid data."""
        data = {'a': 2.5, 'b': 'abc', 'operation': 'add'}
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('b', serializer.errors)

    def test_calculation_serializer_invalid_operation(self):
        """Test CalculationSerializer with invalid operation."""
        data = {'a': 2.5, 'b': 3.7, 'operation': 'invalid'}
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('operation', serializer.errors)
        self.assertEqual(serializer.errors['operation'][0], "Invalid operation. Allowed operations are: add, subtract, multiply, divide.")