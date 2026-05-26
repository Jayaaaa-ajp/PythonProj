import os

from PyQt6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QPushButton, QStackedWidget
from PyQt6.QtGui import QPainter, QBrush, QColor, QPen, QPixmap
from PyQt6.QtCore import Qt, QRectF
from controllers.auth_controller import AuthController
from controllers.guest_controller import GuestController

class LogoWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(160, 100)

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = self.rect().adjusted(8, 8, -8, -8)
        painter.setBrush(QBrush(QColor('#ffffff')))
        painter.setPen(QPen(QColor('#cccccc'), 2))
        painter.drawEllipse(rect)

        # Blue rectangle in the center
        blue_rect = QRectF(rect.center().x() - 14, rect.top() + 16, 28, rect.height() - 32)
        painter.setBrush(QBrush(QColor('#2F5597')))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(blue_rect, 4, 4)

        # Black symbol lines
        painter.setPen(QPen(QColor('#000000'), 4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        center_x = rect.center().x()
        center_y = rect.center().y()
        painter.drawLine(center_x, rect.top() + 22, center_x, rect.bottom() - 22)
        painter.drawLine(center_x - 10, center_y - 18, center_x + 10, center_y - 18)
        painter.drawLine(center_x - 10, center_y + 18, center_x + 10, center_y + 18)
        painter.drawLine(center_x - 18, center_y, center_x + 18, center_y)

        painter.end()

class MainController(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Blue Haven Hotel Management System")
        self.resize(1000, 600)
        
        # Central Widget & Main Layout
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QHBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        self.current_user = None
        self.is_admin = False
        self.page_controllers = {}

        self.setup_sidebar()
        self.setup_right_panel()

        self.auth_controller = AuthController(self)
        self.content_stack.addWidget(self.auth_controller.view)
        self.page_controllers['auth'] = self.auth_controller

        self.show_auth_view()

    def setup_sidebar(self):
        self.sidebar = QFrame()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setFixedWidth(200)
        
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(10, 20, 10, 20)
        sidebar_layout.setSpacing(10)

        # Logo
        logo_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'assets', 'logo.png'))
        logo_label = QLabel()
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_label.setFixedSize(160, 100)
        logo_label.setStyleSheet("background: transparent;")

        pixmap = QPixmap(logo_path)
        if not pixmap.isNull():
            logo_label.setPixmap(pixmap.scaled(140, 90, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            sidebar_layout.addWidget(logo_label, 0, Qt.AlignmentFlag.AlignHCenter)
        else:
            logo_widget = LogoWidget(self.sidebar)
            sidebar_layout.addWidget(logo_widget, 0, Qt.AlignmentFlag.AlignHCenter)

        # Button container so sidebar can refresh based on role
        self.sidebar_button_container = QWidget()
        self.sidebar_button_layout = QVBoxLayout(self.sidebar_button_container)
        self.sidebar_button_layout.setContentsMargins(0, 0, 0, 0)
        self.sidebar_button_layout.setSpacing(0)
        sidebar_layout.addWidget(self.sidebar_button_container)

        self.refresh_sidebar_buttons()

        sidebar_layout.addStretch()

        # Footer
        footer = QLabel("© 2026 Blue Haven Hotel")
        footer.setStyleSheet("color: white; font-size: 9px;")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(footer)

        self.main_layout.addWidget(self.sidebar)

    def setup_right_panel(self):
        self.right_panel = QWidget()
        right_layout = QVBoxLayout(self.right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        self.setup_topbar(right_layout)

        # Stacked Content Area
        self.content_stack = QStackedWidget()
        right_layout.addWidget(self.content_stack)

        self.main_layout.addWidget(self.right_panel)

    def setup_topbar(self, parent_layout):
        self.topbar = QFrame()
        self.topbar.setObjectName("topbar")
        self.topbar.setFixedHeight(60)
        
        self.topbar_layout = QHBoxLayout(self.topbar)
        self.topbar_layout.setContentsMargins(20, 0, 20, 0)

        # Title
        title = QLabel("BLUE HAVEN HOTEL")
        title.setObjectName("topbar_title")
        self.topbar_layout.addWidget(title)

        # Subtitle
        subtitle = QLabel("Luxury Accommodations & World-Class Service")
        subtitle.setObjectName("topbar_subtitle")
        self.topbar_layout.addWidget(subtitle)

        self.topbar_layout.addStretch()

        # Container for dynamic auth buttons
        self.auth_container = QWidget()
        self.auth_layout = QHBoxLayout(self.auth_container)
        self.auth_layout.setContentsMargins(0, 0, 0, 0)
        self.topbar_layout.addWidget(self.auth_container)

        parent_layout.addWidget(self.topbar)
        
        # Set default state
        self.set_topbar_logged_out()

    def set_topbar_logged_out(self):
        # Clear existing widgets
        for i in reversed(range(self.auth_layout.count())): 
            self.auth_layout.itemAt(i).widget().setParent(None)
            
        login_btn = QPushButton("LOGIN")
        login_btn.setProperty("class", "topbar_btn")
        login_btn.clicked.connect(self.show_auth_view)
        
        signup_btn = QPushButton("SIGN UP")
        signup_btn.setProperty("class", "topbar_btn")
        signup_btn.clicked.connect(self.show_signup_view)
        
        self.auth_layout.addWidget(login_btn)
        self.auth_layout.addWidget(signup_btn)

    def set_topbar_logged_in(self, username):
        # Clear existing widgets
        for i in reversed(range(self.auth_layout.count())): 
            self.auth_layout.itemAt(i).widget().setParent(None)
            
        welcome_lbl = QLabel(f"Welcome, {username}")
        welcome_lbl.setStyleSheet("color: white; font-weight: bold; margin-right: 15px;")
        
        logout_btn = QPushButton("LOGOUT")
        logout_btn.setProperty("class", "topbar_btn")
        logout_btn.clicked.connect(self.logout)
        
        self.auth_layout.addWidget(welcome_lbl)
        self.auth_layout.addWidget(logout_btn)

    def logout(self):
        self.current_user = None
        self.is_admin = False
        self.refresh_sidebar_buttons()
        self.show_auth_view()
        self.set_topbar_logged_out()

    def refresh_sidebar_buttons(self):
        # Remove any existing button widgets before rebuilding
        while self.sidebar_button_layout.count():
            item = self.sidebar_button_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(None)

        # Default buttons for users before login and after login
        if self.is_admin:
            buttons = ["HOME", "SERVICES", "RESERVE", "CHECK IN", "CHECK OUT", "ROOM INFO", "PAYMENT", "ADMIN PANEL"]
        elif self.current_user:
            buttons = ["HOME", "SERVICES", "RESERVE"]
        else:
            buttons = ["HOME", "SERVICES"]

        for btn_text in buttons:
            btn = QPushButton(f"  {btn_text}")
            btn.setObjectName("sidebar_btn")
            btn.setProperty("class", "sidebar_btn")
            btn.setCheckable(True)

            # ensure clicked state becomes the active selection
            btn.clicked.connect(lambda checked, b=btn: self.sidebar_button_clicked(b))

            if btn_text == "HOME":
                btn.clicked.connect(self.on_home_clicked)
            elif btn_text == "SERVICES":
                btn.clicked.connect(self.show_services_page)
            elif btn_text == "RESERVE":
                btn.clicked.connect(self.show_reserve_page)
            elif btn_text == "CHECK IN":
                btn.clicked.connect(self.show_check_in_page)
            elif btn_text == "CHECK OUT":
                btn.clicked.connect(self.show_check_out_page)
            elif btn_text == "ROOM INFO":
                btn.clicked.connect(self.show_room_mgmt_page)
            elif btn_text == "PAYMENT":
                btn.clicked.connect(self.show_payment_page)
            elif btn_text == "ADMIN PANEL":
                btn.clicked.connect(self.show_admin_panel_page)

            self.sidebar_button_layout.addWidget(btn)

        # If no active button yet, default to the first button
        if not hasattr(self, 'active_sidebar_button') or self.active_sidebar_button is None:
            first_btn_item = self.sidebar_button_layout.itemAt(0)
            if first_btn_item and first_btn_item.widget():
                first_btn = first_btn_item.widget()
                first_btn.setChecked(False)

    def sidebar_button_clicked(self, btn):
        # Uncheck other buttons
        for i in range(self.sidebar_button_layout.count()):
            w = self.sidebar_button_layout.itemAt(i).widget()
            if w and w is not btn:
                w.setChecked(False)

        # Set the clicked button as active
        btn.setChecked(True)
        self.active_sidebar_button = btn

        # Optionally update topbar or state based on selection
        # (actual page navigation handled by the individual connected handlers)

    def set_current_user(self, user):
        self.current_user = user
        self.is_admin = bool(user.is_admin) if user else False
        self.refresh_sidebar_buttons()

    def _show_page(self, key, creator):
        if key not in self.page_controllers:
            controller = creator()
            self.page_controllers[key] = controller
            self.content_stack.addWidget(controller.view)
        self.content_stack.setCurrentWidget(self.page_controllers[key].view)
        return self.page_controllers[key]

    def show_auth_view(self):
        self.content_stack.setCurrentWidget(self.auth_controller.view)
        self.auth_controller.view.toggle_mode(force_login=True)
        
    def show_signup_view(self):
        self.content_stack.setCurrentWidget(self.auth_controller.view)
        self.auth_controller.view.toggle_mode(force_login=False)

    def on_home_clicked(self):
        # Fallback if no user is set, though they shouldn't click it before log in ideally
        if hasattr(self, 'current_user'):
            self.show_guest_dashboard(self.current_user)
        else:
            self.show_guest_dashboard(None)

    def show_admin_dashboard(self, user):
        # Prevent non-admin users from opening admin dashboard
        if not self.is_admin:
            return

        self.current_user = user
        self.admin_panel_controller = self._show_page('admin_panel', lambda: __import__('controllers.admin_panel_controller', fromlist=['AdminPanelController']).AdminPanelController(self))
        self.content_stack.setCurrentWidget(self.admin_panel_controller.view)

    def show_guest_dashboard(self, user):
        if user:
            self.current_user = user
        self.guest_controller = self._show_page('guest_dashboard', lambda: GuestController(self, user))
        if hasattr(self.guest_controller, 'set_user'):
            self.guest_controller.set_user(user)
        self.content_stack.setCurrentWidget(self.guest_controller.view)

    def show_services_page(self):
        self.services_controller = self._show_page('services', lambda: __import__('controllers.services_controller', fromlist=['ServicesController']).ServicesController(self))

    def show_reserve_page(self):
        self.reserve_controller = self._show_page('reserve', lambda: __import__('controllers.reserve_controller', fromlist=['ReserveController']).ReserveController(self))

    def show_check_in_page(self):
        self.check_in_controller = self._show_page('check_in', lambda: __import__('controllers.check_in_controller', fromlist=['CheckInController']).CheckInController(self))

    def show_check_out_page(self):
        self.check_out_controller = self._show_page('check_out', lambda: __import__('controllers.check_out_controller', fromlist=['CheckOutController']).CheckOutController(self))

    def show_room_mgmt_page(self):
        # Room management is admin-only
        if not self.is_admin:
            return

        self.room_mgmt_controller = self._show_page('room_mgmt', lambda: __import__('controllers.room_mgmt_controller', fromlist=['RoomMgmtController']).RoomMgmtController(self))

    def show_payment_page(self):
        # Payment access is admin-only
        if not self.is_admin:
            return

        self.payment_controller = self._show_page('payment', lambda: __import__('controllers.payment_controller', fromlist=['PaymentController']).PaymentController(self))

    def show_admin_panel_page(self):
        # Admin panel should not be accessible to regular users
        if not self.is_admin:
            return

        self.admin_panel_controller = self._show_page('admin_panel', lambda: __import__('controllers.admin_panel_controller', fromlist=['AdminPanelController']).AdminPanelController(self))
