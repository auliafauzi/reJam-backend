from django.contrib import admin
from django import forms
from .models import Band, Conversation, MessageTemplate, Genre, Instrument


class BandAdminForm(forms.ModelForm):
    genre = forms.CharField(
        help_text='Pisahkan dengan koma. Contoh: Akustik, Jazz, Pop',
        widget=forms.TextInput(attrs={'placeholder': 'Akustik, Jazz, Pop'}),
        required=False,
    )

    songlist = forms.CharField(
        help_text='Pisahkan dengan baris baru. Contoh: Coldplay - Yellow',
        widget=forms.Textarea(attrs={'placeholder': 'Coldplay - Yellow\nSheila On 7 - Kita', 'rows': 5}),
        required=False,
    )

    class Meta:
        model = Band
        fields = '__all__'

    def clean_genre(self):
        raw = self.cleaned_data.get('genre', '')
        if isinstance(raw, list):
            return raw
        return [g.strip() for g in raw.split(',') if g.strip()]

    # def __init__(self, *args, **kwargs):
    #     super().__init__(*args, **kwargs)
    #     if self.instance and self.instance.pk:
    #         self.initial['genre'] = ', '.join(self.instance.genre or [])

    def clean_songlist(self):
        raw = self.cleaned_data.get('songlist', '')
        if isinstance(raw, list):
            return raw
        return [s.strip() for s in raw.splitlines() if s.strip()]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.initial['genre'] = ', '.join(self.instance.genre or [])
            self.initial['songlist'] = '\n'.join(self.instance.songlist or [])


@admin.register(Band)
class BandAdmin(admin.ModelAdmin):
    form = BandAdminForm
    list_display = ["nama", "status_request_hapus", "genre", "kota", "kecamatan", "level", "admin", "created_at"]
    search_fields = ["nama", "genre", "kota"]
    list_filter = ["level", "delete_request"]
    autocomplete_fields = ["vokalis", "gitaris", "bassist", "drummer", "admin"]
    fieldsets = (
        ("Info", {"fields": ("nama", "genre", "kota", "kecamatan", "level", "admin")}),
        ("Members", {"fields": ("vokalis", "gitaris", "bassist", "drummer")}),
        ("Rehearsal", {"fields": ("rehersal_place", "rehersal_datetime", "rehearsal_preference")}),
        ("Songlist", {"fields": ("songlist",)}),
    )
    # Tambahkan metode ini untuk menangani otomatisasi Admin
    def save_model(self, request, obj, form, change):
        # Jika ini adalah pembuatan data baru dan field admin kosong
        if not change and not obj.admin:
            try:
                # Menggunakan ID Superadmin yang Anda berikan
                superadmin = User.objects.get(pk='4209a145-3600-4cc2-8c1e-b26dabe360c8')
                obj.admin = superadmin
            except User.DoesNotExist:
                # Fallback jika user tidak ditemukan, biarkan null
                pass
        
        super().save_model(request, obj, form, change)

    def status_request_hapus(self, obj):
        if obj.delete_request:
            return format_html(
                '<span style="color: #fff; background: #dc2626; padding: 4px 8px; '
                'border-radius: 4px; font-weight: bold;">⚠️ PERLU DIHAPUS</span>'
            )
        return format_html('<span style="color: #94a3b8;">Normal</span>')

    status_request_hapus.short_description = "Status Request"


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ["band", "user", "invited_role", "status", "has_replied", "created_at"]
    list_filter = ["has_replied", "status", "band"]
    search_fields = ["band__nama", "user__username", "user__nama_panggung"]
    readonly_fields = ["created_at", "updated_at"]


@admin.register(MessageTemplate)
class MessageTemplateAdmin(admin.ModelAdmin):
    list_display = ["scenario", "order", "content"]
    list_editable = ["order", "content"]
    ordering = ["scenario", "order"]

@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ["name", "is_active"]
    list_editable = ["is_active"]
    search_fields = ["name"]


@admin.register(Instrument)
class InstrumentAdmin(admin.ModelAdmin):
    list_display = ["name", "is_active"]
    list_editable = ["is_active"]
    search_fields = ["name"]


