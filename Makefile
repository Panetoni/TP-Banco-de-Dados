# Variáveis
PYTHON := venv/bin/python
MANAGE := $(PYTHON) 'Sistema de Gestão DRI'/manage.py

# Rodar o servidor Django
run-django:
	$(MANAGE) runserver

# Criar um arquivo "reload.txt" para forçar reload
reload:
	touch 'Sistema de Gestão DRI'/reload.txt

# Criar migrações e aplicá-las
migrate:
	$(MANAGE) makemigrations
	$(MANAGE) migrate

# Criar superusuário
user:
	$(MANAGE) createsuperuser
