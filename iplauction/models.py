# auction/models.py
from django.db import models
from django.db.models import Sum
from datetime import date
import uuid
from django.db.models import Sum, F, IntegerField, ExpressionWrapper




class Team(models.Model):
    name = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    picture = models.ImageField(upload_to='team_pics/', null=True, blank=True)

    def __str__(self):
        return self.name
    
    @property
    def players(self):
        # Retrieve the player names associated with the team's bids
        return [bid.player.name for bid in self.bid_set.all()]
    
    def squad_count(self):
        return self.bid_set.count()
    
    def total_amount_spent(self):
        bids = self.bid_set.filter(amount__gt=0)
        total_spent = bids.aggregate(Sum('amount'))['amount__sum'] or 0
        return float(self.amount - total_spent) 
    
    

class Player(models.Model):
    name=models.CharField(max_length=100)
    
    
    playertype = models.CharField(max_length=20, choices=[
        ('IGL', 'IGL'),
        ('Assaulter', 'Assaulter'),
        ('Support', 'Support'),
    ])
    base_price = models.DecimalField(max_digits=10, decimal_places=2)
    picture = models.ImageField(upload_to='player_pics/', null=True, blank=True)
    
    dob = models.DateField(null=True, blank=True)
    batting_style = models.CharField(max_length=100, choices=[
        ('Right-Handed-Bat', 'Right-Handed-Bat'),
        ('Left-Handed-Bat', 'Left-Handed-Bat'),
        
    ])
    runs_scored = models.IntegerField(default=0)
    wickets_taken = models.IntegerField(default=0)
    matches_played = models.IntegerField(default=0)
    
    international_team_name = models.CharField(max_length=100, blank=True)
    bgmi_team_name = models.CharField(max_length=100, blank=True)
    finishes = models.IntegerField(default=0)
    international_finishes = models.IntegerField(default=0)
    international_matches = models.IntegerField(default=0)
    

    @property
    def total_tournament_finishes(self):
        """
        Sum of all semis+finals finishes across all tournaments this player played
        """
        
        agg = self.tournament_stats.aggregate(
            total=Sum(F('semis_finishes') + F('finals_finishes'), output_field=IntegerField())
        )
        return agg['total'] or 0

    @property
    def total_finishes(self):
        """
        Total finishes = tournament finishes + international finishes
        """
        return self.total_tournament_finishes + self.international_finishes 
    
    
    def __str__(self):
        return self.name
    
    def calculate_age(self):
        if self.dob:
            today = date.today()
            age = today.year - self.dob.year - ((today.month, today.day) < (self.dob.month, self.dob.day))
            return age
        return None
    def average_runs_per_match(self):
        if self.matches_played != 0:
            return round(self.runs_scored / self.matches_played, 2)
        else:
            return 0
        
    def official_finishes(self):
        return self.finishes + self.international_finishes + self.total_tournament_finishes
    
    def save(self, *args, **kwargs):
        # Convert the name to uppercase before saving
        self.name = self.name.upper()
        super(Player, self).save(*args, **kwargs)



class Trophy(models.Model):
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='trophies')
    title = models.CharField(max_length=200)
    year = models.IntegerField()
    picture = models.ImageField(upload_to='team_pics/', null=True, blank=True)
    
    players = models.ManyToManyField("Player", related_name="trophies")

    def __str__(self):
        return f"{self.title} - {self.team.name} ({self.year})"

class Tournament(models.Model):
    CATEGORY_CHOICES = (
        ('official','Official'),
        ('unofficial','Unofficial'),
    )

    title = models.CharField(max_length=200)
    year = models.IntegerField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)

    picture = models.ImageField(upload_to='tournament_pics/', null=True, blank=True)

    semis_finishes = models.IntegerField(default=0)
    finals_finishes = models.IntegerField(default=0)

    @property
    def total_finishes(self):
        return self.semis_finishes + self.finals_finishes

    winner = models.ForeignKey(Team, on_delete=models.SET_NULL, null=True, blank=True, related_name='win_tournaments')
    first_runner = models.ForeignKey(Team, on_delete=models.SET_NULL, null=True, blank=True, related_name='fr_tournaments')
    second_runner = models.ForeignKey(Team, on_delete=models.SET_NULL, null=True, blank=True, related_name='sr_tournaments')

    players = models.ManyToManyField(Player, related_name="tournaments")

    def __str__(self):
        return f"{self.title} ({self.year})"



class PlayerTournament(models.Model):
    tournament = models.ForeignKey(Tournament, on_delete=models.CASCADE, related_name="player_stats")
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="tournament_stats")
    semis_finishes = models.IntegerField(default=0)
    finals_finishes = models.IntegerField(default=0)

    class Meta:
        unique_together = ("tournament", "player")
        ordering = ("-semis_finishes", "-finals_finishes")

    @property
    def total_finishes(self):
        return (self.semis_finishes or 0) + (self.finals_finishes or 0)

    def __str__(self):
        return f"{self.player.name} in {self.tournament.title} ({self.total_finishes})"



class Bid(models.Model):
    player = models.ForeignKey(Player, on_delete=models.CASCADE)
    bidder = models.ForeignKey(Team, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.bidder.name} bids {self.amount} for {self.player.name}"

# auction/models.py

# auction/models.py
class Match(models.Model):
    batting_team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='batting_team')
    bowling_team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='bowling_team')
    team_score = models.IntegerField(default=0)
    overs = models.FloatField(default=0)

    def __str__(self):
        return f"Match between {self.batting_team.name} and {self.bowling_team.name}"

class Venue(models.Model):
    uuid = models.UUIDField(default=uuid.uuid4,unique=True, editable=False)
    venue_name = models.CharField(max_length=100)
    venue_location = models.CharField(max_length=100)
    capacity = models.PositiveIntegerField()
    venue_description = models.TextField()
    venue_picture = models.ImageField(upload_to='venue_pictures/')


class Post(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    date = models.DateField(auto_now_add=True)
    likes = models.IntegerField(default=0)
    dislikes = models.IntegerField(default=0)
    image = models.ImageField(upload_to='blog_images/', null=True, blank=True)

    def __str__(self):
        return self.title
