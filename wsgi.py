import sys
import os

# إضافة مسار المشروع إلى sys.path
project_home = os.path.dirname(os.path.abspath(__file__))
if project_home not in sys.path:
    sys.path = [project_home] + sys.path

# استيراد تطبيق Flask
from app import app as application