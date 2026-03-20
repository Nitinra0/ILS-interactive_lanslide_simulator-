# Landslide Simulator - Flask Version

This is a Python/Flask conversion of the Interactive Landslide Simulator PHP application.

## Project Structure

```
landslide_simulator_flask/
├── app.py                 # Main Flask application with all routes
├── models.py             # SQLAlchemy database models
├── config.py             # Configuration settings
├── requirements.txt      # Python dependencies
├── templates/            # Jinja2 HTML templates
│   ├── base.html        # Base template
│   ├── index.html       # Home page
│   ├── consent.html     # Consent form
│   ├── demographic.html # Demographic collection
│   ├── instruction.html # Game instructions
│   ├── game.html        # Main game interface
│   ├── landslide_positive.html
│   ├── landslide_negative.html
│   ├── end.html         # End game summary
│   ├── contact.html     # Contact page
│   └── error.html       # Error page
└── static/              # Static files (CSS, JS, images)
```

## Setup Instructions

### 1. Prerequisites

- Python 3.8+
- MySQL database (same as PHP version)
- pip (Python package manager)

### 2. Installation

1. Navigate to the project directory:

   ```bash
   cd c:\xampp\htdocs\AnkushLinearbelvelent\landslide_simulator_flask
   ```

2. Create a virtual environment (recommended):

   ```bash
   python -m venv venv
   venv\Scripts\activate  # On Windows
   # or: source venv/bin/activate  # On Mac/Linux
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### 3. Database Configuration

Update the database connection string in `config.py`:

```python
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:password@localhost/linearbenevelant'
```

Replace with your actual MySQL credentials if needed.

### 4. Run the Application

```bash
python app.py
```

The application will start at `http://localhost:5000`

## Key Differences from PHP Version

### Advantages

✓ Type-safe Python code
✓ SQLAlchemy ORM (no more raw SQL queries)
✓ Better session management with Flask-Session
✓ Automatic CSRF protection potential
✓ Cleaner URL routing
✓ Reusable template inheritance with Jinja2
✓ Easy to add unit tests

### Migration Notes

1. **Sessions**: Uses Flask session management instead of $\_SESSION
2. **Database**: SQLAlchemy models instead of mysqli queries
3. **Templates**: Jinja2 instead of PHP templating
4. **Form Handling**: Flask request object instead of $_POST/$\_GET
5. **Redirects**: Flask url_for() function for clean URLs

## Routes Mapping

| Purpose             | PHP File               | Flask Route             |
| ------------------- | ---------------------- | ----------------------- |
| Home                | index.php              | /                       |
| Consent             | consent.php            | /consent.php            |
| Database Connection | connect.php            | /connect.php            |
| Demographics        | demographic.php        | /demographic.php        |
| Instructions        | instruction.php        | /instruction.php        |
| Game                | game.php               | /game.php               |
| Process Decision    | process.php            | /process.php            |
| Positive Outcome    | landslide_positive.php | /landslide_positive.php |
| Negative Outcome    | landslide_negative.php | /landslide_negative.php |
| End Game            | end.php                | /end.php                |
| Contact             | contact.php            | /contact.php            |

## Development

### Adding Features

1. Add routes in `app.py`
2. Add templates in `templates/`
3. Add database models in `models.py`

### Database Migrations

To add/modify database tables:

```python
# In app.py
with app.app_context():
    db.create_all()
```

## Production Deployment

For production use:

1. Change `DEBUG = False` in config.py
2. Use a proper WSGI server (Gunicorn, uWSGI)
3. Add proper error logging
4. Use environment variables for sensitive data
5. Set a strong SECRET_KEY

Example with Gunicorn:

```bash
pip install gunicorn
gunicorn app:app
```

## Troubleshooting

### Database Connection Issues

- Verify MySQL is running
- Check database credentials in config.py
- Ensure 'linearbenevelant' database exists

### Port Already in Use

Change port in app.py:

```python
app.run(port=5001)  # Use different port
```

### Session Issues

Clear browser cookies or use incognito mode for testing

## Support

For issues related to the original PHP version or conversion questions, refer to the research team contact information.

## License

Same as original application
