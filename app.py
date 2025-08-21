"""Main application entry point for Fairgreen Service Management System."""

import os
from fairgreen import create_app

# Create Flask application instance
app = create_app()

if __name__ == '__main__':
    # Set PyMySQL to be used with SQLAlchemy
    import pymysql
    pymysql.install_as_MySQLdb()
    
    app.run(debug=True, host='0.0.0.0', port=5001)
