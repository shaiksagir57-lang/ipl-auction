from django.contrib import admin

# Register your models here.
from .models import Player
from django.contrib import admin
from .models import Player
from .models import Team,Bid,Venue,Post,Trophy,Tournament,PlayerTournament
from django.contrib import admin





class PlayerAdmin(admin.ModelAdmin):
    pass

class TeamAdmin(admin.ModelAdmin):
    pass

class BidAdmin(admin.ModelAdmin):
    pass

class VenueAdmin(admin.ModelAdmin):
    pass

class PostAdmin(admin.ModelAdmin):
    pass

class TrophyAdmin(admin.ModelAdmin):
    list_display = ('title','team','year')
    filter_horizontal = ('players',)
    pass




class PlayerTournamentInline(admin.TabularInline):
    model = PlayerTournament
    extra = 0
    fields = ('player', 'semis_finishes', 'finals_finishes', 'total_finishes')
    readonly_fields = ('total_finishes',)
    ordering = ('player__name',)


@admin.register(Tournament)
class TournamentAdmin(admin.ModelAdmin):
    list_display = ('title','year','category','winner')
    inlines = [PlayerTournamentInline]

admin.site.register(Player, PlayerAdmin)
admin.site.register(Team, TeamAdmin)
admin.site.register(Bid,BidAdmin)
admin.site.register(Venue,VenueAdmin)
admin.site.register(Post,PostAdmin)
admin.site.register(Trophy,TrophyAdmin)
admin.site.register(PlayerTournament)



