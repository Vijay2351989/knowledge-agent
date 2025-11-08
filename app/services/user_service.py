from typing import List, Optional, Dict, Any
from app.services.user_storage import UserStorage


class UserService:
    def __init__(self):
        self.storage = UserStorage()

    def create_user(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new user."""
        return self.storage.create(user_data)

    def get_user(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Get a user by ID."""
        return self.storage.get_by_id(user_id)

    def get_all_users(self) -> List[Dict[str, Any]]:
        """Get all users."""
        return self.storage.get_all()

    def update_user(self, user_id: int, user_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update a user by ID."""
        return self.storage.update(user_id, user_data)

    def delete_user(self, user_id: int) -> bool:
        """Delete a user by ID."""
        return self.storage.delete(user_id)

