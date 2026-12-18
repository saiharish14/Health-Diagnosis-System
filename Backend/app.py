from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from config import config
from models import db, bcrypt
from ml_model import diagnosis_model
import os

def create_app(config_name='default'):
    """Application factory pattern"""
    # Set template and static folders to point to Frontend directory
    template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'Frontend'))
    static_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'Frontend'))
    
    app = Flask(__name__, 
                instance_path=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instance'),
                template_folder=template_dir,
                static_folder=static_dir,
                static_url_path='')
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Debug configuration
    app.config['DEBUG'] = False
    app.config['TEMPLATES_AUTO_RELOAD'] = True
    
    # Print paths for debugging
    print(f"Template directory: {template_dir}")
    print(f"Static directory: {static_dir}")
    print(f"Static URL path: {app.static_url_path}")
    
    # Initialize extensions
    db.init_app(app)
    bcrypt.init_app(app)
    migrate = Migrate(app, db)
    jwt = JWTManager(app)
    CORS(app, origins=app.config['CORS_ORIGINS'])
    
    # Register blueprints
    from routes.auth import auth_bp
    from routes.diagnosis import diagnosis_bp
    from routes.hospitals import hospitals_bp
    from routes.appointments import appointments_bp
    from routes.payments import payments_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(diagnosis_bp)
    app.register_blueprint(hospitals_bp)
    app.register_blueprint(appointments_bp)
    app.register_blueprint(payments_bp)
    
    # Error handlers
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({'error': 'Bad request'}), 400
    
    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({'error': 'Unauthorized'}), 401
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Not found'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({'error': 'Internal server error'}), 500
    
    # JWT error handlers
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({'error': 'Token has expired'}), 401
    
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify({'error': 'Invalid token'}), 401
    
    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return jsonify({'error': 'Authorization token is required'}), 401
    
    # Frontend routes (for serving HTML files)
    @app.route("/")
    def home():
        return render_template("index.html")
    
    @app.route("/diagnosis")
    def diagnosis():
        return render_template("diagnosis.html")
    
    @app.route("/hospitals")
    def hospitals():
        return render_template("hospitals.html")
    
    @app.route("/op_registration")
    def op_registration():
        return render_template("op_registration.html")
    
    @app.route("/payment")
    def payment():
        return render_template("payment.html")
    
    @app.route("/receipt")
    def receipt():
        return render_template("receipt.html")
    
    @app.route("/about")
    def about():
        return render_template("about.html")
    
    # API health check
    @app.route("/api/health")
    def health_check():
        return jsonify({
            'status': 'healthy',
            'message': 'Health Diagnosis System API is running'
        })
    
    # Debug route to check static files
    @app.route("/debug/static")
    def debug_static():
        import os
        static_dir = app.static_folder
        css_path = os.path.join(static_dir, 'css', 'style.css')
        return jsonify({
            'static_folder': static_dir,
            'css_path': css_path,
            'css_exists': os.path.exists(css_path),
            'static_url_path': app.static_url_path
        })
    
    # Static file serving route
    @app.route('/css/<path:filename>')
    def css_files(filename):
        return app.send_static_file(f'css/{filename}')
    
    @app.route('/js/<path:filename>')
    def js_files(filename):
        return app.send_static_file(f'js/{filename}')
    
    @app.route('/images/<path:filename>')
    def image_files(filename):
        return app.send_static_file(f'images/{filename}')
    
    # Initialize ML model function
    def initialize_model():
        try:
            # Try to load existing model
            diagnosis_model.load_model()
            print("Loaded existing ML model")
        except FileNotFoundError:
            # Train new model if none exists
            print("Training new ML model...")
            diagnosis_model.train_model()
            diagnosis_model.save_model()
            print("ML model trained and saved")
    
    app.initialize_model = initialize_model
    if diagnosis_model.model is None:
        initialize_model()
    
    return app

# Create app instance
app = create_app()

def main():
    with app.app_context():
        # Create database tables
        db.create_all()
        
        # Initialize sample data
        from utils.seed_data import seed_database
        seed_database()
        
    print("Starting Flask development server...")
    app.run(debug=False, host='127.0.0.1', port=5000, use_reloader=False)

if __name__ == "__main__":
    main()
