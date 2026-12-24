from flask import Flask, jsonify
from flask_login import LoginManager
from config import Config
from .models import db, User

login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = None

    @login_manager.unauthorized_handler
    def unauthorized():
        from flask import request, redirect
        if request.path.startswith("/api/"):
            return jsonify(error="Login required"), 401
        return redirect("/login")

    @login_manager.user_loader
    def load_user(uid): return db.session.get(User, int(uid))

    from .routes import auth, inventory, billing, customers, purchases, reports, settings, views
    app.register_blueprint(auth.bp)
    app.register_blueprint(inventory.bp)
    app.register_blueprint(billing.bp)
    app.register_blueprint(customers.bp)
    app.register_blueprint(purchases.bp)
    app.register_blueprint(reports.bp)
    app.register_blueprint(settings.bp)
    app.register_blueprint(views.bp)

    @app.route("/health")
    def health(): return jsonify(status="ok")

    with app.app_context():
        db.create_all()
        if not User.query.filter_by(username="admin").first():
            u = User(name="Shop Owner", username="admin", role="owner")
            u.set_password("admin123")
            db.session.add(u)
            db.session.commit()
    return app