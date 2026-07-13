class Menu:
    """Menu object for settings."""
    def __init__(self):
        self.items = [
            "Set temperature",
            "Set humidity",
            "Back"
            ]
        self.selected = 0
    
    def next(self):
        """Select next item"""
        self.selected = (self.selected + 1) % len(self.items)

    def previous(self):
        """Select previous item"""
        self.selected = (self.selected - 1) % len(self.items)

    def reset(self):
        """Reset selection to first item"""
        self.selected = 0