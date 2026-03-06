"""Main bot application with scheduler."""
import logging
import time
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

from config_loader import Config
from data_fetchers import DataFetcherFactory
from alert_engine import AlertEngine
from notifiers import NotificationManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/alert_bot.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class AlertBot:
    """Main alert bot class with scheduler."""

    def __init__(self, config_path: str = "config.yaml"):
        """Initialize alert bot.

        Args:
            config_path: Path to configuration file
        """
        logger.info("Initializing Alert Bot...")

        # Load configuration
        self.config = Config(config_path)

        # Initialize data fetchers
        self.data_fetchers = {}
        self._initialize_data_fetchers()

        # Initialize alert engine
        self.alert_engine = AlertEngine(self.config.config, self.data_fetchers)

        # Initialize notification manager
        self.notification_manager = NotificationManager(self.config.config)

        # Initialize scheduler
        self.scheduler = BackgroundScheduler()
        self._setup_scheduler()

        logger.info("Alert Bot initialized successfully")

    def _initialize_data_fetchers(self):
        """Initialize data fetchers for different sources."""
        try:
            # Binance fetcher
            self.data_fetchers['binance'] = DataFetcherFactory.create_fetcher(
                'binance', self.config.config
            )
            logger.info("Binance data fetcher initialized")
        except Exception as e:
            logger.warning(f"Failed to initialize Binance fetcher: {e}")

        try:
            # Yahoo Finance fetcher
            self.data_fetchers['yahoo'] = DataFetcherFactory.create_fetcher(
                'yahoo', self.config.config
            )
            logger.info("Yahoo Finance data fetcher initialized")
        except Exception as e:
            logger.warning(f"Failed to initialize Yahoo Finance fetcher: {e}")

    def _setup_scheduler(self):
        """Setup the job scheduler."""
        check_interval = self.config.get('scheduler.check_interval', 60)

        self.scheduler.add_job(
            func=self.check_and_alert,
            trigger=IntervalTrigger(seconds=check_interval),
            id='check_alerts',
            name='Check alerts and send notifications',
            replace_existing=True
        )

        logger.info(f"Scheduler configured to check alerts every {check_interval} seconds")

    def check_and_alert(self):
        """Check all alert rules and send notifications."""
        try:
            logger.debug("Checking alert rules...")

            # Check all alerts
            triggered_alerts = self.alert_engine.check_alerts()

            # Send notifications for triggered alerts
            for alert in triggered_alerts:
                logger.info(f"Alert triggered: {alert['name']}")
                self.notification_manager.send_alert(alert)

            if triggered_alerts:
                logger.info(f"Processed {len(triggered_alerts)} alert(s)")
            else:
                logger.debug("No alerts triggered")

        except Exception as e:
            logger.error(f"Error in check_and_alert: {e}", exc_info=True)

    def start(self):
        """Start the alert bot."""
        logger.info("Starting Alert Bot...")

        # Start scheduler
        self.scheduler.start()
        logger.info("Scheduler started")

        # Send test notification (optional)
        if self.config.get('send_startup_notification', False):
            startup_message = {
                'name': 'Startup',
                'message': f"🤖 Alert Bot Started\n\nBot is now monitoring your configured assets.\nTime: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            }
            self.notification_manager.send_alert(startup_message)

        logger.info("Alert Bot is running. Press Ctrl+C to stop.")

        try:
            # Keep the main thread alive
            while True:
                time.sleep(1)
        except (KeyboardInterrupt, SystemExit):
            logger.info("Shutting down Alert Bot...")
            self.stop()

    def stop(self):
        """Stop the alert bot."""
        logger.info("Stopping scheduler...")
        self.scheduler.shutdown()
        logger.info("Alert Bot stopped")

    def test_notifications(self):
        """Send test notifications to all enabled channels."""
        logger.info("Sending test notifications...")
        self.notification_manager.send_test_message()
        logger.info("Test notifications sent")

    def run_single_check(self):
        """Run a single alert check (useful for testing)."""
        logger.info("Running single alert check...")
        self.check_and_alert()
        logger.info("Single check completed")


def main():
    """Main entry point."""
    import sys
    import os

    # Create logs directory if it doesn't exist
    os.makedirs('logs', exist_ok=True)

    # Check for command line arguments
    if len(sys.argv) > 1:
        command = sys.argv[1]

        if command == 'test':
            # Test notifications
            bot = AlertBot()
            bot.test_notifications()
            return
        elif command == 'check':
            # Run single check
            bot = AlertBot()
            bot.run_single_check()
            return
        elif command == '--help' or command == '-h':
            print("Crypto/Stock Alert Bot")
            print("\nUsage:")
            print("  python bot.py          - Start the bot")
            print("  python bot.py test     - Send test notifications")
            print("  python bot.py check    - Run a single alert check")
            print("  python bot.py --help   - Show this help message")
            return

    # Start the bot normally
    bot = AlertBot()
    bot.start()


if __name__ == '__main__':
    main()
