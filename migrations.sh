find accounts/migrations -name "*.py" ! -name "__init__.py" -delete
find cafes/migrations -name "*.py" ! -name "__init__.py" -delete
find chat/migrations -name "*.py" ! -name "__init__.py" -delete
python manage.py makemigrations accounts cafes chat
python manage.py migrate contenttypes
python manage.py migrate auth
python manage.py migrate accounts
python manage.py migrate sites
python manage.py migrate allauth
python manage.py migrate cafes
python manage.py migrate chat
python manage.py migrate