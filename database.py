"""
Supabase Database Connection and Operations
"""

import logging
from typing import Optional, List
from datetime import datetime
from supabase import create_client, Client
from config import SUPABASE_URL, SUPABASE_KEY, SUPABASE_TABLE

logger = logging.getLogger(__name__)


class SupabaseDB:
    """Supabase database operations"""

    def __init__(self):
        self.client: Optional[Client] = None
        self.connected = False
        self.initialize()

    def initialize(self) -> bool:
        """Initialize Supabase connection"""
        try:
            if not SUPABASE_URL or not SUPABASE_KEY:
                logger.warning("⚠️  Supabase credentials not found. Database operations will be disabled.")
                return False

            self.client = create_client(SUPABASE_URL, SUPABASE_KEY)
            self.connected = True
            logger.info("✓ Supabase connection established")
            return True
        except Exception as e:
            logger.error(f"✗ Failed to connect to Supabase: {str(e)}")
            self.connected = False
            return False

    def save_prediction(
        self,
        input_data: dict,
        approval_score: float,
        approved: bool,
        risk_level: str,
        recommendation: str,
    ) -> Optional[str]:
        """
        Save prediction result to database
        Returns: application ID if successful, None otherwise
        """
        if not self.connected or not self.client:
            logger.warning("Database not connected. Skipping save.")
            return None

        try:
            data = {
                "input_data": input_data,
                "approval_score": approval_score,
                "approved": approved,
                "risk_level": risk_level,
                "recommendation": recommendation,
                "created_at": datetime.utcnow().isoformat(),
            }

            response = self.client.table(SUPABASE_TABLE).insert(data).execute()

            if response.data:
                app_id = response.data[0].get("id")
                logger.info(f"✓ Prediction saved with ID: {app_id}")
                return app_id
            else:
                logger.error("Failed to save prediction - no ID returned")
                return None

        except Exception as e:
            logger.error(f"✗ Error saving prediction: {str(e)}")
            return None

    def get_applications(
        self, page: int = 1, page_size: int = 10
    ) -> Optional[dict]:
        """
        Get applications with pagination
        Returns: dict with items, total, page info
        """
        if not self.connected or not self.client:
            logger.warning("Database not connected. Returning empty list.")
            return {"items": [], "total": 0, "page": page, "page_size": page_size}

        try:
            # Get total count
            count_response = self.client.table(SUPABASE_TABLE).select(
                "count", count="exact"
            ).execute()
            total = count_response.count or 0

            # Get paginated data
            offset = (page - 1) * page_size
            response = (
                self.client.table(SUPABASE_TABLE)
                .select("*")
                .order("created_at", desc=True)
                .range(offset, offset + page_size - 1)
                .execute()
            )

            items = response.data or []
            total_pages = (total + page_size - 1) // page_size

            logger.info(f"✓ Retrieved {len(items)} applications (page {page}/{total_pages})")
            return {
                "items": items,
                "total": total,
                "page": page,
                "page_size": page_size,
                "total_pages": total_pages,
            }

        except Exception as e:
            logger.error(f"✗ Error fetching applications: {str(e)}")
            return {"items": [], "total": 0, "page": page, "page_size": page_size}

    def get_application_by_id(self, app_id: str) -> Optional[dict]:
        """Get single application by ID"""
        if not self.connected or not self.client:
            logger.warning("Database not connected.")
            return None

        try:
            response = (
                self.client.table(SUPABASE_TABLE)
                .select("*")
                .eq("id", app_id)
                .execute()
            )

            if response.data:
                logger.info(f"✓ Retrieved application {app_id}")
                return response.data[0]
            else:
                logger.warning(f"Application {app_id} not found")
                return None

        except Exception as e:
            logger.error(f"✗ Error fetching application: {str(e)}")
            return None


# Global database instance
db = SupabaseDB()
