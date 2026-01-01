class CalendarCredentials:
    """
    Generic credentials container for different calendar backends.
    Attributes are set dynamically based on kwargs.
    """

    def __init__(self, calendar_type: str, **kwargs):
        self.calendar_type = calendar_type
        for key, value in kwargs.items():
            setattr(self, key, value)

    def __repr__(self):
        # Useful for debugging
        attrs = ", ".join(f"{k}={v!r}" for k, v in self.__dict__.items())
        return f"CalendarCreds({attrs})"
