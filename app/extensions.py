"""Application extensions registry.

This module initializes and exposes Flask extensions used across the app.
"""

from __future__ import annotations

from flask_marshmallow import Marshmallow
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

db: SQLAlchemy = SQLAlchemy()
migrate: Migrate = Migrate()
ma: Marshmallow = Marshmallow()
