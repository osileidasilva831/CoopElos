from django.contrib.auth import get_user_model
User = get_user_model()
qs = User.objects.filter(username='osilei')
print('exists:', qs.exists())
print('rows:', list(qs.values('id','username','email','is_active','is_staff','is_superuser','date_joined')))
print('all superusers:', list(User.objects.filter(is_superuser=True).values('username','email')))
