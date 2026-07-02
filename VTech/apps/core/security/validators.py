from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


class ComplexityValidator:
    def __init__(self, min_length=8, min_upper=1, min_lower=1, min_digit=1, min_special=1):
        self.min_length = min_length
        self.min_upper = min_upper
        self.min_lower = min_lower
        self.min_digit = min_digit
        self.min_special = min_special

    def validate(self, password, user=None):
        errors = []
        if len(password) < self.min_length:
            errors.append(_(f'Password must be at least {self.min_length} characters long.'))
        if self.min_upper and sum(1 for c in password if c.isupper()) < self.min_upper:
            errors.append(_(f'Password must contain at least {self.min_upper} uppercase letter(s).'))
        if self.min_lower and sum(1 for c in password if c.islower()) < self.min_lower:
            errors.append(_(f'Password must contain at least {self.min_lower} lowercase letter(s).'))
        if self.min_digit and sum(1 for c in password if c.isdigit()) < self.min_digit:
            errors.append(_(f'Password must contain at least {self.min_digit} digit(s).'))
        if self.min_special and sum(1 for c in password if not c.isalnum()) < self.min_special:
            errors.append(_(f'Password must contain at least {self.min_special} special character(s).'))
        if errors:
            raise ValidationError(errors)

    def get_help_text(self):
        return _(f'Your password must contain at least {self.min_length} characters, '
                 f'including {self.min_upper} uppercase, {self.min_lower} lowercase, '
                 f'{self.min_digit} digit, and {self.min_special} special character(s).')
