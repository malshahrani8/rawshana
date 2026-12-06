import sys, os
path = '/home/roshna/rawshana'
if path not in sys.path: sys.path.append(path)
os.chdir(path)
from app import app as application