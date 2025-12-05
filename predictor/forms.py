from django import forms

class PredictionForm(forms.Form):
    current_1 = forms.FloatField(
        label='Current 1',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter Current 1 value',
            'step': '0.001'
        })
    )
    p_l_1 = forms.FloatField(
        label='Power Loss 1',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter P_L 1 value',
            'step': '0.1'
        })
    )
    current_2 = forms.FloatField(
        label='Current 2',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter Current 2 value',
            'step': '0.001'
        })
    )
    p_l_2 = forms.FloatField(
        label='Power Loss 2',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter P_L 2 value',
            'step': '0.1'
        })
    )
    current_3 = forms.FloatField(
        label='Current 3',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter Current 3 value',
            'step': '0.001'
        })
    )
    p_l_3 = forms.FloatField(
        label='Power Loss 3',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter P_L 3 value',
            'step': '0.1'
        })
    )
    current_ideal = forms.FloatField(
        label='Current Ideal',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter Current Ideal value',
            'step': '0.00001'
        })
    )
    p_l_ideal = forms.FloatField(
        label='Power Loss Ideal',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter P_L Ideal value',
            'step': '0.1'
        })
    )
    time_value = forms.IntegerField(
        label='Time',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter Time value (1-23)',
            'min': '1',
            'max': '23'
        })
    )   