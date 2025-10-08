from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import CalculatorState
from .serializers import CalculatorStateSerializer, CalculationSerializer
from django.core.exceptions import ValidationError

class CalculatorAPIView(APIView):
    """
    API view for performing calculator operations.
    """

    def get(self, request):
        """
        Retrieves the current calculator state.
        """
        calculator_state = CalculatorState.objects.first()
        if not calculator_state:
            calculator_state = CalculatorState.objects.create(result=0.0)
        serializer = CalculatorStateSerializer(calculator_state)
        return Response(serializer.data)

    def post(self, request):
        """
        Performs a calculation and updates the calculator state.
        """
        serializer = CalculationSerializer(data=request.data)
        if serializer.is_valid():
            a = serializer.validated_data['a']
            b = serializer.validated_data['b']
            operation = serializer.validated_data['operation']

            calculator_state = CalculatorState.objects.first()
            if not calculator_state:
                calculator_state = CalculatorState.objects.create(result=0.0)


            try:
                if operation == 'add':
                    calculator_state.result = a + b
                elif operation == 'subtract':
                    calculator_state.result = a - b
                elif operation == 'multiply':
                    calculator_state.result = a * b
                elif operation == 'divide':
                    if b == 0:
                        return Response({"error": "Division by zero is not allowed."}, status=status.HTTP_400_BAD_REQUEST)
                    calculator_state.result = a / b
                else:
                    return Response({"error": "Invalid operation."}, status=status.HTTP_400_BAD_REQUEST)

                calculator_state.save()
                state_serializer = CalculatorStateSerializer(calculator_state)
                return Response(state_serializer.data, status=status.HTTP_200_OK)

            except Exception as e:
                return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request):
         """
         Resets the calculator state to 0.0
         """
         calculator_state = CalculatorState.objects.first()
         if calculator_state:
             calculator_state.result = 0.0
             calculator_state.save()
             return Response({"message": "Calculator state reset successfully."}, status=status.HTTP_204_NO_CONTENT)
         else:
             calculator_state = CalculatorState.objects.create(result=0.0)
             return Response({"message": "Calculator state reset successfully."}, status=status.HTTP_204_NO_CONTENT)