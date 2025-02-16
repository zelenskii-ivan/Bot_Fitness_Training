from typing import Dict
import firebase_admin
from firebase_admin import credentials, firestore
import logging
import os
import json
from firebase_credentials import FIREBASE_CONFIG

logger = logging.getLogger(__name__)

def initialize_firebase():
    """Инициализация Firebase"""
    try:
        if not firebase_admin._apps:
            cred = credentials.Certificate(FIREBASE_CONFIG)
            firebase_admin.initialize_app(cred)
            logger.info("✅ Firebase initialized successfully")
        return firestore.client()
    except Exception as e:
        logger.error(f"❌ Firebase initialization error: {e}")
        return None

# Глобальная инициализация при импорте
db = initialize_firebase()

async def get_user_data(user_id: int) -> Dict:
    """Получает данные пользователя из Firebase"""
    try:
        if not db:
            logger.error("Database not initialized")
            return {}
        doc_ref = db.collection('users').document(str(user_id))
        doc = doc_ref.get()
        return doc.to_dict() if doc.exists else {}
    except Exception as e:
        logger.error(f"Error getting user data: {e}")
        return {}