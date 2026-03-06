"""
Supabase Client Utility
Manages Supabase connection and authentication
"""
from supabase import create_client, Client
from config import settings
import logging

logger = logging.getLogger(__name__)


class SupabaseClient:
    """Singleton Supabase client"""
    
    _instance: Client = None
    _admin_instance: Client = None
    
    @classmethod
    def get_client(cls) -> Client:
        """Get or create Supabase client instance"""
        if cls._instance is None:
            try:
                cls._instance = create_client(
                    supabase_url=settings.SUPABASE_URL,
                    supabase_key=settings.SUPABASE_KEY
                )
                logger.info("Supabase client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Supabase client: {e}")
                raise
        return cls._instance
    
    @classmethod
    def get_admin_client(cls) -> Client:
        """Get Supabase client with service role key (admin privileges)"""
        if cls._admin_instance is None:
            try:
                cls._admin_instance = create_client(
                    supabase_url=settings.SUPABASE_URL,
                    supabase_key=settings.SUPABASE_SERVICE_KEY
                )
                logger.info("Supabase admin client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Supabase admin client: {e}")
                raise
        return cls._admin_instance


# Convenience function to get client
def get_supabase() -> Client:
    """Get Supabase client instance"""
    return SupabaseClient.get_client()


def get_supabase_admin() -> Client:
    """Get Supabase admin client instance"""
    return SupabaseClient.get_admin_client()
