class CLIView:
    def display_message(self, message):
        print(f"\n{message}")

    def display_error(self, error):
        print(f"\n[ERROR] {error}")
        
    def get_input(self, prompt):
        return input(prompt)
