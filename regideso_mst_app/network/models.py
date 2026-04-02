from django.core.validators import MinValueValidator
from django.db import models


class Node(models.Model):
    NODE_TYPES = [
        ('station', 'Station REGIDESO'),
        ('reservoir', 'Réservoir'),
        ('commune', 'Commune'),
        ('quartier', 'Quartier'),
        ('distribution', 'Point de distribution'),
    ]

    name = models.CharField(max_length=120, unique=True)
    node_type = models.CharField(max_length=20, choices=NODE_TYPES)
    code = models.CharField(max_length=20, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    description = models.TextField(blank=True)
    demand_m3 = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Demande estimée journalière en m³.",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Edge(models.Model):
    TERRAIN_CHOICES = [
        ('normal', 'Normal'),
        ('dense', 'Zone dense'),
        ('rocky', 'Rocailleux'),
        ('wet', 'Marécageux'),
    ]

    source = models.ForeignKey(Node, on_delete=models.CASCADE, related_name='edges_from')
    target = models.ForeignKey(Node, on_delete=models.CASCADE, related_name='edges_to')
    distance_km = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(0)])
    cost_usd = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    flow_capacity = models.DecimalField(max_digits=12, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    terrain = models.CharField(max_length=20, choices=TERRAIN_CHOICES, default='normal')
    active = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['cost_usd', 'distance_km']
        constraints = [
            models.UniqueConstraint(fields=['source', 'target'], name='unique_directed_edge'),
            models.CheckConstraint(check=~models.Q(source=models.F('target')), name='edge_no_self_loop'),
        ]

    def __str__(self):
        return f"{self.source} ↔ {self.target}"

    @property
    def normalized_pair(self):
        return tuple(sorted([self.source_id, self.target_id]))


class Simulation(models.Model):
    CRITERIA = [
        ('cost', 'Coût minimal'),
        ('distance', 'Distance minimale'),
        ('hybrid', 'Critère hybride'),
    ]

    title = models.CharField(max_length=150)
    criterion = models.CharField(max_length=20, choices=CRITERIA, default='cost')
    alpha = models.DecimalField(max_digits=8, decimal_places=2, default=1)
    beta = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    gamma = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    total_weight = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    total_cost_usd = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    total_distance_km = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    is_connected = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class SimulationEdge(models.Model):
    simulation = models.ForeignKey(Simulation, on_delete=models.CASCADE, related_name='selected_edges')
    edge = models.ForeignKey(Edge, on_delete=models.CASCADE)
    computed_weight = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        unique_together = ('simulation', 'edge')

    def __str__(self):
        return f"{self.simulation} - {self.edge}"


class TeamMember(models.Model):
    full_name = models.CharField(max_length=120)
    role = models.CharField(max_length=120)
    short_bio = models.TextField(blank=True)
    email = models.EmailField(blank=True)
    highlight = models.CharField(max_length=140, blank=True, help_text="Ex. modélisation, déploiement, analyse.")
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['display_order', 'full_name']
        verbose_name = 'Membre du groupe'
        verbose_name_plural = 'Membres du groupe'

    def __str__(self):
        return f"{self.full_name} — {self.role}"
