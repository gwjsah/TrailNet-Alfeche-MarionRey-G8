from django.contrib import admin

from .models import ChatMessage, EventRSVP, RideEvent

admin.site.register(RideEvent)
admin.site.register(EventRSVP)
admin.site.register(ChatMessage)
