import gradio as gr
import re
import pandas as pd
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px
import numpy as np


class MedicalNutritionAdvisor:
    def __init__(self):
        # Database of nutrients and their food sources
        self.nutrient_foods = {
            'iron': ['spinach', 'lentils', 'red meat', 'quinoa', 'tofu', 'beans', 'dark chocolate'],
            'vitamin_d': ['fatty fish', 'egg yolks', 'mushrooms', 'fortified milk', 'cheese', 'fortified cereals'],
            'vitamin_b12': ['beef', 'liver', 'clams', 'fish', 'fortified cereals', 'nutritional yeast'],
            'calcium': ['milk', 'yogurt', 'cheese', 'sardines', 'kale', 'broccoli', 'almonds'],
            'protein': ['chicken', 'fish', 'eggs', 'greek yogurt', 'lentils', 'chickpeas', 'tofu', 'quinoa'],
            'fiber': ['beans', 'whole grains', 'berries', 'apples', 'broccoli', 'nuts', 'seeds'],
            'magnesium': ['dark chocolate', 'avocados', 'nuts', 'legumes', 'tofu', 'whole grains', 'bananas'],
            'potassium': ['bananas', 'potatoes', 'spinach', 'oranges', 'avocados', 'coconut water'],
            'zinc': ['oysters', 'beef', 'pumpkin seeds', 'lentils', 'yogurt', 'oatmeal', 'almonds'],
            'omega_3': ['fatty fish', 'chia seeds', 'flaxseeds', 'walnuts', 'soybeans', 'hemp seeds'],
            'folate': ['leafy greens', 'asparagus', 'broccoli', 'citrus fruits', 'beans', 'lentils'],
            'vitamin_c': ['citrus fruits', 'bell peppers', 'kiwi', 'strawberries', 'broccoli', 'tomatoes'],
            'vitamin_e': ['sunflower seeds', 'almonds', 'spinach', 'avocados', 'olive oil', 'kiwi']
        }
        

        # Standard ranges for common blood markers
        self.normal_ranges = {
            'hemoglobin': {'male': (13.5, 17.5), 'female': (12.0, 15.5), 'unit': 'g/dL'},
            'glucose_fasting': (70, 100, 'mg/dL'),
            'cholesterol_total': (0, 200, 'mg/dL'),
            'cholesterol_ldl': (0, 100, 'mg/dL'),
            'cholesterol_hdl': {'male': (40, 60), 'female': (50, 60), 'unit': 'mg/dL'},
            'triglycerides': (0, 150, 'mg/dL'),
            'vitamin_d': (30, 100, 'ng/mL'),
            'calcium': (8.5, 10.5, 'mg/dL'),
            'ferritin': {'male': (30, 400), 'female': (15, 150), 'unit': 'ng/mL'},
            'tsh': (0.4, 4.0, 'mIU/L'),
            'b12': (200, 900, 'pg/mL'),
            'a1c': (4.0, 5.6, '%')
        }
        
        # Health conditions and recommended diets
        self.condition_diets = {
            'diabetes': {
                'avoid': ['refined sugars', 'white bread', 'processed foods', 'sugary drinks'],
                'recommended': ['whole grains', 'leafy greens', 'lean proteins', 'healthy fats'],
                'nutrients': ['fiber', 'magnesium', 'chromium']
            },
            'hypertension': {
                'avoid': ['processed foods', 'high-sodium foods', 'canned soups', 'deli meats'],
                'recommended': ['fruits', 'vegetables', 'whole grains', 'low-fat dairy'],
                'nutrients': ['potassium', 'magnesium', 'calcium']
            },
            'anemia': {
                'avoid': ['coffee/tea with meals', 'calcium supplements with iron-rich meals'],
                'recommended': ['iron-rich foods', 'vitamin C foods', 'red meat', 'leafy greens'],
                'nutrients': ['iron', 'vitamin_b12', 'folate', 'vitamin_c']
            },
            'high_cholesterol': {
                'avoid': ['trans fats', 'saturated fats', 'fried foods', 'processed meats'],
                'recommended': ['oats', 'fatty fish', 'nuts', 'beans', 'fruits', 'vegetables'],
                'nutrients': ['omega_3', 'fiber', 'potassium']
            },
            'vitamin_d_deficiency': {
                'avoid': [],
                'recommended': ['fatty fish', 'fortified foods', 'egg yolks', 'mushrooms'],
                'nutrients': ['vitamin_d', 'calcium']
            }
        }
    
    def parse_medical_report(self, report_text):
        """
        Parse medical report text to extract relevant health markers and conditions
        """
        results = {}
        
        # Extract values for common markers
        markers = {
            'hemoglobin': r'hemoglobin[:\s]+(\d+\.?\d*)',
            'glucose_fasting': r'(?:fasting\s+)?glucose[:\s]+(\d+\.?\d*)',
            'cholesterol_total': r'(?:total\s+)?cholesterol[:\s]+(\d+\.?\d*)',
            'cholesterol_ldl': r'ldl[:\s]+(\d+\.?\d*)',
            'cholesterol_hdl': r'hdl[:\s]+(\d+\.?\d*)',
            'triglycerides': r'triglycerides[:\s]+(\d+\.?\d*)',
            'vitamin_d': r'vitamin\s+d[:\s]+(\d+\.?\d*)',
            'calcium': r'calcium[:\s]+(\d+\.?\d*)',
            'ferritin': r'ferritin[:\s]+(\d+\.?\d*)',
            'tsh': r'tsh[:\s]+(\d+\.?\d*)',
            'b12': r'(?:vitamin\s+)?b12[:\s]+(\d+\.?\d*)',
            'a1c': r'a1c[:\s]+(\d+\.?\d*)'
        }
        
        for marker, pattern in markers.items():
            match = re.search(pattern, report_text.lower())
            if match:
                results[marker] = float(match.group(1))
        
        # Extract conditions
        conditions = [
            'diabetes', 'hypertension', 'anemia', 'high cholesterol', 
            'vitamin d deficiency', 'hypothyroidism', 'hyperthyroidism'
        ]
        
        results['conditions'] = []
        for condition in conditions:
            if re.search(r'\b' + condition.replace(' ', r'\s+') + r'\b', report_text.lower()):
                results['conditions'].append(condition.replace(' ', '_'))
        
        # Extract demographic info
        gender_match = re.search(r'gender[:\s]+(male|female)', report_text.lower())
        if gender_match:
            results['gender'] = gender_match.group(1)
        
        age_match = re.search(r'age[:\s]+(\d+)', report_text.lower())
        if age_match:
            results['age'] = int(age_match.group(1))
            
        return results
    
    def analyze_nutrient_needs(self, parsed_data):
        """
        Analyze parsed medical data to determine nutrient needs
        """
        nutrient_recommendations = {
            'deficient': [],  # Critical nutrients that are low
            'improve': [],    # Nutrients to boost
            'maintain': []    # Nutrients to maintain at good levels
        }
        
        gender = parsed_data.get('gender', 'unknown')
        
        # Check for deficiencies or issues based on common markers
        if 'hemoglobin' in parsed_data:
            hgb = parsed_data['hemoglobin']
            if gender == 'male' and hgb < 13.5 or gender == 'female' and hgb < 12.0:
                nutrient_recommendations['deficient'].extend(['iron', 'vitamin_b12', 'folate'])
            elif gender == 'male' and hgb < 14.0 or gender == 'female' and hgb < 12.5:
                nutrient_recommendations['improve'].append('iron')
        
        if 'vitamin_d' in parsed_data and parsed_data['vitamin_d'] < 30:
            nutrient_recommendations['deficient'].append('vitamin_d')
        elif 'vitamin_d' in parsed_data and parsed_data['vitamin_d'] < 40:
            nutrient_recommendations['improve'].append('vitamin_d')
            
        if 'b12' in parsed_data and parsed_data['b12'] < 300:
            nutrient_recommendations['improve'].append('vitamin_b12')
            
        if 'glucose_fasting' in parsed_data and parsed_data['glucose_fasting'] > 100:
            nutrient_recommendations['improve'].extend(['fiber', 'magnesium', 'chromium'])
            
        if 'cholesterol_total' in parsed_data and parsed_data['cholesterol_total'] > 200:
            nutrient_recommendations['improve'].extend(['fiber', 'omega_3'])
            
        if 'cholesterol_ldl' in parsed_data and parsed_data['cholesterol_ldl'] > 100:
            nutrient_recommendations['improve'].extend(['fiber', 'omega_3'])
            
        # Add nutrients based on conditions
        for condition in parsed_data.get('conditions', []):
            if condition in self.condition_diets:
                nutrient_recommendations['improve'].extend(self.condition_diets[condition]['nutrients'])
                
        # Remove duplicates
        for category in nutrient_recommendations:
            nutrient_recommendations[category] = list(set(nutrient_recommendations[category]))
            
        return nutrient_recommendations
    
    def generate_food_recommendations(self, nutrient_needs):
        """
        Generate food recommendations based on nutrient needs
        """
        meal_plan = {
            'high_priority_foods': [],
            'recommended_foods': [],
            'sample_meals': []
        }
        
        # Collect foods for deficient nutrients (high priority)
        for nutrient in nutrient_needs['deficient']:
            if nutrient in self.nutrient_foods:
                meal_plan['high_priority_foods'].extend(self.nutrient_foods[nutrient])
        
        # Collect foods for nutrients to improve
        for nutrient in nutrient_needs['improve']:
            if nutrient in self.nutrient_foods:
                meal_plan['recommended_foods'].extend(self.nutrient_foods[nutrient])
        
        # Remove duplicates and sort
        meal_plan['high_priority_foods'] = sorted(list(set(meal_plan['high_priority_foods'])))
        meal_plan['recommended_foods'] = sorted(list(set(meal_plan['recommended_foods']) - 
                                             set(meal_plan['high_priority_foods'])))
        
        # Generate sample meals based on nutrients needed
        if 'iron' in nutrient_needs['deficient'] or 'iron' in nutrient_needs['improve']:
            meal_plan['sample_meals'].append({
                'name': 'Iron-Boosting Breakfast',
                'description': 'Spinach and mushroom omelet with a side of fortified cereal',
                'nutrients': ['iron', 'vitamin_d', 'protein']
            })
            
        if 'vitamin_d' in nutrient_needs['deficient'] or 'vitamin_d' in nutrient_needs['improve']:
            meal_plan['sample_meals'].append({
                'name': 'Vitamin D Lunch',
                'description': 'Grilled salmon with sautéed mushrooms and fortified yogurt',
                'nutrients': ['vitamin_d', 'protein', 'calcium']
            })
            
        if 'fiber' in nutrient_needs['improve']:
            meal_plan['sample_meals'].append({
                'name': 'Fiber-Rich Dinner',
                'description': 'Quinoa bowl with beans, avocado, and leafy greens',
                'nutrients': ['fiber', 'protein', 'magnesium']
            })
            
        return meal_plan
    
    def process_report(self, report_text):
        """
        Process a medical report and generate dietary recommendations
        """
        parsed_data = self.parse_medical_report(report_text)
        nutrient_needs = self.analyze_nutrient_needs(parsed_data)
        food_recommendations = self.generate_food_recommendations(nutrient_needs)
        
        return {
            'parsed_data': parsed_data,
            'nutrient_needs': nutrient_needs,
            'food_recommendations': food_recommendations
        }
    
    def format_recommendations(self, results):
        """
        Format the recommendations into a readable report
        """
        report = []
        report.append("# Personalized Nutrition Recommendations\n")
        
        # Add date
        report.append(f"Generated on: {datetime.now().strftime('%B %d, %Y')}\n")
        
        # Summary of health markers
        report.append("## Health Analysis Summary\n")
        if results['parsed_data'].get('gender'):
            report.append(f"Gender: {results['parsed_data']['gender'].title()}")
        if results['parsed_data'].get('age'):
            report.append(f"Age: {results['parsed_data']['age']}")
        
        if results['parsed_data'].get('conditions'):
            report.append("\nIdentified health conditions:")
            for condition in results['parsed_data']['conditions']:
                report.append(f"- {condition.replace('_', ' ').title()}")
        
        # Nutrient recommendations
        report.append("\n## Nutrient Recommendations\n")
        
        if results['nutrient_needs']['deficient']:
            report.append("### Priority Nutrients (Deficient)\n")
            for nutrient in results['nutrient_needs']['deficient']:
                report.append(f"- {nutrient.replace('_', ' ').title()}")
                
        if results['nutrient_needs']['improve']:
            report.append("\n### Nutrients to Increase\n")
            for nutrient in results['nutrient_needs']['improve']:
                report.append(f"- {nutrient.replace('_', ' ').title()}")
                
        # Food recommendations
        report.append("\n## Food Recommendations\n")
        
        if results['food_recommendations']['high_priority_foods']:
            report.append("### Priority Foods\n")
            for food in results['food_recommendations']['high_priority_foods']:
                report.append(f"- {food.title()}")
                
        if results['food_recommendations']['recommended_foods']:
            report.append("\n### Recommended Foods\n")
            for food in results['food_recommendations']['recommended_foods']:
                report.append(f"- {food.title()}")
                
        # Sample meals
        if results['food_recommendations']['sample_meals']:
            report.append("\n## Sample Meal Ideas\n")
            for meal in results['food_recommendations']['sample_meals']:
                report.append(f"### {meal['name']}\n")
                report.append(f"{meal['description']}\n")
                report.append("Nutrients provided: " + ", ".join([n.replace('_', ' ').title() for n in meal['nutrients']]))
                report.append("\n")
                
        return "\n".join(report)

    def create_health_markers_chart(self, parsed_data):
        """
        Create a visualization of health markers compared to normal ranges
        """
        markers_to_display = []
        values = []
        min_ranges = []
        max_ranges = []
        status = []
        
        gender = parsed_data.get('gender', 'unknown')
        
        for marker, value in parsed_data.items():
            if marker in self.normal_ranges and marker not in ['gender', 'age', 'conditions']:
                markers_to_display.append(marker.replace('_', ' ').title())
                values.append(value)
                
                # Get normal range for this marker
                if isinstance(self.normal_ranges[marker], dict) and 'male' in self.normal_ranges[marker]:
                    if gender in self.normal_ranges[marker]:
                        min_val, max_val = self.normal_ranges[marker][gender]
                    else:
                        # If gender specific but gender unknown, use average
                        min_val = (self.normal_ranges[marker]['male'][0] + self.normal_ranges[marker]['female'][0]) / 2
                        max_val = (self.normal_ranges[marker]['male'][1] + self.normal_ranges[marker]['female'][1]) / 2
                else:
                    min_val, max_val = self.normal_ranges[marker][:2]
                    
                min_ranges.append(min_val)
                max_ranges.append(max_val)
                
                # Determine status
                if value < min_val:
                    status.append('Low')
                elif value > max_val:
                    status.append('High')
                else:
                    status.append('Normal')
                    
        if not markers_to_display:
            return None
            
        df = pd.DataFrame({
            'Marker': markers_to_display,
            'Value': values,
            'Min': min_ranges,
            'Max': max_ranges,
            'Status': status
        })
        
        color_map = {'Low': 'rgba(255, 165, 0, 0.7)', 'Normal': 'rgba(75, 192, 192, 0.7)', 'High': 'rgba(255, 99, 132, 0.7)'}
        colors = [color_map[s] for s in status]
        
        fig = go.Figure()
        
        # Add bars for actual values
        fig.add_trace(go.Bar(
            x=df['Marker'],
            y=df['Value'],
            name='Your Value',
            marker_color=colors,
            hovertemplate='%{x}: %{y}<extra></extra>'
        ))
        
        # Add ranges as error bars
        for i, marker in enumerate(df['Marker']):
            fig.add_trace(go.Scatter(
                x=[marker, marker],
                y=[df['Min'][i], df['Max'][i]],
                mode='lines',
                line=dict(color='rgba(0,0,0,0.3)', width=2),
                showlegend=False,
                hoverinfo='none'
            ))
            
        fig.update_layout(
            title='Your Health Markers vs. Normal Range',
            xaxis_title='Health Marker',
            yaxis_title='Value',
            legend_title='Legend',
            barmode='group',
            height=500,
            template='plotly_white',
            margin=dict(l=40, r=40, t=60, b=80),
            hoverlabel=dict(bgcolor="white", font_size=14)
        )
        
        fig.update_xaxes(tickangle=45)
        
        return fig
    
    def create_nutrient_priority_chart(self, nutrient_needs):
        """
        Create a visualization of nutrient priorities
        """
        if not nutrient_needs['deficient'] and not nutrient_needs['improve']:
            return None
            
        nutrient_data = []
        
        for nutrient in nutrient_needs['deficient']:
            nutrient_data.append({
                'Nutrient': nutrient.replace('_', ' ').title(),
                'Priority': 'High (Deficient)',
                'Value': 3
            })
            
        for nutrient in nutrient_needs['improve']:
            if nutrient not in [n.replace('_', ' ').lower() for n in nutrient_needs['deficient']]:
                nutrient_data.append({
                    'Nutrient': nutrient.replace('_', ' ').title(),
                    'Priority': 'Medium (Improve)',
                    'Value': 2
                })
        
        nutrient_df = pd.DataFrame(nutrient_data)
        
        if len(nutrient_df) == 0:
            return None
            
        fig = px.bar(
            nutrient_df, 
            x='Nutrient', 
            y='Value',
            color='Priority',
            color_discrete_map={'High (Deficient)': 'rgba(255, 99, 132, 0.8)', 'Medium (Improve)': 'rgba(255, 165, 0, 0.8)'},
            title='Nutrient Priority Levels'
        )
        
        fig.update_layout(
            yaxis_title="Priority Level",
            template='plotly_white',
            height=400,
            margin=dict(l=40, r=40, t=60, b=80),
            hoverlabel=dict(bgcolor="white", font_size=14)
        )
        
        fig.update_xaxes(tickangle=45)
        
        return fig


# Sample data for demonstration
SAMPLE_REPORT = """
Medical Report
Patient ID: 12345
Date: 2025-02-15
Gender: Female
Age: 35

Lab Results:
Hemoglobin: 11.5 g/dL
Fasting Glucose: 95 mg/dL
Total Cholesterol: 210 mg/dL
LDL: 120 mg/dL
HDL: 45 mg/dL
Triglycerides: 150 mg/dL
Vitamin D: 22 ng/mL
Ferritin: 25 ng/mL
TSH: 2.5 mIU/L
Vitamin B12: 280 pg/mL

Assessment:
Patient shows mild anemia and vitamin D deficiency.
Borderline high cholesterol levels.

Recommendations:
Dietary modifications recommended.
Consider vitamin D supplementation.
Follow-up in 3 months.
"""

# Create advisor instance
advisor = MedicalNutritionAdvisor()

def about_app():
    """Returns information about the app"""
    about_md = """
    # 🍎 Medical Nutrition Advisor

    This application helps you understand your medical reports and provides personalized nutrition advice.
    
    ## How It Works:
    1. Upload your medical report or enter your health data manually
    2. Our AI system analyzes your health markers and conditions
    3. Get personalized food and nutrient recommendations
    
    ## Features:
    - Medical report parsing
    - Health marker analysis 
    - Personalized nutrition recommendations
    - Sample meal ideas
    - Health data visualization
    
    Developed with ❤️ for better health.
    """
    return about_md

def analyze_report(report_text):
    """Analyze medical report"""
    results = advisor.process_report(report_text)
    
    # Health Analysis Tab
    health_analysis = ""
    
    health_analysis += f"### Demographic Information\n"
    health_analysis += f"Gender: {results['parsed_data'].get('gender', 'Not specified').title()}\n"
    health_analysis += f"Age: {results['parsed_data'].get('age', 'Not specified')}\n\n"
    
    health_analysis += f"### Identified Conditions\n"
    if results['parsed_data'].get('conditions'):
        for condition in results['parsed_data']['conditions']:
            health_analysis += f"- {condition.replace('_', ' ').title()}\n"
    else:
        health_analysis += "No specific conditions identified.\n"
    
    health_analysis += f"\n### Health Markers\n"
    markers_data = {k: v for k, v in results['parsed_data'].items() 
                  if k not in ['gender', 'age', 'conditions']}
    
    if markers_data:
        markers_table = pd.DataFrame(
            {"Marker": [k.replace('_', ' ').title() for k in markers_data.keys()],
             "Value": list(markers_data.values())}
        )
        markers_html = markers_table.to_html(index=False)
        health_analysis += markers_html
    else:
        health_analysis += "No health markers extracted."
    
    # Nutrition Plan
    nutrition_plan = advisor.format_recommendations(results)
    
    # Create visualizations
    markers_fig = advisor.create_health_markers_chart(results['parsed_data'])
    nutrients_fig = advisor.create_nutrient_priority_chart(results['nutrient_needs'])
    
    return health_analysis, nutrition_plan, markers_fig, nutrients_fig

def load_sample_data():
    """Load sample data into the report text area"""
    return SAMPLE_REPORT

def create_manual_report(gender, age, hemoglobin, glucose, vit_d, vit_b12, 
                         total_chol, ldl, hdl, triglycerides, conditions):
    """Create a report from manual inputs"""
    manual_report = f"""
    Medical Report
    Gender: {gender}
    Age: {age}
    
    Lab Results:
    Hemoglobin: {hemoglobin} g/dL
    Fasting Glucose: {glucose} mg/dL
    Total Cholesterol: {total_chol} mg/dL
    LDL: {ldl} mg/dL
    HDL: {hdl} mg/dL
    Triglycerides: {triglycerides} mg/dL
    Vitamin D: {vit_d} ng/mL
    Vitamin B12: {vit_b12} pg/mL
    
    Assessment:
    """
    
    if conditions:
        manual_report += "Patient has "
        manual_report += ", ".join(cond.lower() for cond in conditions)
        manual_report += "."
    
    return analyze_report(manual_report)

# Define CSS for styling
css = """
.gradio-container {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

.app-header {
    text-align: center;
    margin-bottom: 10px;
}

.app-header h1 {
    font-size: 2.5rem;
    font-weight: 700;
    color: #2c3e50;
    margin-bottom: 0.5rem;
}

.app-header p {
    font-size: 1.2rem;
    color: #7f8c8d;
    margin-bottom: 1.5rem;
}

.tab-nav button {
    font-weight: 600;
    border-radius: 10px 10px 0 0;
}

.analysis-card {
    border-radius: 10px;
    padding: 20px;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    margin-bottom: 20px;
    background-color: white;
}

.section-title {
    font-size: 1.3rem;
    font-weight: 600;
    color: #2c3e50;
    margin-bottom: 1rem;
    border-bottom: 2px solid #f1f1f1;
    padding-bottom: 0.5rem;
}

.sample-button {
    background-color: #34495e;
    color: white;
}

.analyze-button {
    background-color: #2980b9;
    color: white;
    font-weight: 600;
}

.footer {
    text-align: center;
    margin-top: 20px;
    font-size: 0.9rem;
    color: #7f8c8d;
}
"""

# Build the Gradio interface
with gr.Blocks(css=css) as demo:
    # Header
    with gr.Row(elem_classes="app-header"):
        gr.Markdown("# 🍎 AI Medical Nutrition Advisor")
        gr.Markdown("## Personalized Nutrition Recommendations Based on Your Medical Report")
    
    # Main Content
    with gr.Tabs() as tabs:
        # About Tab
        with gr.TabItem("🏠 About", elem_id="about-tab"):
            gr.Markdown(about_app())
            
        # Report Analysis Tab
        with gr.TabItem("📋 Report Analysis", elem_id="report-tab"):
            with gr.Row():
                with gr.Column():
                    report_input = gr.Textbox(
                        label="Paste your medical report here",
                        placeholder="Type or paste your medical report text here...",
                        lines=10
                    )
                    with gr.Row():
                        sample_button = gr.Button("Load Sample Data", elem_classes="sample-button")
                        analyze_button = gr.Button("Analyze Report", elem_classes="analyze-button")
            
            # Output Tabs for Results
            with gr.Tabs(visible=False) as result_tabs:
                with gr.TabItem("Health Analysis"):
                    health_analysis_output = gr.HTML()
                
                with gr.TabItem("Nutrition Plan"):
                    nutrition_plan_output = gr.Markdown()
                
                with gr.TabItem("Visualizations"):
                    markers_plot = gr.Plot()
                    nutrients_plot = gr.Plot()
        
        # Manual Entry Tab
        with gr.TabItem("✏️ Manual Entry", elem_id="manual-tab"):
            with gr.Row():
                with gr.Column():
                    gender = gr.Radio(
                        ["Female", "Male"],
                        label="Gender",
                        value="Female"
                    )
                    age = gr.Slider(
                        minimum=1,
                        maximum=120,
                        value=35,
                        step=1,
                        label="Age"
                    )
                    
                    with gr.Column(elem_classes="analysis-card"):
                        gr.Markdown("### Blood Values", elem_classes="section-title")
                        with gr.Row():
                            with gr.Column():
                                hemoglobin = gr.Slider(0, 20, 13.0, step=0.1, label="Hemoglobin (g/dL)")
                                glucose = gr.Slider(50, 200, 90.0, step=1.0, label="Fasting Glucose (mg/dL)")
                            with gr.Column():
                                vit_d = gr.Slider(0, 100, 30.0, step=1.0, label="Vitamin D (ng/mL)")
                                vit_b12 = gr.Slider(0, 1000, 400.0, step=1.0, label="Vitamin B12 (pg/mL)")
                
                with gr.Column():
                    with gr.Column(elem_classes="analysis-card"):
                        gr.Markdown("### Cholesterol", elem_classes="section-title")
                        with gr.Row():
                            with gr.Column():
                                total_chol = gr.Slider(100, 300, 180.0, step=1.0, label="Total Cholesterol (mg/dL)")
                                ldl = gr.Slider(0, 200, 100.0, step=1.0, label="LDL (mg/dL)")
                            with gr.Column():
                                hdl = gr.Slider(20, 100, 50.0, step=1.0, label="HDL (mg/dL)")
                                triglycerides = gr.Slider(0, 300, 150.0, step=1.0, label="Triglycerides (mg/dL)")
                    
                    with gr.Column(elem_classes="analysis-card"):
                        gr.Markdown("### Health Conditions", elem_classes="section-title")
                        conditions = gr.CheckboxGroup(
                            ["Diabetes", "Hypertension", "Anemia", "High Cholesterol", "Vitamin D Deficiency"],
                            label="Select any diagnosed conditions"
                        )
                    
                    manual_analyze_button = gr.Button("Generate Recommendations", elem_classes="analyze-button")
            
            # Output Tabs for Manual Entry Results
            with gr.Tabs(visible=False) as manual_result_tabs:
                with gr.TabItem("Health Analysis"):
                    manual_health_analysis = gr.HTML()
                
                with gr.TabItem("Nutrition Plan"):
                    manual_nutrition_plan = gr.Markdown()
                
                with gr.TabItem("Visualizations"):
                    manual_markers_plot = gr.Plot()
                    manual_nutrients_plot = gr.Plot()
    
    # Footer
    with gr.Row(elem_classes="footer"):
        gr.Markdown("© 2025 Medical Nutrition Advisor | Powered by AI")
    
    # Set up event handlers
    sample_button.click(load_sample_data, outputs=report_input)
    
    analyze_button.click(
        analyze_report, 
        inputs=report_input, 
        outputs=[health_analysis_output, nutrition_plan_output, markers_plot, nutrients_plot]
    ).then(
        lambda: gr.update(visible=True),
        None,
        result_tabs
    )
    
    manual_analyze_button.click(
        create_manual_report,
        inputs=[
            gender, age, hemoglobin, glucose, vit_d, vit_b12,
            total_chol, ldl, hdl, triglycerides, conditions
        ],
        outputs=[manual_health_analysis, manual_nutrition_plan, manual_markers_plot, manual_nutrients_plot]
    ).then(
        lambda: gr.update(visible=True),
        None,
        manual_result_tabs
    )

# Launch the app
if __name__ == "__main__":
    demo.launch()