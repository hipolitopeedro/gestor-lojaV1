import os
import secrets
import sys
from datetime import timedelta
# DON'T CHANGE THIS !!!
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, send_from_directory
from flask_cors import CORS
from src.models.user_simple import db
from src.routes.user import user_bp
from src.routes.auth import auth_bp
from src.routes.transactions import transactions_bp
from src.routes.bills import bills_bp
from src.routes.receivables import receivables_bp
from src.routes.ai_reports import ai_reports_bp

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))
app.config['SECRET_KEY'] = 'asdf#FGSgvasgf$5$WGT'

# Initialize CORS
allowed_origins = [o.strip() for o in os.environ.get('ALLOWED_ORIGINS', 'http://localhost:5173,http://localhost:3000').split(',') if o.strip()]
CORS(app, origins=allowed_origins, allow_headers=["Content-Type", "Authorization"])

# Register blueprints
app.register_blueprint(user_bp, url_prefix='/api')
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(transactions_bp, url_prefix='/api')
app.register_blueprint(bills_bp, url_prefix='/api')
app.register_blueprint(receivables_bp, url_prefix='/api')
app.register_blueprint(ai_reports_bp, url_prefix='/api')

# Database configuration
db_dir = os.path.join(os.path.dirname(__file__), 'database')
os.makedirs(db_dir, exist_ok=True)
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(db_dir, 'app.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# Import all models to ensure proper table creation
from src.models.user_simple import User
from src.models.transaction import Transaction
from src.models.bill import Bill
from src.models.receivable import Receivable, ReceivablePayment, Customer

with app.app_context():
    db.create_all()

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    # Don't serve static files for API routes
    if path.startswith('api/'):
        return {"error": "API route not found"}, 404
        
    static_folder_path = app.static_folder
    if static_folder_path is None:
            return "Static folder not configured", 404

    if path != "" and os.path.exists(os.path.join(static_folder_path, path)):
        return send_from_directory(static_folder_path, path)
    else:
        index_path = os.path.join(static_folder_path, 'index.html')
        if os.path.exists(index_path):
            return send_from_directory(static_folder_path, 'index.html')
        else:
            return "index.html not found", 404

@app.errorhandler(401)
def handle_unauthorized(e):
    return {"error": "Unauthorized access"}, 401

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', '5000')), debug=os.environ.get('FLASK_DEBUG', 'false').lower() == 'true')
