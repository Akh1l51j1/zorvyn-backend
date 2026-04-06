import random
from decimal import Decimal
from django.core.management.base import BaseCommand
from users.models import CustomUser
from finance.models import FinancialRecord
from faker import Faker

class Command(BaseCommand):
    help = 'Seed database with dummy users and financial records'

    def handle(self, *args, **kwargs):
        fake = Faker()
        
        roles = ['ADMIN', 'ANALYST', 'VIEWER']
        users = []
        for role in roles:
            user, created = CustomUser.objects.get_or_create(
                username=f"{role.lower()}_user",
                defaults={
                    'role': role,
                    'email': f"{role.lower()}@example.com",
                }
            )
            if created:
                user.set_password('password123')
            if role == 'ADMIN':
                user.is_staff = True
                user.is_superuser = True
            user.save()
            users.append(user)

        self.stdout.write(self.style.SUCCESS('Successfully seeded users (admin_user, analyst_user, viewer_user). Passwords are "password123"'))

        categories = ['Salary', 'Food', 'Rent', 'Utilities', 'Entertainment', 'Healthcare']

        self.stdout.write('Seeding Financial Records...')
        for _ in range(20):
            FinancialRecord.objects.create(
                user=random.choice(users),
                amount=Decimal(random.randint(10, 5000)) + Decimal(random.randint(0, 99)) / 100,
                type=random.choice(['INCOME', 'EXPENSE']),
                category=random.choice(categories),
                date=fake.date_between(start_date='-1y', end_date='today'),
                description=fake.sentence(nb_words=6)
            )

        self.stdout.write(self.style.SUCCESS('Successfully seeded 20 financial records'))
