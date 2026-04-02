from django.contrib import admin
from .models import Edge, Node, Simulation, SimulationEdge, TeamMember

admin.site.site_header = "REGIDESO Optimisation — Administration"
admin.site.site_title = "REGIDESO Optimisation"
admin.site.index_title = "Gestion de l'application et du groupe"


@admin.register(Node)
class NodeAdmin(admin.ModelAdmin):
    list_display = ('name', 'node_type', 'code', 'demand_m3')
    search_fields = ('name', 'code')
    list_filter = ('node_type',)


@admin.register(Edge)
class EdgeAdmin(admin.ModelAdmin):
    list_display = ('source', 'target', 'distance_km', 'cost_usd', 'terrain', 'active')
    list_filter = ('terrain', 'active')
    search_fields = ('source__name', 'target__name')


class SimulationEdgeInline(admin.TabularInline):
    model = SimulationEdge
    extra = 0


@admin.register(Simulation)
class SimulationAdmin(admin.ModelAdmin):
    list_display = ('title', 'criterion', 'total_weight', 'total_cost_usd', 'is_connected', 'created_at')
    list_filter = ('criterion', 'is_connected')
    inlines = [SimulationEdgeInline]


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'role', 'highlight', 'display_order', 'is_active')
    list_editable = ('display_order', 'is_active')
    search_fields = ('full_name', 'role', 'highlight', 'email')
    list_filter = ('is_active',)
