from views.services_view import ServicesView

class ServicesController:
    def __init__(self, main_controller):
        self.main_controller = main_controller
        self.view = ServicesView(self)
