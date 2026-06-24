from django.apps import AppConfig

class InventoryAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'inventory'

    def ready(self):
       
        from django.db.backends.mysql.features import DatabaseFeatures
        from django.db.backends.base.base import BaseDatabaseWrapper

       
        BaseDatabaseWrapper.check_database_version_supported = lambda self: None

      
        DatabaseFeatures.can_return_columns_from_insert = property(lambda self: False)
        DatabaseFeatures.can_return_rows_from_bulk_insert = property(lambda self: False)