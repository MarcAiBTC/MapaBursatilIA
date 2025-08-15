import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import pytz
from market_data import MarketDataManager
from map_visualization import WorldMapVisualizer
from performance_summary import PerformanceSummary

# Page configuration
st.set_page_config(
    page_title="Global Stock Market Map",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="collapsed"
)

def main():
    # Header
    st.title("🌍 Global Stock Market Map")
    st.markdown("### Real-time overview of major stock exchanges worldwide")
    
    # Initialize data manager
    data_manager = MarketDataManager()
    
    # Show loading indicator
    with st.spinner("Loading market data..."):
        market_data = data_manager.get_all_market_data()
    
    if market_data.empty:
        st.error("Unable to load market data. Please check your internet connection and try again.")
        st.stop()
    
    # Market overview metrics
    summary = PerformanceSummary()
    stats = summary.get_market_summary_stats(market_data)
    
    # Top metrics row
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Markets Up", f"{stats['markets_up']}/{stats['total_markets']}", 
                 f"{stats['markets_up']/stats['total_markets']*100:.1f}%")
    with col2:
        st.metric("Markets Down", f"{stats['markets_down']}/{stats['total_markets']}", 
                 f"{stats['markets_down']/stats['total_markets']*100:.1f}%")
    with col3:
        st.metric("Average Change", f"{stats['avg_change']:+.2f}%")
    with col4:
        st.metric("Markets Open", f"{stats['markets_open']}/{stats['total_markets']}")
    
    st.markdown("---")
    
    # Create main layout with better spacing
    map_col, summary_col = st.columns([3, 2], gap="large")
    
    with map_col:
        st.subheader("📍 Interactive World Map")
        
        # Weather legend in a compact format
        st.markdown("""
        **Performance Legend:** ☀️ Rise (>2%) | ⛅ Slight (±2%) | 🌧️ Drop (-2% to -0.5%) | ⚡ Fall (<-2%)
        """)
        
        # Display world map with better sizing
        map_visualizer = WorldMapVisualizer()
        map_fig = map_visualizer.create_world_map(market_data)
        st.plotly_chart(map_fig, use_container_width=True, height=450)
        
        # Performance distribution chart
        st.subheader("📊 Performance Distribution")
        distribution_fig = map_visualizer.create_performance_chart(market_data)
        st.plotly_chart(distribution_fig, use_container_width=True, height=300)
    
    with summary_col:
        st.subheader("🎯 Market Highlights")
        
        # Filter for winners (any positive change) and losers (negative change)
        winners = market_data[market_data['change_percent'] > 0].sort_values(by='change_percent', ascending=False)
        losers = market_data[market_data['change_percent'] < 0].sort_values(by='change_percent', ascending=True)
        
        # Top gainers
        st.markdown("**🚀 Today's Winners**")
        if not winners.empty:
            for idx, row in winners.head(6).iterrows():
                st.markdown(f"""
                <div style="background-color: rgba(76, 175, 80, 0.1); padding: 10px; margin: 6px 0; border-radius: 6px; border-left: 4px solid #4CAF50;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <strong>{row['country']}</strong> {row['weather_emoji']}<br>
                            <small style="color: #666;">{row['index_name']}</small>
                        </div>
                        <div style="text-align: right;">
                            <span style="color: #4CAF50; font-weight: bold; font-size: 16px;">{row['change_percent']:+.2f}%</span><br>
                            <small style="color: #666;">{row['current_price']:.2f}</small>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No markets in positive territory today")
        
        st.markdown("**📉 Today's Losers**")
        if not losers.empty:
            for idx, row in losers.head(6).iterrows():
                st.markdown(f"""
                <div style="background-color: rgba(244, 67, 54, 0.1); padding: 10px; margin: 6px 0; border-radius: 6px; border-left: 4px solid #f44336;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <strong>{row['country']}</strong> {row['weather_emoji']}<br>
                            <small style="color: #666;">{row['index_name']}</small>
                        </div>
                        <div style="text-align: right;">
                            <span style="color: #f44336; font-weight: bold; font-size: 16px;">{row['change_percent']:+.2f}%</span><br>
                            <small style="color: #666;">{row['current_price']:.2f}</small>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.success("No markets in negative territory today!")
    
    # Interactive filters and detailed view
    st.markdown("---")
    st.subheader("🔍 Interactive Market Explorer")
    
    # Filter controls
    filter_col1, filter_col2, filter_col3 = st.columns(3)
    
    with filter_col1:
        status_filter = st.selectbox("Market Status", ["All", "Open", "Closed"])
    with filter_col2:
        trend_filter = st.selectbox("MA50 Trend", ["All", "Bullish", "Bearish"])
    with filter_col3:
        performance_filter = st.selectbox("Performance", ["All", "Winners", "Losers", "Significant Moves"])
    
    # Apply filters
    filtered_data = market_data.copy()
    
    if status_filter != "All":
        filtered_data = filtered_data[filtered_data['market_status'] == status_filter]
    
    if trend_filter != "All":
        filtered_data = filtered_data[filtered_data['ma_trend'] == trend_filter]
    
    if performance_filter == "Winners":
        filtered_data = filtered_data[filtered_data['change_percent'] > 0]
    elif performance_filter == "Losers":
        filtered_data = filtered_data[filtered_data['change_percent'] < 0]
    elif performance_filter == "Significant Moves":
        filtered_data = filtered_data[filtered_data['change_percent'].abs() > 2]
    
    # Enhanced data table
    if not filtered_data.empty:
        display_data = filtered_data.copy()
        display_data['Performance'] = display_data['weather_emoji']
        display_data['Change %'] = display_data['change_percent'].apply(lambda x: f"{x:+.2f}%")
        display_data['Price'] = display_data['current_price'].apply(lambda x: f"{x:.2f}")
        
        # Add trend indicators
        display_data['Trend'] = display_data['ma_trend'].apply(
            lambda x: "📈 Bullish" if x == "Bullish" else "📉 Bearish" if x == "Bearish" else "➖ No Data"
        )
        
        # Select and rename columns
        table_data = display_data[[
            'country', 'index_name', 'Performance', 'Price', 'Change %', 
            'Trend', 'market_status', 'local_time'
        ]].copy()
        
        table_data.columns = [
            'Country', 'Index', 'Performance', 'Current Price', 'Change %',
            'MA50 Trend', 'Market Status', 'Local Time'
        ]
        
        st.dataframe(
            table_data,
            use_container_width=True,
            hide_index=True,
            height=300
        )
        
        # Export functionality
        csv = table_data.to_csv(index=False)
        st.download_button(
            label="📄 Download Market Data (CSV)",
            data=csv,
            file_name=f"market_data_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv"
        )
    else:
        st.info("No markets match the selected filters.")
    
    # Advanced features section
    st.markdown("---")
    st.subheader("🚀 Advanced Features")
    
    feature_col1, feature_col2 = st.columns(2)
    
    with feature_col1:
        # Market sentiment analysis
        st.markdown("**📊 Market Sentiment**")
        sentiment_data = summary.get_performance_distribution(market_data)
        
        sentiment_text = f"""
        - **Strong Bulls**: {sentiment_data['significant_rise']} markets
        - **Steady**: {sentiment_data['slight_movement']} markets  
        - **Declining**: {sentiment_data['drop']} markets
        - **Strong Bears**: {sentiment_data['sharp_fall']} markets
        """
        st.markdown(sentiment_text)
        
        # Risk indicator
        volatility = market_data['change_percent'].std()
        risk_level = "High" if volatility > 2 else "Medium" if volatility > 1 else "Low"
        risk_color = "🔴" if risk_level == "High" else "🟡" if risk_level == "Medium" else "🟢"
        st.markdown(f"**Market Volatility**: {risk_color} {risk_level} ({volatility:.2f}%)")
    
    with feature_col2:
        # Trading opportunities
        st.markdown("**🎯 Trading Insights**")
        
        # Best performing by region
        best_performer = market_data.loc[market_data['change_percent'].idxmax()]
        worst_performer = market_data.loc[market_data['change_percent'].idxmin()]
        
        st.markdown(f"""
        - **Top Performer**: {best_performer['country']} ({best_performer['change_percent']:+.2f}%)
        - **Worst Performer**: {worst_performer['country']} ({worst_performer['change_percent']:+.2f}%)
        - **Bullish Markets**: {len(market_data[market_data['ma_trend'] == 'Bullish'])} of {len(market_data)}
        """)
        
        # Alert system
        if any(market_data['change_percent'] > 3):
            st.success("🚨 Strong rally detected in some markets!")
        elif any(market_data['change_percent'] < -3):
            st.error("⚠️ Significant sell-off detected!")
        else:
            st.info("📈 Markets showing normal trading patterns")
    
    # Footer with enhanced information
    st.markdown("---")
    footer_col1, footer_col2, footer_col3 = st.columns(3)
    
    with footer_col1:
        current_time = datetime.now(pytz.UTC).strftime("%Y-%m-%d %H:%M:%S UTC")
        st.caption(f"🕐 Last updated: {current_time}")
    
    with footer_col2:
        refresh_interval = st.selectbox("Auto-refresh", ["Off", "1 min", "5 min", "15 min"], index=0)
        if refresh_interval != "Off":
            interval_seconds = {"1 min": 60, "5 min": 300, "15 min": 900}[refresh_interval]
            if st.button(f"🔄 Enable Auto-refresh ({refresh_interval})"):
                st.rerun()
    
    with footer_col3:
        st.caption("📊 Data source: Yahoo Finance")
        if st.button("🔄 Refresh Data"):
            st.cache_data.clear()
            st.rerun()

if __name__ == "__main__":
    main()
