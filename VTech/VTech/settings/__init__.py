import os
import importlib

env = os.environ.get('DJANGO_ENV', 'dev')

if env == 'production':
    from .prod import *
else:
    from .dev import *
