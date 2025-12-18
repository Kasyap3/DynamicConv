"""
Utility functions for Dynamic Conversation SDK
"""
import json
import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from pathlib import Path
import hashlib

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def load_json(file_path: Path) -> Optional[Dict[str, Any]]:
    """Load JSON file"""
    try:
        if file_path.exists():
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        logger.error(f"Error loading JSON from {file_path}: {e}")
    return None

def save_json(file_path: Path, data: Dict[str, Any]) -> bool:
    """Save data to JSON file"""
    try:
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, default=str)
        return True
    except Exception as e:
        logger.error(f"Error saving JSON to {file_path}: {e}")
        return False

def get_timestamp() -> str:
    """Get current timestamp as ISO string"""
    return datetime.now().isoformat()

def parse_datetime(dt_str: str) -> Optional[datetime]:
    """Parse datetime from ISO string"""
    try:
        return datetime.fromisoformat(dt_str)
    except Exception:
        return None

def hash_string(text: str) -> str:
    """Generate hash for a string"""
    return hashlib.sha256(text.encode()).hexdigest()[:16]

def merge_dicts(dict1: Dict[str, Any], dict2: Dict[str, Any]) -> Dict[str, Any]:
    """Deep merge two dictionaries"""
    result = dict1.copy()
    for key, value in dict2.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_dicts(result[key], value)
        else:
            result[key] = value
    return result

def filter_recent_items(items: List[Dict[str, Any]], days: int = 7) -> List[Dict[str, Any]]:
    """Filter items from the last N days"""
    cutoff = datetime.now() - timedelta(days=days)
    filtered = []
    for item in items:
        timestamp = item.get('timestamp')
        if timestamp:
            dt = parse_datetime(timestamp) if isinstance(timestamp, str) else timestamp
            if dt and dt >= cutoff:
                filtered.append(item)
    return filtered

def calculate_sentiment_score(text: str) -> float:
    """Simple sentiment score calculation (-1 to 1)"""
    positive_words = ['good', 'great', 'excellent', 'happy', 'wonderful', 'amazing', 'love', 'like']
    negative_words = ['bad', 'terrible', 'awful', 'sad', 'hate', 'dislike', 'angry', 'frustrated']
    
    text_lower = text.lower()
    positive_count = sum(1 for word in positive_words if word in text_lower)
    negative_count = sum(1 for word in negative_words if word in text_lower)
    
    total = positive_count + negative_count
    if total == 0:
        return 0.0
    
    return (positive_count - negative_count) / total

def format_duration(seconds: int) -> str:
    """Format duration in seconds to human-readable string"""
    if seconds < 60:
        return f"{seconds}s"
    elif seconds < 3600:
        return f"{seconds // 60}m {seconds % 60}s"
    else:
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        return f"{hours}h {minutes}m"

def validate_email(email: str) -> bool:
    """Simple email validation"""
    return '@' in email and '.' in email.split('@')[1]

def sanitize_filename(filename: str) -> str:
    """Sanitize filename for filesystem"""
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    return filename

