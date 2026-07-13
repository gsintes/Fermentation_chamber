"""State of the system."""


class State:
    """State of the system."""

    def __init__(self)-> None:
        """Initialize the state."""
        self._state = {}

    def set(self, key: str, value: float)-> None:
        """Set a value in the state."""
        self._state[key] = value

    def get(self, key: str) -> float:
        """Get a value from the state."""
        return self._state.get(key, 0.0)  # Return 0.0 if the key is not found


    def __repr__(self)-> str:
        """Return a string representation of the state."""
        return f"State({self._state})"