import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np

class WorldMapVisualizer:
    def __init__(self):
        pass
    
    def get_color_scale(self, change_percent):
        """Get color based on percentage change"""
        if change_percent > 2:
            return 'rgba(0, 128, 0, 0.8)'  # Green for significant gains
        elif change_percent > 0:
            return 'rgba(144, 238, 144, 0.8)'  # Light green for gains
        elif change_percent > -2:
            return 'rgba(255, 182, 193, 0.8)'  # Light red for small losses
        else:
            return 'rgba(255, 0, 0, 0.8)'  # Red for significant losses
    
    def get_marker_size(self, change_percent):
        """Get marker size based on absolute change percentage"""
        abs_change = abs(change_percent)
        if abs_change > 3:
            return 25
        elif abs_change > 1:
            return 20
        else:
            return 15
    
    def create_world_map(self, market_data):
        """Create interactive world map with market data"""
        if market_data.empty:
            # Return empty map if no data
            fig = go.Figure()
            fig.add_annotation(
                text="No market data available",
                xref="paper", yref="paper",
                x=0.5, y=0.5,
                showarrow=False,
                font=dict(size=20)
            )
            return fig
        
        # Create hover text
        hover_text = []
        for idx, row in market_data.iterrows():
            trend_symbol = "📈" if row['ma_trend'] == "Bullish" else "📉"
            status_symbol = "🟢" if row['market_status'] == "Open" else "🔴"
            
            hover_info = (
                f"<b>{row['country']}</b><br>"
                f"Index: {row['index_name']}<br>"
                f"Price: {row['current_price']:.2f}<br>"
                f"Change: {row['change_percent']:+.2f}%<br>"
                f"MA50 Trend: {trend_symbol} {row['ma_trend']}<br>"
                f"Status: {status_symbol} {row['market_status']}<br>"
                f"Local Time: {row['local_time']}<br>"
                f"Performance: {row['weather_emoji']}"
            )
            hover_text.append(hover_info)
        
        # Create the map
        fig = go.Figure()
        
        # Add world map background
        fig.add_trace(go.Scattergeo(
            lon=market_data['longitude'],
            lat=market_data['latitude'],
            text=market_data['weather_emoji'],
            mode='markers+text',
            textposition='middle center',
            textfont=dict(size=16),
            marker=dict(
                size=[self.get_marker_size(x) for x in market_data['change_percent']],
                color=[self.get_color_scale(x) for x in market_data['change_percent']],
                line=dict(width=2, color='white'),
                opacity=0.8
            ),
            hovertext=hover_text,
            hoverinfo='text',
            name='Stock Markets'
        ))
        
        # Update layout
        fig.update_layout(
            title=dict(
                text="Global Stock Market Performance",
                x=0.5,
                y=0.95,
                xanchor='center',
                yanchor='top',
                font=dict(size=16, family="Arial, sans-serif")
            ),
            geo=dict(
                projection_type='natural earth',
                showland=True,
                landcolor='rgb(248, 248, 248)',
                coastlinecolor='rgb(180, 180, 180)',
                showocean=True,
                oceancolor='rgb(230, 245, 255)',
                showlakes=True,
                lakecolor='rgb(230, 245, 255)',
                showrivers=True,
                rivercolor='rgb(230, 245, 255)',
                showframe=False,
                showcoastlines=True,
                projection_scale=1
            ),
            height=450,
            margin=dict(l=0, r=0, t=50, b=0),
            showlegend=False
        )
        
        return fig
    
    def create_performance_chart(self, market_data, chart_type='bar'):
        """Create performance chart"""
        if market_data.empty:
            fig = go.Figure()
            fig.add_annotation(
                text="No data available",
                xref="paper", yref="paper",
                x=0.5, y=0.5,
                showarrow=False
            )
            return fig
        
        # Sort by performance
        sorted_data = market_data.sort_values('change_percent', ascending=False)
        
        # Create color list based on performance
        colors = []
        for change in sorted_data['change_percent']:
            if change > 2:
                colors.append('#4CAF50')  # Strong green
            elif change > 0:
                colors.append('#8BC34A')  # Light green
            elif change > -2:
                colors.append('#FF9800')  # Orange
            else:
                colors.append('#F44336')  # Red
        
        if chart_type == 'bar':
            fig = go.Figure(data=[
                go.Bar(
                    x=sorted_data['country'],
                    y=sorted_data['change_percent'],
                    marker_color=colors,
                    text=[f"{x:+.2f}%" for x in sorted_data['change_percent']],
                    textposition='outside',
                    hovertemplate='<b>%{x}</b><br>Change: %{y:.2f}%<br>Status: %{customdata}<extra></extra>',
                    customdata=sorted_data['market_status'],
                    marker_line=dict(width=1, color='white')
                )
            ])
            
            fig.update_layout(
                title=dict(
                    text="Performance Ranking",
                    x=0.5,
                    y=0.95,
                    xanchor='center',
                    yanchor='top',
                    font=dict(size=14, family="Arial, sans-serif")
                ),
                xaxis_title="Markets",
                yaxis_title="Change (%)",
                height=300,
                margin=dict(l=40, r=40, t=50, b=70),
                xaxis_tickangle=-45,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(size=12)
            )
            
            # Add zero line
            fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
            
        return fig
    
    def create_volatility_gauge(self, market_data):
        """Create a volatility gauge chart"""
        if market_data.empty:
            return go.Figure()
        
        # Calculate market volatility
        volatility = market_data['change_percent'].std()
        
        # Determine color based on volatility level
        if volatility > 2:
            color = "red"
            level = "High"
        elif volatility > 1:
            color = "orange" 
            level = "Medium"
        else:
            color = "green"
            level = "Low"
        
        fig = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = volatility,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Market Volatility"},
            delta = {'reference': 1.5},
            gauge = {
                'axis': {'range': [None, 5]},
                'bar': {'color': color},
                'steps': [
                    {'range': [0, 1], 'color': "lightgray"},
                    {'range': [1, 2], 'color': "gray"},
                    {'range': [2, 5], 'color': "darkgray"}],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 2.5}}))
        
        fig.update_layout(
            height=250,
            margin=dict(l=20, r=20, t=40, b=20),
            font={'color': "darkblue", 'family': "Arial"}
        )
        
        return fig
