from django.contrib import admin

from .models import HazardReport, Trail, TrailReview

admin.site.register(Trail)
admin.site.register(TrailReview)
admin.site.register(HazardReport)
