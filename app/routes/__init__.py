from flask import Blueprint

# Create Blueprint
main = Blueprint('main', __name__)

# Import routes to register them with the blueprint
# The order matters if there are overlapping routes, but here they are distinct
from . import auth, dashboard, file_scanner, secure_vault, admin, monitoring, demo, errors
