import os
from django.core.wsgi import get_wsgi_application
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "ecogold_dashboard.settings")
application = get_wsgi_application()
