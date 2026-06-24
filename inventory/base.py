from django.db.backends.mysql.base import DatabaseWrapper as MySQLDatabaseWrapper
from django.db.backends.mysql.features import DatabaseFeatures as MySQLDatabaseFeatures

class PatchedDatabaseFeatures(MySQLDatabaseFeatures):
    # Django-விடம் இந்த MariaDB-க்கு RETURNING சின்டாக்ஸ் தெரியாது என்று அடித்துக் கூறுகிறோம்
    @property
    def can_return_columns_from_insert(self):
        return False

    @property
    def can_return_rows_from_bulk_insert(self):
        return False

class DatabaseWrapper(MySQLDatabaseWrapper):
    features_class = PatchedDatabaseFeatures
    
    # வெர்ஷன் செக்கிங் எர்ரரையும் இதிலேயே சரிசெய்துவிடுகிறோம்
    def check_database_version_supported(self):
        pass