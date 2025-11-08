from fastapi import APIRouter, HTTPException, status, Depends
from typing import List
from app.models.user import User, UserCreate, UserUpdate
from app.services.user_service import UserService
from app.auth import verify_api_key

router = APIRouter(prefix="/users", tags=["users"])
user_service = UserService()


@router.post("/", response_model=User, status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate, api_key: str = Depends(verify_api_key)):
    """Create a new user. Requires X-API-Key header."""
    created_user = user_service.create_user(user.model_dump())
    return created_user


@router.get("/", response_model=List[User])
def get_all_users(api_key: str = Depends(verify_api_key)):
    """Get all users. Requires X-API-Key header."""
    users = user_service.get_all_users()
    return users


@router.get("/{user_id}", response_model=User)
def get_user(user_id: int, api_key: str = Depends(verify_api_key)):
    """Get a user by ID. Requires X-API-Key header."""
    user = user_service.get_user(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {user_id} not found"
        )
    return user


@router.put("/{user_id}", response_model=User)
def update_user(user_id: int, user: UserUpdate, api_key: str = Depends(verify_api_key)):
    """Update a user by ID. Requires X-API-Key header."""
    update_data = user.model_dump(exclude_unset=True)
    updated_user = user_service.update_user(user_id, update_data)
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {user_id} not found"
        )
    return updated_user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, api_key: str = Depends(verify_api_key)):
    """Delete a user by ID. Requires X-API-Key header."""
    deleted = user_service.delete_user(user_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {user_id} not found"
        )
    return None

