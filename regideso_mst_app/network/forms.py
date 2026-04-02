from django import forms
from .models import Edge, Node, Simulation


class NodeForm(forms.ModelForm):
    class Meta:
        model = Node
        fields = ['name', 'node_type', 'code', 'latitude', 'longitude', 'demand_m3', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }


class EdgeForm(forms.ModelForm):
    class Meta:
        model = Edge
        fields = ['source', 'target', 'distance_km', 'cost_usd', 'flow_capacity', 'terrain', 'active', 'notes']
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 3}),
        }

    def clean(self):
        cleaned = super().clean()
        source = cleaned.get('source')
        target = cleaned.get('target')
        if source and target and source == target:
            raise forms.ValidationError("La source et la destination doivent être différentes.")
        return cleaned


class SimulationForm(forms.ModelForm):
    class Meta:
        model = Simulation
        fields = ['title', 'criterion', 'alpha', 'beta', 'gamma']

    def clean(self):
        cleaned = super().clean()
        criterion = cleaned.get('criterion')
        if criterion in {'cost', 'distance'}:
            cleaned['gamma'] = 0
        return cleaned
