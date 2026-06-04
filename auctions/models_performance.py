"""
Performance tracking models for presentation metrics

Tracks:
1. Bid latency (WebSocket round-trip time)
2. Payment callback processing success rates
"""

from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class BidLatencyLog(models.Model):
    """
    Tracks WebSocket bid latency for p50/p95 metrics
    
    Captures timestamp at each stage:
    - Client sends bid
    - Server processes bid  
    - Server broadcasts to group
    - Client receives update
    """
    item_id = models.IntegerField(db_index=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    
    # Timestamps for latency calculation
    client_send_time = models.DateTimeField(help_text="When client sent the bid")
    server_receive_time = models.DateTimeField(auto_now_add=True, help_text="When server received")
    server_broadcast_time = models.DateTimeField(null=True, blank=True, help_text="When server broadcasted to group")
    
    # Calculated metrics (in milliseconds)
    total_latency_ms = models.IntegerField(null=True, blank=True, help_text="Total round-trip time")
    
    # Bid details
    bid_amount = models.DecimalField(max_digits=12, decimal_places=2)
    success = models.BooleanField(default=True)
    error_message = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['created_at', 'success']),
            models.Index(fields=['item_id', 'created_at']),
        ]
    
    def __str__(self):
        return f"Bid latency {self.total_latency_ms}ms - Item {self.item_id}"


class PaymentCallbackLog(models.Model):
    """
    Tracks mobile money payment callback processing for success rate metrics
    
    Logs each webhook attempt including retries
    """
    PROVIDER_CHOICES = [
        ('flutterwave', 'Flutterwave (MTN/Airtel)'),
        ('stripe', 'Stripe'),
        ('paypal', 'PayPal'),
    ]
    
    STATUS_CHOICES = [
        ('received', 'Received'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('retry', 'Retry'),
    ]
    
    # Payment identification
    payment_id = models.CharField(max_length=255, db_index=True)
    provider = models.CharField(max_length=50, choices=PROVIDER_CHOICES, db_index=True)
    event_id = models.CharField(max_length=255, unique=True, help_text="Provider's unique event ID")
    
    # Processing details
    attempt_number = models.IntegerField(default=1, help_text="Retry attempt number (1 = first attempt)")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='received')
    
    # Verification results
    signature_valid = models.BooleanField(default=False)
    replay_detected = models.BooleanField(default=False)
    
    # Timing
    received_at = models.DateTimeField(auto_now_add=True, db_index=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    processing_time_ms = models.IntegerField(null=True, blank=True)
    
    # Response
    http_status = models.IntegerField(null=True, blank=True)
    error_message = models.TextField(blank=True)
    
    # Raw data for debugging
    raw_payload = models.JSONField(null=True, blank=True)
    
    class Meta:
        ordering = ['-received_at']
        indexes = [
            models.Index(fields=['provider', 'status', 'received_at']),
            models.Index(fields=['payment_id', 'attempt_number']),
        ]
    
    def __str__(self):
        return f"{self.provider} callback - {self.payment_id} (attempt {self.attempt_number})"
    
    @property
    def is_successful(self):
        """Check if callback was successfully processed"""
        return self.status == 'completed' and self.signature_valid and not self.replay_detected
