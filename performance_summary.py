import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

class PerformanceSummary:
    def __init__(self):
        pass
    
    def get_top_performers(self, market_data, top_n=5, ascending=False):
        """Get top performing markets"""
        if market_data.empty:
            return pd.DataFrame()
        
        # Sort by change percentage
        sorted_data = market_data.sort_values('change_percent', ascending=ascending)
        return sorted_data.head(top_n)
    
    def create_winners_losers_chart(self, market_data):
        """Create a chart showing winners vs losers"""
        if market_data.empty:
            return go.Figure()
        
        # Get top gainers and losers
        top_gainers = self.get_top_performers(market_data, top_n=5, ascending=False)
        top_losers = self.get_top_performers(market_data, top_n=5, ascending=True)
        
        # Create subplots
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('Top Gainers', 'Top Losers'),
            specs=[[{"type": "bar"}, {"type": "bar"}]]
        )
        
        # Add gainers
        if not top_gainers.empty:
            fig.add_trace(
                go.Bar(
                    x=top_gainers['change_percent'],
                    y=top_gainers['country'],
                    orientation='h',
                    marker_color='green',
                    text=[f"+{x:.2f}%" for x in top_gainers['change_percent']],
                    textposition='outside',
                    name='Gainers'
                ),
                row=1, col=1
            )
        
        # Add losers
        if not top_losers.empty:
            fig.add_trace(
                go.Bar(
                    x=top_losers['change_percent'],
                    y=top_losers['country'],
                    orientation='h',
                    marker_color='red',
                    text=[f"{x:.2f}%" for x in top_losers['change_percent']],
                    textposition='outside',
                    name='Losers'
                ),
                row=1, col=2
            )
        
        # Update layout
        fig.update_layout(
            title="Daily Performance Summary",
            height=400,
            showlegend=False,
            margin=dict(l=100, r=50, t=50, b=50)
        )
        
        # Update x-axes
        fig.update_xaxes(title_text="Change (%)", row=1, col=1)
        fig.update_xaxes(title_text="Change (%)", row=1, col=2)
        
        return fig
    
    def get_market_summary_stats(self, market_data):
        """Get summary statistics for all markets"""
        if market_data.empty:
            return {}
        
        stats = {
            'total_markets': len(market_data),
            'markets_up': len(market_data[market_data['change_percent'] > 0]),
            'markets_down': len(market_data[market_data['change_percent'] < 0]),
            'markets_flat': len(market_data[market_data['change_percent'] == 0]),
            'avg_change': market_data['change_percent'].mean(),
            'max_gain': market_data['change_percent'].max(),
            'max_loss': market_data['change_percent'].min(),
            'markets_open': len(market_data[market_data['market_status'] == 'Open']),
            'markets_closed': len(market_data[market_data['market_status'] == 'Closed'])
        }
        
        return stats
    
    def create_summary_metrics(self, market_data):
        """Create summary metrics display"""
        stats = self.get_market_summary_stats(market_data)
        
        if not stats:
            return "No data available"
        
        summary_text = f"""
        **Market Overview:**
        - Total Markets: {stats['total_markets']}
        - Markets Up: {stats['markets_up']} ({stats['markets_up']/stats['total_markets']*100:.1f}%)
        - Markets Down: {stats['markets_down']} ({stats['markets_down']/stats['total_markets']*100:.1f}%)
        - Average Change: {stats['avg_change']:+.2f}%
        - Best Performer: {stats['max_gain']:+.2f}%
        - Worst Performer: {stats['max_loss']:+.2f}%
        - Markets Open: {stats['markets_open']}
        - Markets Closed: {stats['markets_closed']}
        """
        
        return summary_text
    
    def get_performance_distribution(self, market_data):
        """Get distribution of performance categories"""
        if market_data.empty:
            return {}
        
        distribution = {
            'significant_rise': len(market_data[market_data['change_percent'] > 2]),
            'slight_movement': len(market_data[(market_data['change_percent'] <= 2) & (market_data['change_percent'] > -0.5)]),
            'drop': len(market_data[(market_data['change_percent'] <= -0.5) & (market_data['change_percent'] > -2)]),
            'sharp_fall': len(market_data[market_data['change_percent'] <= -2])
        }
        
        return distribution
