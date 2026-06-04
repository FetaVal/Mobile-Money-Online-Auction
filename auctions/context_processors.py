from .models import BackgroundMedia


def background_media(request):
    """
    Context processor to inject background media for different pages.
    Returns backgrounds dict with keys: 'login', 'register', 'password_reset', 'home_hero'
    """
    backgrounds = {}
    
    try:
        slots = ['login', 'register', 'password_reset', 'home_hero']
        
        for slot in slots:
            try:
                media = BackgroundMedia.objects.filter(slot=slot, is_active=True).first()
                backgrounds[slot] = media
            except BackgroundMedia.DoesNotExist:
                backgrounds[slot] = None
    except Exception:
        pass
    
    return {'backgrounds': backgrounds}
