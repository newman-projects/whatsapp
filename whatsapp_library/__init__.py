"""
WhatsApp Sender Library
A Python library for automating WhatsApp Web message sending.
"""

from .whatsapp_sender import WhatsAppSender
from .logs import logs

__version__ = "1.0.0"
__all__ = ["WhatsAppSender", "logs"]