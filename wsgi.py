# ============================================================
# FILE: /var/www/YOURUSERNAME_pythonanywhere_com_wsgi.py
# Sostituisci YOURUSERNAME con il tuo username PythonAnywhere
# ============================================================

import sys
import os

# Percorso della tua app (cambia con il tuo username)
project_home = '/home/YOURUSERNAME/budget_app'

if project_home not in sys.path:
    sys.path.insert(0, project_home)

from app import app as application
