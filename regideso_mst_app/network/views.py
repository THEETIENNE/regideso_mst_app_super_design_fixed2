import json
from django.contrib import messages
from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import EdgeForm, NodeForm, SimulationForm
from .models import Edge, Node, Simulation, TeamMember
from .services import compute_mst


NODE_COLOR_MAP = {
    'station': '#0ea5e9',
    'reservoir': '#3b82f6',
    'commune': '#14b8a6',
    'quartier': '#22c55e',
    'distribution': '#f59e0b',
}


def build_graph_payload(simulation=None):
    mst_edge_ids = set()
    if simulation is not None:
        mst_edge_ids = set(simulation.selected_edges.values_list('edge_id', flat=True))

    nodes = [
        {
            'id': node.id,
            'label': node.name,
            'type': node.get_node_type_display(),
            'group': node.node_type,
            'title': f"{node.name} • {node.get_node_type_display()} • Demande: {node.demand_m3} m³/j",
            'color': NODE_COLOR_MAP.get(node.node_type, '#64748b'),
            'value': float(node.demand_m3 or 1) + 10,
        }
        for node in Node.objects.all()
    ]

    edges = []
    for edge in Edge.objects.select_related('source', 'target').filter(active=True):
        is_mst = edge.id in mst_edge_ids
        edges.append(
            {
                'id': edge.id,
                'from': edge.source_id,
                'to': edge.target_id,
                'label': f"{edge.cost_usd}$ / {edge.distance_km} km",
                'title': f"{edge.source} → {edge.target} | Coût: {edge.cost_usd} USD | Distance: {edge.distance_km} km | Terrain: {edge.get_terrain_display()}",
                'width': 5 if is_mst else 2,
                'dashes': not is_mst and simulation is not None,
                'color': {'color': '#0f766e' if is_mst else '#94a3b8'},
            }
        )
    return {'nodes': nodes, 'edges': edges}


def dashboard(request):
    context = {
        'nodes_count': Node.objects.count(),
        'edges_count': Edge.objects.count(),
        'simulations_count': Simulation.objects.count(),
        'total_demand': Node.objects.aggregate(total=Sum('demand_m3'))['total'] or 0,
        'latest_simulation': Simulation.objects.first(),
        'node_types': Node.objects.values('node_type').annotate(total=Count('id')).order_by('node_type'),
        'recent_nodes': Node.objects.all()[:5],
        'recent_edges': Edge.objects.select_related('source', 'target').all()[:5],
        'team_members': TeamMember.objects.filter(is_active=True),
    }
    return render(request, 'network/dashboard.html', context)


def node_list(request):
    form = NodeForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Nœud ajouté avec succès.")
        return redirect('network:node_list')
    return render(request, 'network/node_list.html', {'form': form, 'nodes': Node.objects.all()})


def edge_list(request):
    form = EdgeForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Liaison ajoutée avec succès.")
        return redirect('network:edge_list')
    edges = Edge.objects.select_related('source', 'target').all()
    return render(request, 'network/edge_list.html', {'form': form, 'edges': edges})


def simulation_list(request):
    form = SimulationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        simulation = form.save()
        compute_mst(simulation)
        messages.success(request, "Simulation exécutée avec succès.")
        return redirect(reverse('network:simulation_detail', args=[simulation.id]))
    return render(request, 'network/simulation_list.html', {'form': form, 'simulations': Simulation.objects.all()})


def simulation_detail(request, pk):
    simulation = get_object_or_404(Simulation, pk=pk)
    result = {
        'selected': [(item.computed_weight, item.edge) for item in simulation.selected_edges.select_related('edge__source', 'edge__target').all()],
        'connected': simulation.is_connected,
        'message': "Résultats enregistrés.",
    }
    context = {
        'simulation': simulation,
        'result': result,
        'graph_payload': json.dumps(build_graph_payload(simulation)),
    }
    return render(request, 'network/simulation_detail.html', context)


def graph_view(request):
    simulation = None
    simulation_id = request.GET.get('simulation')
    if simulation_id:
        simulation = get_object_or_404(Simulation, pk=simulation_id)
    else:
        simulation = Simulation.objects.first()

    context = {
        'graph_payload': json.dumps(build_graph_payload(simulation)),
        'simulations': Simulation.objects.all(),
        'active_simulation': simulation,
        'nodes_count': Node.objects.count(),
        'edges_count': Edge.objects.filter(active=True).count(),
    }
    return render(request, 'network/graph.html', context)


def seed_demo(request):
    if Node.objects.exists() or Edge.objects.exists():
        messages.info(request, "Des données existent déjà. Démo non injectée.")
        return redirect('network:dashboard')

    data = [
        ('Usine Ndjili', 'station', 'NDJ', -4.326, 15.308, 0),
        ('Gombe', 'commune', 'GOM', -4.319, 15.297, 3500),
        ('Limete', 'commune', 'LIM', -4.334, 15.329, 4200),
        ('Matete', 'commune', 'MAT', -4.384, 15.357, 2800),
        ('Ngaliema', 'commune', 'NGA', -4.372, 15.243, 3000),
        ('Réservoir Kintambo', 'reservoir', 'KIN', -4.320, 15.270, 0),
    ]
    nodes = {}
    for name, node_type, code, lat, lon, demand in data:
        nodes[name] = Node.objects.create(name=name, node_type=node_type, code=code, latitude=lat, longitude=lon, demand_m3=demand)

    edges = [
        ('Usine Ndjili', 'Limete', 4.0, 12000, 'normal'),
        ('Limete', 'Matete', 3.0, 9000, 'dense'),
        ('Gombe', 'Réservoir Kintambo', 2.5, 8000, 'normal'),
        ('Réservoir Kintambo', 'Ngaliema', 5.0, 15000, 'rocky'),
        ('Gombe', 'Limete', 5.5, 17000, 'dense'),
        ('Ngaliema', 'Gombe', 6.0, 14000, 'normal'),
        ('Réservoir Kintambo', 'Limete', 6.5, 18000, 'wet'),
        ('Matete', 'Ngaliema', 9.5, 21000, 'normal'),
    ]
    for a, b, distance, cost, terrain in edges:
        Edge.objects.create(source=nodes[a], target=nodes[b], distance_km=distance, cost_usd=cost, terrain=terrain)

    team_data = [
        ('BETSHINDO NDJAMBE Christenvie', 'Analyse métier', 'Cadrage du besoin et structuration du thème.', 'Analyse et structuration'),
        ('KABONGO TSHIATA Etienne', 'Déploiement & coordination', 'Hébergement, intégration et mise en valeur du projet.', 'Hébergée et propulsée par Etienne Kabongo'),
        ('LUVUNU TAWABA Glodi', 'Modélisation', 'Définition des nœuds, arêtes et critères d’optimisation.', 'Théorie des graphes'),
        ('ALENGE ZANDELE Liévin', 'Visualisation', 'Organisation des écrans et lecture des résultats.', 'Design & UX'),
        ('SOMWE LUSANGU Nathan', 'Tests', 'Vérification des scénarios et interprétation des sorties.', 'Tests & validation'),
        ('KABUASA MONGA David', 'Données', 'Préparation du jeu de démonstration et cohérence des valeurs.', 'Jeu de démonstration'),
        ('BOKEME NDUAMI Kevin', 'Documentation', 'Présentation académique et support de soutenance.', 'Documentation'),
    ]
    for index, (name, role, bio, highlight) in enumerate(team_data, start=1):
        TeamMember.objects.create(full_name=name, role=role, short_bio=bio, highlight=highlight, display_order=index)

    messages.success(request, "Jeu de démonstration injecté avec succès, avec les membres du groupe.")
    return redirect('network:dashboard')
