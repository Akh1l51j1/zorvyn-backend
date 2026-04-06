from rest_framework import viewsets
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Sum
from .models import FinancialRecord
from .serializers import FinancialRecordSerializer
from .permissions import IsAdminUser, IsAnalystUser, IsViewerUser
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.permissions import IsAuthenticated

class FinancialRecordViewSet(viewsets.ModelViewSet):
    queryset = FinancialRecord.objects.all()
    serializer_class = FinancialRecordSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['date', 'category', 'type']

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [IsAdminUser | IsAnalystUser]
        else:
            permission_classes = [IsAdminUser]
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class DashboardSummaryView(APIView):
    # Depending on requirements, we can restrict this strictly to defined roles
    permission_classes = [IsAdminUser | IsAnalystUser | IsViewerUser]

    def get(self, request):
        records = FinancialRecord.objects.all()
        total_income = records.filter(type='INCOME').aggregate(Sum('amount'))['amount__sum'] or 0
        total_expense = records.filter(type='EXPENSE').aggregate(Sum('amount'))['amount__sum'] or 0
        net_balance = total_income - total_expense

        return Response({
            'total_income': total_income,
            'total_expense': total_expense,
            'net_balance': net_balance
        })
