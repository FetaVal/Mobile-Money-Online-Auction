import logging
from decimal import Decimal
from datetime import timedelta
from django.utils import timezone
from django.db.models import Count, Sum, Avg, Q
from django.contrib.auth.models import User
from .models import Bid, Item, FraudAlert
from payments.models import Payment
import openai
from django.conf import settings

logger = logging.getLogger(__name__)

class FraudDetectionService:
    
    def __init__(self):
        self.openai_enabled = hasattr(settings, 'OPENAI_API_KEY')
        if self.openai_enabled:
            openai.api_key = settings.OPENAI_API_KEY
    
    def analyze_bid(self, bid):
        alerts = []
        
        alerts.extend(self.detect_rapid_bidding(bid))
        alerts.extend(self.detect_bid_sniping(bid))
        alerts.extend(self.detect_unusual_bid_amount(bid))
        alerts.extend(self.detect_new_account_high_value(bid))
        alerts.extend(self.detect_self_bidding(bid))
        alerts.extend(self.detect_bid_pattern_anomaly(bid))
        
        alerts.extend(self.detect_shill_bidding_patterns(bid))
        alerts.extend(self.detect_low_win_ratio(bid))
        alerts.extend(self.detect_seller_affinity(bid))
        alerts.extend(self.detect_bid_timing_pattern(bid))
        alerts.extend(self.detect_collusive_bidding(bid))
        
        if self.openai_enabled and alerts:
            ai_assessment = self.get_ai_fraud_assessment(bid, alerts)
            if ai_assessment:
                alerts.append(ai_assessment)
        
        for alert in alerts:
            alert.save()
        
        return alerts
    
    def analyze_payment(self, payment):
        alerts = []
        
        alerts.extend(self.detect_failed_payment_pattern(payment))
        alerts.extend(self.detect_unusual_payment_amount(payment))
        alerts.extend(self.detect_multiple_payment_methods(payment.user))
        
        for alert in alerts:
            alert.save()
        
        return alerts
    
    def detect_rapid_bidding(self, bid):
        alerts = []
        window_minutes = settings.RAPID_BIDDING_WINDOW_MINUTES
        threshold = settings.RAPID_BIDDING_THRESHOLD
        time_window = timezone.now() - timedelta(minutes=window_minutes)
        
        recent_bids = Bid.objects.filter(
            bidder=bid.bidder,
            bid_time__gte=time_window
        ).count()
        
        if recent_bids >= threshold:
            alert = FraudAlert(
                user=bid.bidder,
                item=bid.item,
                alert_type='rapid_bidding',
                severity='high',
                description=f'User placed {recent_bids} bids in {window_minutes} minutes (threshold: {threshold}). Possible bot activity.',
                data={
                    'bid_count': recent_bids,
                    'time_window_minutes': window_minutes,
                    'threshold': threshold,
                    'bid_id': bid.id
                }
            )
            alerts.append(alert)
            logger.warning(f"Rapid bidding detected for user {bid.bidder.username}: {recent_bids} bids in {window_minutes} minutes")
        
        return alerts
    
    def detect_bid_sniping(self, bid):
        alerts = []
        
        if bid.item.end_time:
            time_until_end = bid.item.end_time - timezone.now()
            sniping_window = settings.BID_SNIPING_WINDOW_SECONDS
            history_days = settings.BID_SNIPING_HISTORY_DAYS
            threshold = settings.BID_SNIPING_THRESHOLD
            
            if time_until_end.total_seconds() <= sniping_window:
                recent_snipes = 0
                for past_bid in Bid.objects.filter(
                    bidder=bid.bidder,
                    bid_time__gte=timezone.now() - timedelta(days=history_days),
                    item__end_time__isnull=False
                ).select_related('item'):
                    if past_bid.item.end_time:
                        time_diff = past_bid.item.end_time - past_bid.bid_time
                        if time_diff.total_seconds() <= sniping_window:
                            recent_snipes += 1
                
                if recent_snipes >= threshold:
                    alert = FraudAlert(
                        user=bid.bidder,
                        item=bid.item,
                        alert_type='bid_sniping',
                        severity='medium',
                        description=f'User has {recent_snipes} bid snipes in last {history_days} days (threshold: {threshold}).',
                        data={
                            'snipe_count': recent_snipes,
                            'history_days': history_days,
                            'threshold': threshold,
                            'seconds_remaining': time_until_end.total_seconds()
                        }
                    )
                    alerts.append(alert)
        
        return alerts
    
    def detect_unusual_bid_amount(self, bid):
        alerts = []
        
        avg_bid = Bid.objects.filter(item=bid.item).aggregate(Avg('amount'))['amount__avg']
        if avg_bid and bid.amount > avg_bid * Decimal('3.0'):
            alert = FraudAlert(
                user=bid.bidder,
                item=bid.item,
                alert_type='unusual_bid_amount',
                severity='medium',
                description=f'Bid amount {bid.amount} is {bid.amount/avg_bid:.1f}x the average bid ({avg_bid}).',
                data={
                    'bid_amount': float(bid.amount),
                    'average_bid': float(avg_bid),
                    'ratio': float(bid.amount / avg_bid)
                }
            )
            alerts.append(alert)
        
        return alerts
    
    def detect_new_account_high_value(self, bid):
        alerts = []
        
        account_age_days = (timezone.now() - bid.bidder.date_joined).days
        high_value_threshold = Decimal('1000000')
        new_account_days = 7
        
        if account_age_days < new_account_days and bid.amount >= high_value_threshold:
            alert = FraudAlert(
                user=bid.bidder,
                item=bid.item,
                alert_type='new_account_high_value',
                severity='high',
                description=f'New account ({account_age_days} days old) placed high-value bid ({bid.amount}).',
                data={
                    'account_age_days': account_age_days,
                    'bid_amount': float(bid.amount),
                    'threshold': float(high_value_threshold)
                }
            )
            alerts.append(alert)
        
        return alerts
    
    def detect_self_bidding(self, bid):
        alerts = []
        
        if bid.bidder == bid.item.seller:
            alert = FraudAlert(
                user=bid.bidder,
                item=bid.item,
                alert_type='self_bidding',
                severity='critical',
                description='User attempted to bid on their own item.',
                data={'bid_amount': float(bid.amount)}
            )
            alerts.append(alert)
        
        return alerts
    
    def detect_bid_pattern_anomaly(self, bid):
        alerts = []
        
        recent_bids = Bid.objects.filter(
            bidder=bid.bidder,
            bid_time__gte=timezone.now() - timedelta(days=30)
        ).values_list('amount', flat=True)
        
        if len(recent_bids) >= 10:
            amounts = [float(amt) for amt in recent_bids]
            avg = sum(amounts) / len(amounts)
            variance = sum((x - avg) ** 2 for x in amounts) / len(amounts)
            std_dev = variance ** 0.5
            
            if std_dev > 0 and abs(float(bid.amount) - avg) > 3 * std_dev:
                alert = FraudAlert(
                    user=bid.bidder,
                    item=bid.item,
                    alert_type='bid_pattern_anomaly',
                    severity='medium',
                    description=f'Bid amount deviates {abs(float(bid.amount) - avg) / std_dev:.1f} standard deviations from user average.',
                    data={
                        'bid_amount': float(bid.amount),
                        'user_average': avg,
                        'std_dev': std_dev,
                        'sample_size': len(recent_bids)
                    }
                )
                alerts.append(alert)
        
        return alerts
    
    def detect_failed_payment_pattern(self, payment):
        alerts = []
        
        failed_count = Payment.objects.filter(
            user=payment.user,
            status='failed',
            created_at__gte=timezone.now() - timedelta(days=30)
        ).count()
        
        if failed_count >= 3:
            alert = FraudAlert(
                user=payment.user,
                item=None,
                alert_type='failed_payment_pattern',
                severity='high',
                description=f'User has {failed_count} failed payments in last 30 days.',
                data={'failed_payment_count': failed_count}
            )
            alerts.append(alert)
        
        return alerts
    
    def detect_unusual_payment_amount(self, payment):
        alerts = []
        
        if payment.amount >= 5000000:
            alert = FraudAlert(
                user=payment.user,
                item=None,
                alert_type='unusual_payment_amount',
                severity='high',
                description=f'Large payment amount detected: {payment.amount}.',
                data={'payment_amount': float(payment.amount)}
            )
            alerts.append(alert)
        
        return alerts
    
    def detect_multiple_payment_methods(self, user):
        alerts = []
        
        recent_methods = Payment.objects.filter(
            user=user,
            created_at__gte=timezone.now() - timedelta(hours=1)
        ).values('payment_method').distinct().count()
        
        if recent_methods >= 3:
            alert = FraudAlert(
                user=user,
                item=None,
                alert_type='multiple_payment_methods',
                severity='medium',
                description=f'User used {recent_methods} different payment methods in last hour.',
                data={'method_count': recent_methods}
            )
            alerts.append(alert)
        
        return alerts
    
    def detect_shill_bidding_patterns(self, bid):
        alerts = []
        
        seller = bid.item.seller
        bidder_items = Bid.objects.filter(
            bidder=bid.bidder,
            item__seller=seller,
            bid_time__gte=timezone.now() - timedelta(days=60)
        ).values('item').distinct().count()
        
        if bidder_items >= 5:
            alert = FraudAlert(
                user=bid.bidder,
                item=bid.item,
                alert_type='shill_bidding',
                severity='high',
                description=f'User has bid on {bidder_items} items from same seller in 60 days.',
                data={
                    'seller_id': seller.id,
                    'items_bid_on': bidder_items
                }
            )
            alerts.append(alert)
        
        return alerts
    
    def detect_low_win_ratio(self, bid):
        alerts = []
        
        total_bids = Bid.objects.filter(bidder=bid.bidder).count()
        won_items = Item.objects.filter(winner=bid.bidder).count()
        
        if total_bids >= 20:
            win_ratio = won_items / total_bids if total_bids > 0 else 0
            if win_ratio < 0.05:
                alert = FraudAlert(
                    user=bid.bidder,
                    item=bid.item,
                    alert_type='low_win_ratio',
                    severity='medium',
                    description=f'User has very low win ratio: {win_ratio:.1%} ({won_items}/{total_bids}).',
                    data={
                        'win_ratio': win_ratio,
                        'total_bids': total_bids,
                        'won_items': won_items
                    }
                )
                alerts.append(alert)
        
        return alerts
    
    def detect_seller_affinity(self, bid):
        alerts = []
        
        seller = bid.item.seller
        total_bids = Bid.objects.filter(bidder=bid.bidder).count()
        seller_bids = Bid.objects.filter(bidder=bid.bidder, item__seller=seller).count()
        
        if total_bids >= 10 and seller_bids / total_bids > 0.7:
            alert = FraudAlert(
                user=bid.bidder,
                item=bid.item,
                alert_type='seller_affinity',
                severity='high',
                description=f'{seller_bids}/{total_bids} ({seller_bids/total_bids:.1%}) of bids are on this seller items.',
                data={
                    'seller_id': seller.id,
                    'seller_bids': seller_bids,
                    'total_bids': total_bids,
                    'affinity_ratio': seller_bids / total_bids
                }
            )
            alerts.append(alert)
        
        return alerts
    
    def detect_bid_timing_pattern(self, bid):
        alerts = []
        
        recent_bids = Bid.objects.filter(
            bidder=bid.bidder,
            bid_time__gte=timezone.now() - timedelta(days=30)
        ).select_related('item')
        
        early_bids = 0
        final_bids = 0
        
        for b in recent_bids:
            if b.item.end_time:
                time_until_end = b.item.end_time - b.bid_time
                if time_until_end.total_seconds() > 3600:
                    early_bids += 1
                elif time_until_end.total_seconds() < 300:
                    final_bids += 1
        
        total = recent_bids.count()
        if total >= 10 and early_bids / total > 0.8:
            alert = FraudAlert(
                user=bid.bidder,
                item=bid.item,
                alert_type='bid_timing_pattern',
                severity='medium',
                description=f'User bids early but rarely in final stage ({early_bids}/{total} early).',
                data={
                    'early_bids': early_bids,
                    'final_bids': final_bids,
                    'total_bids': total
                }
            )
            alerts.append(alert)
        
        return alerts
    
    def detect_collusive_bidding(self, bid):
        alerts = []
        
        same_item_bidders = Bid.objects.filter(item=bid.item).values_list('bidder', flat=True).distinct()
        
        common_items_count = 0
        for other_bidder_id in same_item_bidders:
            if other_bidder_id != bid.bidder.id:
                common_items = Bid.objects.filter(
                    bidder=bid.bidder,
                    item__in=Bid.objects.filter(bidder_id=other_bidder_id).values('item')
                ).values('item').distinct().count()
                
                if common_items >= 5:
                    common_items_count = common_items
                    alert = FraudAlert(
                        user=bid.bidder,
                        item=bid.item,
                        alert_type='collusive_bidding',
                        severity='high',
                        description=f'User and another bidder have bid on {common_items} same items.',
                        data={
                            'other_bidder_id': other_bidder_id,
                            'common_items': common_items
                        }
                    )
                    alerts.append(alert)
                    break
        
        return alerts
    
    def get_ai_fraud_assessment(self, bid, alerts):
        if not self.openai_enabled:
            return None
        
        try:
            alert_summary = "\n".join([f"- {a.alert_type}: {a.description}" for a in alerts])
            
            prompt = f'''Analyze this auction bid for fraud risk:
Bidder: User #{bid.bidder.id} (account age: {(timezone.now() - bid.bidder.date_joined).days} days)
Item: {bid.item.title} (current price: {bid.item.current_price})
Bid amount: {bid.amount}

Detected alerts:
{alert_summary}

Provide a risk assessment (LOW/MEDIUM/HIGH) and brief explanation.'''
            
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=150,
                temperature=0.3
            )
            
            ai_text = response.choices[0].message.content.strip()
            
            severity = 'medium'
            if 'HIGH' in ai_text.upper():
                severity = 'high'
            elif 'LOW' in ai_text.upper():
                severity = 'low'
            
            return FraudAlert(
                user=bid.bidder,
                item=bid.item,
                alert_type='ai_assessment',
                severity=severity,
                description=f'AI Assessment: {ai_text}',
                data={'prompt': prompt, 'response': ai_text}
            )
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            return None
    
    def get_user_fraud_score(self, user):
        unresolved_alerts = FraudAlert.objects.filter(
            user=user,
            resolved=False
        ).count()
        
        account_age_days = (timezone.now() - user.date_joined).days
        
        score = 0
        
        score += unresolved_alerts * 10
        
        if account_age_days < 30:
            score += 20
        elif account_age_days < 90:
            score += 10
        
        high_severity_alerts = FraudAlert.objects.filter(
            user=user,
            severity='high',
            resolved=False
        ).count()
        score += high_severity_alerts * 15
        
        critical_alerts = FraudAlert.objects.filter(
            user=user,
            severity='critical',
            resolved=False
        ).count()
        score += critical_alerts * 30
        
        return min(score, 100)
