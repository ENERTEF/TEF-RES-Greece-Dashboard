"""
Water-to-Energy Efficiency Analysis Module
Analyzes the factors driving energy production efficiency
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px


def calculate_water_to_energy_efficiency(df):
    """
    Calculate water-to-energy efficiency and its components.
    
    Returns:
        DataFrame with efficiency metrics
    """
    df = df.copy()
    
    # 1. Basic efficiency: Energy per water
    df['energy_per_water'] = df['production_hpp_total_mwh'] / df['production_water_consumption_1000m3']
    
    # 2. Net efficiency (accounting for auxiliary consumption)
    df['net_energy_per_water'] = df['net_production_mwh'] / df['production_water_consumption_1000m3']
    
    # 3. Head effect (using water level as proxy)
    df['head_factor'] = df['reservoir_water_level_m'] / df['reservoir_water_level_m'].max()
    
    # 4. Turbine load factor
    df['load_factor'] = df['production_hpp_total_mwh'] / (df['peak_mw'] * 24) * 100
    
    # 5. Specific consumption (inverse of efficiency)
    df['specific_consumption'] = df['production_water_consumption_1000m3'] / df['production_hpp_total_mwh']
    
    # 6. Auxiliary consumption ratio
    total_aux = (df['aux_consumption_unit_i_mwh'].fillna(0) + 
                 df['aux_consumption_unit_ii_mwh'].fillna(0) + 
                 df['aux_consumption_grid_mwh'].fillna(0))
    df['aux_ratio'] = total_aux / df['production_hpp_total_mwh'] * 100
    
    # 7. Water loss impact
    df['water_loss_ratio'] = df['lake_losses_1000m3'] / df['production_water_consumption_1000m3'] * 100
    
    return df


def analyze_efficiency_drivers(df):
    """
    Comprehensive analysis of what drives efficiency.
    
    Returns:
        Dictionary with analysis results
    """
    df = calculate_water_to_energy_efficiency(df)
    
    # Calculate correlations
    correlations = {}
    
    factors = {
        'reservoir_water_level_m': 'Reservoir Water Level',
        'turbine_efficiency_pct': 'Turbine Efficiency',
        'load_factor': 'Load Factor',
        'aux_ratio': 'Auxiliary Consumption',
        'water_loss_ratio': 'Water Losses',
        'hours_operation_unit_i': 'Unit I Operating Hours',
        'hours_operation_unit_ii': 'Unit II Operating Hours'
    }
    
    for col, name in factors.items():
        if col in df.columns:
            corr = df[[col, 'energy_per_water']].corr().iloc[0, 1]
            if not np.isnan(corr):
                correlations[name] = corr
    
    # Find optimal operating ranges
    optimal_ranges = {}
    
    # Optimal water level
    if 'reservoir_water_level_m' in df.columns:
        quartiles = df.groupby(pd.qcut(df['reservoir_water_level_m'], q=4, duplicates='drop'))['energy_per_water'].mean()
        optimal_ranges['water_level'] = {
            'range': 'Top 25%',
            'value': quartiles.index[-1],
            'efficiency': quartiles.iloc[-1]
        }
    
    # Optimal load factor
    if 'load_factor' in df.columns:
        df_filtered = df[(df['load_factor'] > 0) & (df['load_factor'] <= 100)]
        if len(df_filtered) > 0:
            load_bins = pd.cut(df_filtered['load_factor'], bins=[0, 40, 60, 80, 100])
            load_efficiency = df_filtered.groupby(load_bins)['energy_per_water'].mean()
            best_load_range = load_efficiency.idxmax()
            optimal_ranges['load_factor'] = {
                'range': str(best_load_range),
                'efficiency': load_efficiency.max()
            }
    
    # Calculate improvement potential
    current_avg_efficiency = df['energy_per_water'].mean()
    best_25pct_efficiency = df['energy_per_water'].quantile(0.75)
    improvement_potential = ((best_25pct_efficiency / current_avg_efficiency) - 1) * 100
    
    return {
        'correlations': correlations,
        'optimal_ranges': optimal_ranges,
        'current_avg_efficiency': current_avg_efficiency,
        'best_efficiency': df['energy_per_water'].max(),
        'improvement_potential_pct': improvement_potential,
        'efficiency_df': df
    }


def create_efficiency_driver_visualizations(df):
    """
    Create comprehensive visualizations showing efficiency drivers.
    
    Returns:
        Dictionary of plotly figures
    """
    analysis = analyze_efficiency_drivers(df)
    df = analysis['efficiency_df']
    figures = {}
    
    # 1. Multi-factor correlation heatmap
    factors_for_corr = [
        'energy_per_water',
        'reservoir_water_level_m',
        'turbine_efficiency_pct',
        'load_factor',
        'specific_consumption',
        'aux_ratio'
    ]
    
    corr_df = df[factors_for_corr].corr()
    
    fig_corr = go.Figure(data=go.Heatmap(
        z=corr_df.values,
        x=['Energy/Water', 'Water Level', 'Turbine Eff', 'Load Factor', 'Spec. Consump.', 'Aux Ratio'],
        y=['Energy/Water', 'Water Level', 'Turbine Eff', 'Load Factor', 'Spec. Consump.', 'Aux Ratio'],
        colorscale='RdYlGn',
        zmid=0,
        text=np.round(corr_df.values, 2),
        texttemplate='%{text}',
        textfont={"size": 10},
        colorbar=dict(title="Correlation")
    ))
    
    fig_corr.update_layout(
        title='Correlation Matrix: Efficiency Drivers',
        height=500,
        xaxis={'side': 'bottom'}
    )
    
    figures['correlation'] = fig_corr
    
    # 2. Water Level vs Efficiency (THE KEY RELATIONSHIP)
    fig_level = px.scatter(
        df.sample(min(1000, len(df))),
        x='reservoir_water_level_m',
        y='energy_per_water',
        color='turbine_efficiency_pct',
        size='production_hpp_total_mwh',
        title='Water Level Impact on Energy Efficiency',
        labels={
            'reservoir_water_level_m': 'Reservoir Water Level (m)',
            'energy_per_water': 'Energy per Water (MWh/1000m³)',
            'turbine_efficiency_pct': 'Turbine Eff %'
        },
        trendline='lowess',
        color_continuous_scale='Viridis'
    )
    
    fig_level.update_layout(height=500)
    figures['water_level_impact'] = fig_level
    
    # 3. Load Factor Optimization
    df_filtered = df[(df['load_factor'] > 0) & (df['load_factor'] <= 100)]
    
    fig_load = make_subplots(
        rows=2, cols=1,
        subplot_titles=('Efficiency vs Load Factor', 'Turbine Efficiency vs Load Factor'),
        vertical_spacing=0.15
    )
    
    # Scatter for efficiency
    fig_load.add_trace(
        go.Scatter(
            x=df_filtered['load_factor'],
            y=df_filtered['energy_per_water'],
            mode='markers',
            marker=dict(
                color=df_filtered['reservoir_water_level_m'],
                colorscale='Viridis',
                showscale=True,
                colorbar=dict(title="Water Level (m)", y=0.75, len=0.4)
            ),
            name='Energy/Water',
            opacity=0.5
        ),
        row=1, col=1
    )
    
    # Add optimal zone
    fig_load.add_vrect(
        x0=60, x1=85,
        fillcolor="green", opacity=0.1,
        layer="below", line_width=0,
        annotation_text="Optimal Zone",
        annotation_position="top left",
        row=1, col=1
    )
    
    # Scatter for turbine efficiency
    fig_load.add_trace(
        go.Scatter(
            x=df_filtered['load_factor'],
            y=df_filtered['turbine_efficiency_pct'],
            mode='markers',
            marker=dict(color='#ff7f0e', size=3),
            name='Turbine Eff',
            opacity=0.5
        ),
        row=2, col=1
    )
    
    fig_load.update_xaxes(title_text="Load Factor (%)", row=2, col=1)
    fig_load.update_yaxes(title_text="Energy/Water (MWh/1000m³)", row=1, col=1)
    fig_load.update_yaxes(title_text="Turbine Efficiency (%)", row=2, col=1)
    
    fig_load.update_layout(height=700, title_text="Load Factor Analysis")
    figures['load_factor'] = fig_load
    
    # 4. Unit Comparison Efficiency
    df['dominant_unit'] = np.where(
        df['production_unit_i_mwh'] > df['production_unit_ii_mwh'],
        'Unit I',
        'Unit II'
    )
    
    unit_efficiency = df.groupby('dominant_unit')['energy_per_water'].agg(['mean', 'std', 'count']).reset_index()
    
    fig_units = go.Figure()
    
    fig_units.add_trace(go.Bar(
        x=unit_efficiency['dominant_unit'],
        y=unit_efficiency['mean'],
        error_y=dict(type='data', array=unit_efficiency['std']),
        marker_color=['#1f77b4', '#2ca02c'],
        text=np.round(unit_efficiency['mean'], 3),
        textposition='auto'
    ))
    
    fig_units.update_layout(
        title='Average Efficiency by Dominant Unit',
        xaxis_title='Dominant Unit',
        yaxis_title='Avg Energy/Water (MWh/1000m³)',
        height=400
    )
    
    figures['unit_comparison'] = fig_units
    
    # 5. Auxiliary Impact
    fig_aux = make_subplots(
        rows=1, cols=2,
        subplot_titles=('Auxiliary Consumption Impact', 'Gross vs Net Efficiency')
    )
    
    fig_aux.add_trace(
        go.Scatter(
            x=df['aux_ratio'],
            y=df['energy_per_water'],
            mode='markers',
            marker=dict(color='#d62728', size=5),
            name='Gross Efficiency',
            opacity=0.5
        ),
        row=1, col=1
    )
    
    fig_aux.add_trace(
        go.Scatter(
            x=df.index,
            y=df['energy_per_water'],
            mode='lines',
            name='Gross',
            line=dict(color='#1f77b4', width=1),
            opacity=0.7
        ),
        row=1, col=2
    )
    
    fig_aux.add_trace(
        go.Scatter(
            x=df.index,
            y=df['net_energy_per_water'],
            mode='lines',
            name='Net',
            line=dict(color='#2ca02c', width=1),
            opacity=0.7
        ),
        row=1, col=2
    )
    
    fig_aux.update_xaxes(title_text="Aux Consumption (%)", row=1, col=1)
    fig_aux.update_xaxes(title_text="Time", row=1, col=2)
    fig_aux.update_yaxes(title_text="Energy/Water (MWh/1000m³)")
    
    fig_aux.update_layout(height=400, title_text="Auxiliary System Impact")
    figures['auxiliary_impact'] = fig_aux
    
    # 6. Seasonal Efficiency Patterns
    df['month'] = pd.to_datetime(df['date']).dt.month
    monthly_efficiency = df.groupby('month').agg({
        'energy_per_water': 'mean',
        'reservoir_water_level_m': 'mean',
        'turbine_efficiency_pct': 'mean'
    }).reset_index()
    
    fig_seasonal = make_subplots(specs=[[{"secondary_y": True}]])
    
    fig_seasonal.add_trace(
        go.Bar(
            x=monthly_efficiency['month'],
            y=monthly_efficiency['energy_per_water'],
            name='Energy/Water',
            marker_color='#1f77b4'
        ),
        secondary_y=False
    )
    
    fig_seasonal.add_trace(
        go.Scatter(
            x=monthly_efficiency['month'],
            y=monthly_efficiency['reservoir_water_level_m'],
            name='Water Level',
            line=dict(color='#17becf', width=3),
            mode='lines+markers'
        ),
        secondary_y=True
    )
    
    fig_seasonal.update_xaxes(
        title_text="Month",
        ticktext=['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
        tickvals=list(range(1, 13))
    )
    fig_seasonal.update_yaxes(title_text="Energy/Water (MWh/1000m³)", secondary_y=False)
    fig_seasonal.update_yaxes(title_text="Water Level (m)", secondary_y=True)
    
    fig_seasonal.update_layout(
        title_text="Seasonal Efficiency Patterns",
        height=400
    )
    
    figures['seasonal'] = fig_seasonal
    
    return figures, analysis

