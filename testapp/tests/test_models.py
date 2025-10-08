from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import CalculatorState

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_calculator_state_creation(self):
        """Test creating a CalculatorState instance."""
        calculator_state = CalculatorState.objects.create(result=10.5)
        self.assertEqual(calculator_state.result, 10.5)
        self.assertEqual(str(calculator_state), "Current Result: 10.5")

    def test_calculator_state_default_result(self):
        """Test the default value of the result field."""
        calculator_state = CalculatorState.objects.create()
        self.assertEqual(calculator_state.result, 0.0)