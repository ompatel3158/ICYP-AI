flake8 src/ --max-line-length=120
PYTHONPATH=src python -m unittest discover tests/
