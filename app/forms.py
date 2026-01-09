"""
CyberShield Pro: Form Definitions
WTForms with validation and CSRF protection.

Security Features:
- Input validation (length, format, patterns)
- CSRF tokens on all forms
- Email validation
- Strong password requirements
- File upload validation
"""

from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed, FileRequired
from wtforms import StringField, PasswordField, BooleanField, SubmitField, TextAreaField, SelectField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError, Regexp
import re

class RegistrationForm(FlaskForm):
    """
    User registration form with strong validation.
    
    Password Policy:
    - Minimum 8 characters
    - At least one uppercase letter
    - At least one lowercase letter
    - At least one digit
    - At least one special character
    """
    username = StringField('Username', validators=[
        DataRequired(),
        Length(min=3, max=80, message='Username must be between 3 and 80 characters'),
        Regexp('^[A-Za-z0-9_]+$', message='Username can only contain letters, numbers, and underscores')
    ])
    
    email = StringField('Email', validators=[
        DataRequired(),
        Email(message='Invalid email address'),
        Length(max=120)
    ])
    
    full_name = StringField('Full Name', validators=[
        DataRequired(),
        Length(min=2, max=150)
    ])
    
    password = PasswordField('Password', validators=[
        DataRequired(),
        Length(min=8, message='Password must be at least 8 characters')
    ])
    
    confirm_password = PasswordField('Confirm Password', validators=[
        DataRequired(),
        EqualTo('password', message='Passwords must match')
    ])
    
    submit = SubmitField('Register')
    
    def validate_password(self, field):
        """
        Custom validator for strong password policy.
        Demonstrates importance of password complexity.
        """
        password = field.data
        
        if not re.search(r'[A-Z]', password):
            raise ValidationError('Password must contain at least one uppercase letter')
        
        if not re.search(r'[a-z]', password):
            raise ValidationError('Password must contain at least one lowercase letter')
        
        if not re.search(r'\d', password):
            raise ValidationError('Password must contain at least one digit')
        
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            raise ValidationError('Password must contain at least one special character')

class LoginForm(FlaskForm):
    """
    Login form with CSRF protection.
    Email-based authentication for better security.
    """
    email = StringField('Email', validators=[
        DataRequired()
    ])
    
    password = PasswordField('Password', validators=[
        DataRequired()
    ])
    
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Login')

class FileUploadForm(FlaskForm):
    """
    File upload form for threat scanning.
    Supports large files (up to 300MB).
    """
    file = FileField('Select File', validators=[
        FileRequired(message='Please select a file')
    ])
    
    submit = SubmitField('Scan File')

class EncryptionForm(FlaskForm):
    """
    File encryption form with optional passphrase.
    User can provide passphrase for key derivation or use default encryption.
    """
    file = FileField('Select File to Encrypt', validators=[
        FileRequired(message='Please select a file')
    ])
    
    use_default_passphrase = BooleanField('Encrypt without password (use account-based encryption)', default=False)
    
    passphrase = PasswordField('Encryption Passphrase', validators=[
        Length(min=8, message='Passphrase must be at least 8 characters')
    ])
    
    confirm_passphrase = PasswordField('Confirm Passphrase', validators=[
        EqualTo('passphrase', message='Passphrases must match')
    ])
    
    scan_before_encrypt = BooleanField('Scan with VirusTotal before encrypting', default=True)
    
    submit = SubmitField('Encrypt & Upload')
    
    def validate(self, extra_validators=None):
        """Custom validation to require passphrase if not using default."""
        if not super().validate(extra_validators=extra_validators):
            return False
        
        # If not using default passphrase, require passphrase fields
        if not self.use_default_passphrase.data:
            if not self.passphrase.data:
                self.passphrase.errors.append('Passphrase is required when not using default encryption')
                return False
            if len(self.passphrase.data) < 8:
                self.passphrase.errors.append('Passphrase must be at least 8 characters')
                return False
            if not self.confirm_passphrase.data:
                self.confirm_passphrase.errors.append('Please confirm your passphrase')
                return False
        
        return True

class DecryptionForm(FlaskForm):
    """
    File decryption form.
    Requires correct passphrase to derive decryption key (optional for default-encrypted files).
    """
    passphrase = PasswordField('Decryption Passphrase')
    
    submit = SubmitField('Decrypt & Download')

class UserManagementForm(FlaskForm):
    """
    Admin form for managing users.
    Demonstrates administrative controls.
    """
    user_id = SelectField('User', coerce=int, validators=[DataRequired()])
    action = SelectField('Action', choices=[
        ('activate', 'Activate'),
        ('deactivate', 'Deactivate'),
        ('make_admin', 'Make Admin'),
        ('make_user', 'Make Regular User'),
        ('delete', 'Delete User')
    ], validators=[DataRequired()])
    
    submit = SubmitField('Execute Action')

class InputValidationTestForm(FlaskForm):
    """
    Form for demonstrating input validation vulnerabilities.
    Used in the vulnerabilities demo page.
    """
    test_input = TextAreaField('Test Input', validators=[
        DataRequired(),
        Length(max=500)
    ])
    
    submit = SubmitField('Submit')
