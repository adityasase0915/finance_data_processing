from django.contrib.auth.models import Group

def initialize_groups():
    groups = ['Viewer', 'Analyst']
    for group in groups:
        Group.objects.get_or_create(name=group)