"""
WSGI config for the embedded rssgenerator project.
"""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rssgenerator_project.settings')

application = get_wsgi_application()
