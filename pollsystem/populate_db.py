import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pollsystem.settings')
django.setup()

from django.contrib.auth.models import User
from polls.models import Poll, Option

def populate():
    # Create superuser
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
        print("Superuser created: admin / admin123")
    
    # Create a test user
    if not User.objects.filter(username='testuser').exists():
        User.objects.create_user('testuser', password='password123')
        print("Test user created: testuser / password123")
    
    admin = User.objects.get(username='admin')
    
    # Create Polls
    if not Poll.objects.exists():
        p1 = Poll.objects.create(question="What is your favorite programming language?", created_by=admin)
        Option.objects.create(poll=p1, text="Python")
        Option.objects.create(poll=p1, text="JavaScript")
        Option.objects.create(poll=p1, text="C++")
        Option.objects.create(poll=p1, text="Go")
        
        p2 = Poll.objects.create(question="Which framework do you prefer?", created_by=admin)
        Option.objects.create(poll=p2, text="React")
        Option.objects.create(poll=p2, text="Vue")
        Option.objects.create(poll=p2, text="Angular")
        
        print("Polls and options created")

if __name__ == '__main__':
    populate()
