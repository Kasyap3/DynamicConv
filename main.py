"""
Main entry point for Dynamic Conversation SDK
"""
import logging
import sys
from datetime import datetime, timedelta

from config import SDKConfig
from sdk import DynamicConversationSDK

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """Main function to demonstrate SDK usage"""
    logger.info("Starting Dynamic Conversation SDK Demo")
    
    # Initialize configuration
    config = SDKConfig()
    
    # Set platform (can be auto-detected)
    if len(sys.argv) > 1:
        config.platform = sys.argv[1]  # mobile, wearable, desktop
    
    # Initialize SDK
    sdk = DynamicConversationSDK(config)
    
    try:
        # Initialize SDK components
        sdk.initialize()
        
        # Example: Sync data
        logger.info("Syncing user data...")
        sdk.sync_data()
        
        # Example: Chat interaction
        logger.info("\n=== Chat Example ===")
        response = sdk.chat("Hello! How are you today?")
        print(f"Assistant: {response}")
        
        # Example: Schedule an event
        logger.info("\n=== Calendar Example ===")
        event = sdk.schedule_event(
            title="Team Meeting",
            start_time=datetime.now() + timedelta(hours=2),
            end_time=datetime.now() + timedelta(hours=3),
            description="Quarterly team sync"
        )
        print(f"Scheduled event: {event['title']}")
        
        # Example: Get upcoming events
        logger.info("\n=== Upcoming Events ===")
        upcoming = sdk.get_upcoming_events(hours=24)
        print(f"Found {len(upcoming)} upcoming events")
        for event in upcoming:
            print(f"  - {event['title']} at {event['start_time']}")
        
        # Example: Get user context
        logger.info("\n=== User Context ===")
        context = sdk.get_user_context()
        print(f"Recent activities: {len(context.get('recent_activity', []))}")
        print(f"Recent mood entries: {len(context.get('recent_mood', []))}")
        
        # Interactive chat loop
        logger.info("\n=== Interactive Chat ===")
        print("Enter messages (type 'quit' to exit):")
        
        while True:
            user_input = input("\nYou: ").strip()
            if user_input.lower() in ['quit', 'exit', 'q']:
                break
            
            if user_input:
                response = sdk.chat(user_input)
                print(f"Assistant: {response}")
    
    except KeyboardInterrupt:
        logger.info("\nInterrupted by user")
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
    finally:
        sdk.shutdown()
        logger.info("SDK demo completed")

if __name__ == "__main__":
    main()

