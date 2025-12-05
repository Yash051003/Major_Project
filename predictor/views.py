from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import PredictionForm
from .ml_model import FaultDetectionPredictor
from .models import PredictionHistory
import json

def home(request):
    """Home page view"""
    recent_predictions = PredictionHistory.objects.all()[:5]
    return render(request, 'predictor/home.html', {
        'recent_predictions': recent_predictions
    })

def predict(request):
    """Prediction page with form"""
    if request.method == 'POST':
        form = PredictionForm(request.POST)
        if form.is_valid():
            # Get cleaned data
            input_data = form.cleaned_data
            
            try:
                # Initialize predictor
                predictor = FaultDetectionPredictor()
                
                # Make prediction
                result = predictor.predict(input_data)
                
                # Get explanation
                explanation = predictor.get_explanation(result, input_data)
                
                # Save to database
                prediction_history = PredictionHistory.objects.create(
                    current_1=input_data['current_1'],
                    p_l_1=input_data['p_l_1'],
                    current_2=input_data['current_2'],
                    p_l_2=input_data['p_l_2'],
                    current_3=input_data['current_3'],
                    p_l_3=input_data['p_l_3'],
                    current_ideal=input_data['current_ideal'],
                    p_l_ideal=input_data['p_l_ideal'],
                    time_value=input_data['time_value'],
                    prediction_result=result['prediction'],
                    confidence=result['confidence']
                )
                
                # Store results in session
                request.session['prediction_result'] = result
                request.session['explanation'] = explanation
                request.session['input_data'] = input_data
                
                return redirect('predictor:result')
                
            except Exception as e:
                messages.error(request, f'Error making prediction: {str(e)}')
                
    else:
        form = PredictionForm()
    
    return render(request, 'predictor/predict.html', {'form': form})

def result(request):
    """Display prediction results"""
    result = request.session.get('prediction_result')
    explanation = request.session.get('explanation')
    input_data = request.session.get('input_data')
    
    if not result:
        messages.warning(request, 'No prediction data found. Please make a prediction first.')
        return redirect('predictor:predict')
    
    context = {
        'result': result,
        'explanation': explanation,
        'input_data': input_data,
        'probabilities_json': json.dumps(result['all_probabilities'])
    }
    
    return render(request, 'predictor/result.html', context)