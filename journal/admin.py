from django.contrib import admin
from .models import JournalEntry, JournalImage, Topic, TopicImage

class JournalImageInline(admin.TabularInline):
    model = JournalImage
    extra = 1

@admin.register(JournalEntry)
class JournalEntryAdmin(admin.ModelAdmin):
    list_display = ('date', 'mood', 'created_at')
    list_filter = ('mood', 'date')
    search_fields = ('content',)
    inlines = [JournalImageInline]

class TopicImageInline(admin.TabularInline):
    model = TopicImage
    extra = 1

@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('title', 'content')
    inlines = [TopicImageInline]
