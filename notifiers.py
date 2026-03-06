"""Notification handlers for sending alerts via various channels."""
import logging
from abc import ABC, abstractmethod
from typing import Dict, Any
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

try:
    import requests
except ImportError:
    requests = None

try:
    from twilio.rest import Client as TwilioClient
except ImportError:
    TwilioClient = None

logger = logging.getLogger(__name__)


class Notifier(ABC):
    """Abstract base class for notifiers."""

    @abstractmethod
    def send(self, message: str) -> bool:
        """Send notification.

        Args:
            message: Message to send

        Returns:
            True if successful
        """
        pass


class TelegramNotifier(Notifier):
    """Send notifications via Telegram."""

    def __init__(self, bot_token: str, chat_id: str):
        """Initialize Telegram notifier.

        Args:
            bot_token: Telegram bot token
            chat_id: Telegram chat ID
        """
        if requests is None:
            raise ImportError("requests is not installed. Install it with: pip install requests")

        self.bot_token = bot_token
        self.chat_id = chat_id
        self.api_url = f"https://api.telegram.org/bot{bot_token}"

    def send(self, message: str) -> bool:
        """Send message via Telegram.

        Args:
            message: Message to send

        Returns:
            True if successful
        """
        try:
            url = f"{self.api_url}/sendMessage"
            payload = {
                'chat_id': self.chat_id,
                'text': message,
                'parse_mode': 'HTML',
            }
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            logger.info("Telegram notification sent successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to send Telegram notification: {e}")
            return False


class DiscordNotifier(Notifier):
    """Send notifications via Discord webhook."""

    def __init__(self, webhook_url: str):
        """Initialize Discord notifier.

        Args:
            webhook_url: Discord webhook URL
        """
        if requests is None:
            raise ImportError("requests is not installed. Install it with: pip install requests")

        self.webhook_url = webhook_url

    def send(self, message: str) -> bool:
        """Send message via Discord webhook.

        Args:
            message: Message to send

        Returns:
            True if successful
        """
        try:
            payload = {
                'content': message,
                'username': 'Alert Bot',
            }
            response = requests.post(self.webhook_url, json=payload, timeout=10)
            response.raise_for_status()
            logger.info("Discord notification sent successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to send Discord notification: {e}")
            return False


class EmailNotifier(Notifier):
    """Send notifications via email."""

    def __init__(self, smtp_server: str, smtp_port: int, sender_email: str,
                 sender_password: str, recipient_emails: list):
        """Initialize email notifier.

        Args:
            smtp_server: SMTP server address
            smtp_port: SMTP port
            sender_email: Sender email address
            sender_password: Sender email password
            recipient_emails: List of recipient email addresses
        """
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.sender_email = sender_email
        self.sender_password = sender_password
        self.recipient_emails = recipient_emails

    def send(self, message: str) -> bool:
        """Send message via email.

        Args:
            message: Message to send

        Returns:
            True if successful
        """
        try:
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = ', '.join(self.recipient_emails)
            msg['Subject'] = 'Crypto/Stock Alert Bot Notification'

            msg.attach(MIMEText(message, 'plain'))

            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)

            logger.info("Email notification sent successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to send email notification: {e}")
            return False


class SMSNotifier(Notifier):
    """Send notifications via SMS using Twilio."""

    def __init__(self, account_sid: str, auth_token: str, from_number: str,
                 to_numbers: list):
        """Initialize SMS notifier.

        Args:
            account_sid: Twilio account SID
            auth_token: Twilio auth token
            from_number: Twilio phone number
            to_numbers: List of recipient phone numbers
        """
        if TwilioClient is None:
            raise ImportError("twilio is not installed. Install it with: pip install twilio")

        self.client = TwilioClient(account_sid, auth_token)
        self.from_number = from_number
        self.to_numbers = to_numbers

    def send(self, message: str) -> bool:
        """Send message via SMS.

        Args:
            message: Message to send

        Returns:
            True if successful
        """
        try:
            success = True
            for to_number in self.to_numbers:
                try:
                    self.client.messages.create(
                        body=message,
                        from_=self.from_number,
                        to=to_number
                    )
                    logger.info(f"SMS sent to {to_number}")
                except Exception as e:
                    logger.error(f"Failed to send SMS to {to_number}: {e}")
                    success = False

            return success
        except Exception as e:
            logger.error(f"Failed to send SMS notifications: {e}")
            return False


class NotificationManager:
    """Manager for handling multiple notification channels."""

    def __init__(self, config: Dict[str, Any]):
        """Initialize notification manager.

        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.notifiers = self._create_notifiers()

    def _create_notifiers(self) -> list:
        """Create notifiers based on configuration.

        Returns:
            List of Notifier instances
        """
        notifiers = []
        notifications_config = self.config.get('notifications', {})

        # Telegram
        if notifications_config.get('telegram', {}).get('enabled', False):
            try:
                telegram_config = notifications_config['telegram']
                notifiers.append(TelegramNotifier(
                    bot_token=telegram_config['bot_token'],
                    chat_id=telegram_config['chat_id']
                ))
                logger.info("Telegram notifier initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Telegram notifier: {e}")

        # Discord
        if notifications_config.get('discord', {}).get('enabled', False):
            try:
                discord_config = notifications_config['discord']
                notifiers.append(DiscordNotifier(
                    webhook_url=discord_config['webhook_url']
                ))
                logger.info("Discord notifier initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Discord notifier: {e}")

        # Email
        if notifications_config.get('email', {}).get('enabled', False):
            try:
                email_config = notifications_config['email']
                notifiers.append(EmailNotifier(
                    smtp_server=email_config['smtp_server'],
                    smtp_port=email_config['smtp_port'],
                    sender_email=email_config['sender_email'],
                    sender_password=email_config['sender_password'],
                    recipient_emails=email_config['recipient_emails']
                ))
                logger.info("Email notifier initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Email notifier: {e}")

        # SMS
        if notifications_config.get('sms', {}).get('enabled', False):
            try:
                sms_config = notifications_config['sms']
                notifiers.append(SMSNotifier(
                    account_sid=sms_config['twilio_account_sid'],
                    auth_token=sms_config['twilio_auth_token'],
                    from_number=sms_config['twilio_phone_number'],
                    to_numbers=sms_config['recipient_phone_numbers']
                ))
                logger.info("SMS notifier initialized")
            except Exception as e:
                logger.error(f"Failed to initialize SMS notifier: {e}")

        return notifiers

    def send_alert(self, alert: Dict[str, str]) -> None:
        """Send alert to all enabled notification channels.

        Args:
            alert: Alert dictionary with message
        """
        message = alert.get('message', '')

        if not message:
            logger.warning("Empty alert message, skipping notification")
            return

        logger.info(f"Sending alert: {alert.get('name')}")

        for notifier in self.notifiers:
            try:
                notifier.send(message)
            except Exception as e:
                logger.error(f"Error sending notification via {notifier.__class__.__name__}: {e}")

    def send_test_message(self) -> None:
        """Send test message to all channels."""
        test_message = "🤖 Alert Bot Test\n\nThis is a test notification from your Crypto/Stock Alert Bot."

        logger.info("Sending test messages to all notification channels")

        for notifier in self.notifiers:
            try:
                notifier.send(test_message)
            except Exception as e:
                logger.error(f"Error sending test message via {notifier.__class__.__name__}: {e}")
