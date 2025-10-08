from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import CalculatorState
import json

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculator_url = reverse('calculator')


    def test_get_calculator_state(self):
        """Test GET request to retrieve the current calculator state."""
        response = self.client.get(self.calculator_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)

        CalculatorState.objects.create(result=10.0)
        response = self.client.get(self.calculator_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 10.0)

    def test_post_add_positive_floats(self):
        """TC001: Add two positive floating-point numbers."""
        data = {'a': 2.5, 'b': 3.7, 'operation': 'add'}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertAlmostEqual(response.data['result'], 6.2, places=6)

    def test_post_add_positive_and_negative_floats(self):
        """TC002: Add a positive and a negative floating-point number."""
        data = {'a': 5.0, 'b': -2.5, 'operation': 'add'}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertAlmostEqual(response.data['result'], 2.5, places=6)

    def test_post_invalid_input_non_numeric(self):
        """TC003: Invalid input: Non-numeric input for addition."""
        data = {'a': 5.0, 'b': 'abc', 'operation': 'add'}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('b', response.data)

    def test_post_input_exceeds_maximum_allowed_value(self):
        """TC004: Input exceeds maximum allowed value."""
        data = {'a': 1.7976931348623157E+308, 'b': 1.0, 'operation': 'add'}
        response = self.client.post(self.calculator_url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK) # The number gets passed and converted to inf
        self.assertEqual(response.data['result'], float('inf'))


    def test_post_subtract_positive_floats(self):
        """Requirement 2: TC001: Subtract Positive Floating-Point Numbers"""
        data = {'a': 10.5, 'b': 5.2, 'operation': 'subtract'}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertAlmostEqual(response.data['result'], 5.3, places=6)

    def test_post_subtract_negative_floats(self):
        """Requirement 2: TC002: Subtract Negative Floating-Point Numbers"""
        data = {'a': -10.5, 'b': -5.2, 'operation': 'subtract'}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertAlmostEqual(response.data['result'], -5.3, places=6)

    def test_post_reject_null_operand(self):
        """Requirement 2: TC003: Reject Null Operand"""
        data = {'a': 10.5, 'b': None, 'operation': 'subtract'}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('b', response.data)

    def test_post_handle_arithmetic_overflow_subtraction(self):
        """Requirement 2: TC004: Handle Arithmetic Overflow"""
        max_float = 1.7976931348623157E+308
        data = {'a': max_float, 'b': -max_float, 'operation': 'subtract'}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], float('inf'))

    def test_post_multiply_positive_floats(self):
        """Requirement 3: TC001: Multiply two positive floats"""
        data = {'a': 3.14, 'b': 2.0, 'operation': 'multiply'}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertAlmostEqual(response.data['result'], 6.28, places=2)

    def test_post_multiply_positive_and_negative_float(self):
        """Requirement 3: TC002: Multiply a positive and a negative float"""
        data = {'a': 3.14, 'b': -2.0, 'operation': 'multiply'}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertAlmostEqual(response.data['result'], -6.28, places=2)

    def test_post_reject_multiply_by_zero(self):
        """Requirement 3: TC003: Reject division by zero (in multiply test - should not reject)"""
        data = {'a': 3.14, 'b': 0.0, 'operation': 'multiply'}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)

    def test_post_reject_multiply_invalid_input_format(self):
        """Requirement 3: TC004: Reject invalid input format"""
        data = {'a': 'abc', 'b': 2.0, 'operation': 'multiply'}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('a', response.data)

    def test_post_divide_two_positive_floats(self):
        """Requirement 4: TC001: Divide Two Positive Floats"""
        data = {'a': 10.0, 'b': 2.0, 'operation': 'divide'}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.0)

    def test_post_divide_two_negative_floats(self):
        """Requirement 4: TC002: Divide Two Negative Floats"""
        data = {'a': -10.0, 'b': -2.0, 'operation': 'divide'}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.0)

    def test_post_attempt_division_by_zero(self):
        """Requirement 4: TC003: Attempt Division by Zero"""
        data = {'a': 10.0, 'b': 0.0, 'operation': 'divide'}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Division by zero is not allowed.')

    def test_post_divide_large_floats(self):
        """Requirement 4: TC004: Divide Large Floats"""
        large_float = 1.7976931348623157E+308
        data = {'a': large_float, 'b': 1.0, 'operation': 'divide'}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertAlmostEqual(response.data['result'], large_float)

    def test_maintain_calculation_result(self):
        """Requirement 5: TC001 & TC002: Persist and Update calculation result"""
        response = self.client.get(self.calculator_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)

        data = {'a': 50.0, 'b': 50.0, 'operation': 'add'}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertAlmostEqual(response.data['result'], 100.0)

        response = self.client.get(self.calculator_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertAlmostEqual(response.data['result'], 100.0)

        data = {'a': 100.0, 'b': 100.0, 'operation': 'add'}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertAlmostEqual(response.data['result'], 200.0)

        response = self.client.get(self.calculator_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertAlmostEqual(response.data['result'], 200.0)

    def test_reject_invalid_calculation_result(self):
        """Requirement 5: TC003: Reject invalid calculation result"""
        data = {'a': 'abc', 'b': 'def', 'operation': 'add'}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('a', response.data)
        self.assertIn('b', response.data)

        response = self.client.get(self.calculator_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)

    def test_reset_calculator_state_successfully(self):
        """Requirement 6: TC001: Reset Calculator State Successfully"""
        data = {'a': 10.0, 'b': 5.0, 'operation': 'add'}
        self.client.post(self.calculator_url, data, format='json')
        response = self.client.get(self.calculator_url)
        self.assertEqual(response.data['result'], 15.0)

        response = self.client.delete(self.calculator_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        response = self.client.get(self.calculator_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)

    def test_reset_calculator_state_with_zero_value(self):
        """Requirement 6: TC002: Reset Calculator State with Zero Value"""
        response = self.client.delete(self.calculator_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        response = self.client.get(self.calculator_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)


    def test_arithmetic_operations_maintain_floating_point_precision_addition(self):
         """Requirement 11: TC001: Addition with Large Floating-Point Numbers"""
         large_float = 1.7976931348623157E+308
         data = {'a': large_float, 'b': large_float, 'operation': 'add'}
         response = self.client.post(self.calculator_url, data, format='json')
         self.assertEqual(response.status_code, status.HTTP_200_OK)
         self.assertEqual(response.data['result'], float('inf'))

    def test_arithmetic_operations_maintain_floating_point_precision_division(self):
        """Requirement 11: TC002: Division Result Maintaining Precision"""
        data = {'a': 10.0, 'b': 3.0, 'operation': 'divide'}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertAlmostEqual(response.data['result'], 3.3333333333333335)

    def test_arithmetic_operations_maintain_floating_point_precision_division_by_zero(self):
        """Requirement 11: TC003: Division by Zero Error Handling"""
        data = {'a': 10.0, 'b': 0.0, 'operation': 'divide'}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Division by zero is not allowed.')

    def test_arithmetic_operations_maintain_floating_point_precision_overflow(self):
        """Requirement 11: TC004: Overflow Handling"""
        large_float = 1.7976931348623157E+308
        data = {'a': large_float, 'b': 2.0, 'operation': 'multiply'}
        response = self.client.post(self.calculator_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], float('inf'))