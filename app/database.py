# app/database.py
import motor.motor_asyncio
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from typing import Optional, Dict, Any
import logging
from fastapi import FastAPI
from app.config import config

logger = logging.getLogger(__name__)

# Global database connection
_db_client: Optional[AsyncIOMotorClient] = None
_db: Optional[AsyncIOMotorDatabase] = None

# ============ Connection Management ============

async def get_database() -> AsyncIOMotorDatabase:
    """
    Get the database connection.
    Returns the MongoDB database instance.
    """
    if _db is None:
        raise RuntimeError("Database not initialized. Call init_database first.")
    return _db

async def get_collection(collection_name: str):
    """
    Get a specific collection from the database.
    
    Args:
        collection_name: Name of the collection (users, resumes, matches)
    
    Returns:
        MongoDB collection instance
    """
    db = await get_database()
    return db[collection_name]

async def init_database(app: FastAPI) -> None:
    """
    Initialize MongoDB connection and create indexes.
    Called during FastAPI startup.
    
    Args:
        app: FastAPI application instance
    """
    global _db_client, _db
    
    try:
        # Get MongoDB URI from config
        mongodb_uri = config.MONGODB_URI
        database_name = config.MONGODB_DATABASE
        
        # Create client with connection pooling
        _db_client = motor.motor_asyncio.AsyncIOMotorClient(
            mongodb_uri,
            maxPoolSize=50,           # Maximum connections in pool
            minPoolSize=10,           # Minimum connections to maintain
            maxIdleTimeMS=60000,      # Close idle connections after 60 seconds
            connectTimeoutMS=10000,   # 10 second connection timeout
            serverSelectionTimeoutMS=10000,  # 10 second server selection timeout
            retryWrites=True,         # Retry write operations
            retryReads=True           # Retry read operations
        )
        
        # Test the connection
        await _db_client.admin.command('ping')
        logger.info(f"✅ Connected to MongoDB at {mongodb_uri.split('@')[-1] if '@' in mongodb_uri else 'localhost'}")
        
        # Get database instance
        _db = _db_client[database_name]
        
        # Store connection in app state for easy access
        app.state.db = _db
        app.state.db_client = _db_client
        
        # Create indexes on all collections
        await _create_indexes(_db)
        
        logger.info(f"✅ Database '{database_name}' ready with indexes")
        
    except Exception as e:
        logger.error(f"❌ Failed to connect to MongoDB: {e}")
        raise

async def _create_indexes(db: AsyncIOMotorDatabase) -> None:
    """
    Create all necessary database indexes for performance.
    
    Args:
        db: MongoDB database instance
    """
    logger.info("Creating database indexes...")
    
    # ============ Users Collection Indexes ============
    users_collection = db.users
    
    # Unique email index for fast lookups and uniqueness constraint
    await users_collection.create_index("email", unique=True)
    logger.debug("  ✓ users.email index (unique)")
    
    # Index for sorting by creation date
    await users_collection.create_index("created_at")
    logger.debug("  ✓ users.created_at index")
    
    # Compound index for active users queries
    await users_collection.create_index([("is_active", 1), ("created_at", -1)])
    logger.debug("  ✓ users.is_active + created_at index")
    
    # ============ Resumes Collection Indexes ============
    resumes_collection = db.resumes
    
    # Index for finding resumes by user
    await resumes_collection.create_index("uploaded_by")
    logger.debug("  ✓ resumes.uploaded_by index")
    
    # Index for sorting by upload date
    await resumes_collection.create_index("uploaded_at")
    logger.debug("  ✓ resumes.uploaded_at index")
    
    # Compound index for user's resumes sorted by date
    await resumes_collection.create_index([("uploaded_by", 1), ("uploaded_at", -1)])
    logger.debug("  ✓ resumes.uploaded_by + uploaded_at index")
    
    # Index for filename search
    await resumes_collection.create_index("filename")
    logger.debug("  ✓ resumes.filename index")
    
    # Text search index for resume content (if you want to search within resumes)
    await resumes_collection.create_index([("content_text", "text")])
    logger.debug("  ✓ resumes.content_text text index")
    
    # ============ Matches Collection Indexes ============
    matches_collection = db.matches
    
    # Index for finding matches by user
    await matches_collection.create_index("user_id")
    logger.debug("  ✓ matches.user_id index")
    
    # Index for sorting by match score (for leaderboard)
    await matches_collection.create_index("match_score")
    logger.debug("  ✓ matches.match_score index")
    
    # Index for finding recent matches
    await matches_collection.create_index("created_at")
    logger.debug("  ✓ matches.created_at index")
    
    # Compound index for user's matches sorted by score
    await matches_collection.create_index([("user_id", 1), ("match_score", -1)])
    logger.debug("  ✓ matches.user_id + match_score index")
    
    # ============ Sessions Collection (for future use) ============
    # Optional: For storing user sessions if needed
    if "sessions" not in await db.list_collection_names():
        await db.create_collection("sessions")
        await db.sessions.create_index([("user_id", 1), ("expires_at", 1)])
        await db.sessions.create_index("expires_at", expireAfterSeconds=0)
        logger.debug("  ✓ sessions collection with TTL index")
    
    logger.info("✅ All database indexes created successfully")

async def close_database(app: FastAPI) -> None:
    """
    Close MongoDB connection during FastAPI shutdown.
    
    Args:
        app: FastAPI application instance
    """
    global _db_client, _db
    
    if _db_client is not None:
        _db_client.close()
        _db = None
        _db_client = None
        logger.info("✅ MongoDB connection closed")

# ============ Helper Functions for Common Operations ============

async def get_user_by_email(email: str) -> Optional[Dict[str, Any]]:
    """
    Helper to get a user by email.
    
    Args:
        email: User's email address
    
    Returns:
        User document or None
    """
    db = await get_database()
    return await db.users.find_one({"email": email.lower()})

async def get_user_by_id(user_id: str) -> Optional[Dict[str, Any]]:
    """
    Helper to get a user by MongoDB ObjectId.
    
    Args:
        user_id: MongoDB ObjectId as string
    
    Returns:
        User document or None
    """
    from bson import ObjectId
    db = await get_database()
    try:
        return await db.users.find_one({"_id": ObjectId(user_id)})
    except:
        return None

async def get_resumes_by_user(email: str, limit: int = 100, skip: int = 0) -> list:
    """
    Helper to get all resumes uploaded by a user.
    
    Args:
        email: User's email address
        limit: Maximum number of resumes to return
        skip: Number of resumes to skip (for pagination)
    
    Returns:
        List of resume documents
    """
    db = await get_database()
    cursor = db.resumes.find({"uploaded_by": email})
    cursor = cursor.sort("uploaded_at", -1).skip(skip).limit(limit)
    return await cursor.to_list(length=limit)

async def save_match_result(user_id: str, job_description: str, results: list) -> Dict[str, Any]:
    """
    Helper to save matching results to database.
    
    Args:
        user_id: User's email or ID
        job_description: The job description used for matching
        results: List of match results
    
    Returns:
        Inserted match document
    """
    from datetime import datetime
    
    db = await get_database()
    match_doc = {
        "user_id": user_id,
        "job_description": job_description,
        "results": results,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await db.matches.insert_one(match_doc)
    match_doc["_id"] = result.inserted_id
    
    return match_doc

async def get_recent_matches(user_id: str, limit: int = 20) -> list:
    """
    Helper to get recent matches for a user.
    
    Args:
        user_id: User's email or ID
        limit: Maximum number of matches to return
    
    Returns:
        List of match documents
    """
    db = await get_database()
    cursor = db.matches.find({"user_id": user_id})
    cursor = cursor.sort("created_at", -1).limit(limit)
    return await cursor.to_list(length=limit)

# ============ Health Check ============
async def check_database_health() -> bool:
    """
    Check if the database connection is healthy.
    
    Returns:
        True if database is responsive, False otherwise
    """
    try:
        if _db_client is None:
            return False
        await _db_client.admin.command('ping')
        return True
    except Exception:
        return False
