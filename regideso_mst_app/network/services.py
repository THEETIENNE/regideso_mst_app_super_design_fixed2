from decimal import Decimal
from .models import Edge, Node, Simulation, SimulationEdge


TERRAIN_FACTORS = {
    'normal': Decimal('1.00'),
    'dense': Decimal('1.20'),
    'rocky': Decimal('1.35'),
    'wet': Decimal('1.25'),
}


class DisjointSet:
    def __init__(self, elements):
        self.parent = {element: element for element in elements}
        self.rank = {element: 0 for element in elements}

    def find(self, item):
        if self.parent[item] != item:
            self.parent[item] = self.find(self.parent[item])
        return self.parent[item]

    def union(self, a, b):
        root_a = self.find(a)
        root_b = self.find(b)
        if root_a == root_b:
            return False
        if self.rank[root_a] < self.rank[root_b]:
            self.parent[root_a] = root_b
        elif self.rank[root_a] > self.rank[root_b]:
            self.parent[root_b] = root_a
        else:
            self.parent[root_b] = root_a
            self.rank[root_a] += 1
        return True


def edge_weight(edge, criterion, alpha=Decimal('1'), beta=Decimal('0'), gamma=Decimal('0')):
    if criterion == 'cost':
        return Decimal(edge.cost_usd)
    if criterion == 'distance':
        return Decimal(edge.distance_km)
    terrain_factor = TERRAIN_FACTORS.get(edge.terrain, Decimal('1.00'))
    return (alpha * Decimal(edge.distance_km)) + (beta * Decimal(edge.cost_usd)) + (gamma * terrain_factor)


def compute_mst(simulation: Simulation):
    nodes = list(Node.objects.all())
    edges = list(Edge.objects.select_related('source', 'target').filter(active=True))

    simulation.selected_edges.all().delete()

    if not nodes:
        simulation.total_weight = 0
        simulation.total_cost_usd = 0
        simulation.total_distance_km = 0
        simulation.is_connected = False
        simulation.save()
        return {
            'selected': [],
            'rejected': [],
            'connected': False,
            'message': "Aucun nœud n'est enregistré.",
        }

    weighted_edges = []
    seen = set()
    for edge in edges:
        pair = edge.normalized_pair
        if pair in seen:
            continue
        seen.add(pair)
        weight = edge_weight(edge, simulation.criterion, simulation.alpha, simulation.beta, simulation.gamma)
        weighted_edges.append((weight, edge))

    weighted_edges.sort(key=lambda item: (item[0], item[1].cost_usd, item[1].distance_km))

    dsu = DisjointSet([node.id for node in nodes])
    selected = []
    rejected = []
    total_cost = Decimal('0')
    total_distance = Decimal('0')
    total_weight = Decimal('0')

    for weight, edge in weighted_edges:
        if dsu.union(edge.source_id, edge.target_id):
            selected.append((weight, edge))
            total_cost += Decimal(edge.cost_usd)
            total_distance += Decimal(edge.distance_km)
            total_weight += Decimal(weight)
            SimulationEdge.objects.create(simulation=simulation, edge=edge, computed_weight=weight)
            if len(selected) == max(len(nodes) - 1, 0):
                break
        else:
            rejected.append((weight, edge, 'cycle'))

    connected = len(selected) == max(len(nodes) - 1, 0)
    simulation.total_weight = total_weight
    simulation.total_cost_usd = total_cost
    simulation.total_distance_km = total_distance
    simulation.is_connected = connected
    simulation.save()

    message = "Arbre couvrant minimal calculé avec succès." if connected else (
        "Le réseau n'est pas entièrement connexe : toutes les zones ne peuvent pas être reliées avec les liaisons disponibles."
    )

    return {
        'selected': selected,
        'rejected': rejected,
        'connected': connected,
        'message': message,
    }
