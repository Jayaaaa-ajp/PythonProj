from views.auth_view import AuthView
from models.user import User

class AuthController:
    def __init__(self, main_controller):
        self.main_controller = main_controller
        self.view = AuthView(self)

    def login(self, email, password):
        if not email or not password:
            self.view.display_error("Please enter both email and password.")
            return

        user = User.authenticate(email, password)
        if user:
            self.view.display_message(f"Login successful! Welcome, {user.name}.")
            self.main_controller.set_current_user(user)
            self.main_controller.set_topbar_logged_in(user.name)
            if user.is_admin:
                self.main_controller.show_admin_dashboard(user)
            else:
                self.main_controller.show_guest_dashboard(user)
        else:
            self.view.display_error("Invalid credentials or account not found.")

    def register(self, email, name, password):
        if not email or not password or not name:
            self.view.display_error("Please enter name, email and password to register.")
            return

        contact = "000000"
        address = "N/A"
        if User.register(email, name, password, contact, address, is_admin=0):
            self.view.display_message("Registration successful. You can now login.")
            self.view.toggle_mode(force_login=True)
        else:
            self.view.display_error("Registration failed. Email might already exist.")
