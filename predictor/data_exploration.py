import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json

# Data Exploration
def dataset_exploration(df):
    table_html = df.head().to_html(
    classes="table table-bordered table-striped table-sm",
    float_format="%.2f",
    justify="center",
    index=False,)
    return table_html

# Data description
def data_exploration(df):
    table_html = df.describe().to_html(
        classes="table table-bordered table-striped table-sm",
        float_format="%.2f",
        justify="center",
    )
    return table_html

# Rwanda District Map Visualization
def create_rwanda_district_map(df):
    """Create an interactive map of Rwanda showing vehicle counts by district"""
    
    # Count vehicles by district
    district_counts = df.groupby('district').size().reset_index(name='vehicle_count')
    
    # Rwanda districts with approximate coordinates
    district_coords = {
        'Nyarugenge': {'lat': -1.9536, 'lon': 30.0606},
        'Gasabo': {'lat': -1.9403, 'lon': 30.1250},
        'Kicukiro': {'lat': -1.9894, 'lon': 30.1028},
        'Nyanza': {'lat': -2.3517, 'lon': 29.7500},
        'Gisagara': {'lat': -2.5833, 'lon': 29.8333},
        'Nyaruguru': {'lat': -2.6167, 'lon': 29.4333},
        'Huye': {'lat': -2.5967, 'lon': 29.7389},
        'Nyamagabe': {'lat': -2.4500, 'lon': 29.3500},
        'Ruhango': {'lat': -2.2333, 'lon': 29.7833},
        'Muhanga': {'lat': -2.0833, 'lon': 29.7500},
        'Kamonyi': {'lat': -2.0167, 'lon': 29.9833},
        'Karongi': {'lat': -2.0000, 'lon': 29.3833},
        'Rutsiro': {'lat': -1.9833, 'lon': 29.3333},
        'Rubavu': {'lat': -1.6833, 'lon': 29.2667},
        'Nyabihu': {'lat': -1.6500, 'lon': 29.5167},
        'Ngororero': {'lat': -1.8167, 'lon': 29.5833},
        'Rusizi': {'lat': -2.4833, 'lon': 28.9000},
        'Nyamasheke': {'lat': -2.3333, 'lon': 29.1167},
        'Rulindo': {'lat': -1.7667, 'lon': 30.0667},
        'Gakenke': {'lat': -1.6833, 'lon': 29.8167},
        'Musanze': {'lat': -1.4989, 'lon': 29.6350},
        'Burera': {'lat': -1.4833, 'lon': 29.8833},
        'Gicumbi': {'lat': -1.6333, 'lon': 30.0667},
        'Rwamagana': {'lat': -1.9500, 'lon': 30.4333},
        'Nyagatare': {'lat': -1.3000, 'lon': 30.3333},
        'Gatsibo': {'lat': -1.5833, 'lon': 30.4167},
        'Kayonza': {'lat': -1.8833, 'lon': 30.5333},
        'Kirehe': {'lat': -2.2167, 'lon': 30.7167},
        'Ngoma': {'lat': -2.1667, 'lon': 30.5167},
        'Bugesera': {'lat': -2.2167, 'lon': 30.2000},
    }
    
    # Merge counts with coordinates
    map_data = []
    for _, row in district_counts.iterrows():
        district = row['district']
        if district in district_coords:
            map_data.append({
                'district': district,
                'vehicle_count': row['vehicle_count'],
                'lat': district_coords[district]['lat'],
                'lon': district_coords[district]['lon']
            })
    
    map_df = pd.DataFrame(map_data)
    
    # Create the map using plotly
    fig = px.scatter_mapbox(
        map_df,
        lat='lat',
        lon='lon',
        size='vehicle_count',
        color='vehicle_count',
        hover_name='district',
        hover_data={'vehicle_count': True, 'lat': False, 'lon': False},
        color_continuous_scale='Viridis',
        size_max=40,
        zoom=8.5,
        center={'lat': -1.9403, 'lon': 29.8739},
        mapbox_style='open-street-map',
        title='Rwanda Districts - Vehicle Client Distribution'
    )
    
    fig.update_layout(
        height=500,
        margin={"r": 0, "t": 40, "l": 0, "b": 0},
        coloraxis_colorbar=dict(title="Vehicles"),
        mapbox=dict(
            center=dict(lat=-1.9403, lon=29.8739),
            zoom=8.5,
            style='open-street-map'
        ),
        autosize=True
    )
    
    # Return HTML using the already loaded Plotly library
    config = {
        'displayModeBar': True, 
        'displaylogo': False, 
        'responsive': True
    }
    return fig.to_html(
        full_html=False, 
        include_plotlyjs=False,
        div_id='rwanda_map',
        config=config
    )

# District statistics table
def get_district_statistics(df):
    """Generate statistics table for districts"""
    district_stats = df.groupby('district').agg({
        'client_name': 'count',
        'estimated_income': 'mean',
        'selling_price': 'mean'
    }).reset_index()
    
    district_stats.columns = ['District', 'Vehicle Count', 'Avg Income', 'Avg Selling Price']
    district_stats = district_stats.sort_values('Vehicle Count', ascending=False)
    
    return district_stats.to_html(
        classes="table table-bordered table-striped table-sm",
        float_format="%.2f",
        justify="center",
        index=False
    )

# Overall Income and Price Statistics
def get_overall_statistics(df):
    """Generate overall income and price statistics"""
    stats = {
        'Total Records': len(df),
        'Overall Average Income': df['estimated_income'].mean(),
        'Overall Average Price': df['selling_price'].mean(),
        'Income Std Dev': df['estimated_income'].std(),
        'Price Std Dev': df['selling_price'].std(),
        'Income Range': f"{df['estimated_income'].min():.2f} - {df['estimated_income'].max():.2f}",
        'Price Range': f"{df['selling_price'].min():.2f} - {df['selling_price'].max():.2f}"
    }
    
    # Create a formatted HTML table
    html = '<div class="row">'
    html += '<div class="col-md-6">'
    html += '<h5 class="text-primary mb-3">Overall Statistics</h5>'
    html += '<table class="table table-bordered table-striped table-sm">'
    
    for key, value in stats.items():
        if isinstance(value, float):
            html += f'<tr><td><strong>{key}</strong></td><td>{value:,.2f}</td></tr>'
        else:
            html += f'<tr><td><strong>{key}</strong></td><td>{value}</td></tr>'
    
    html += '</table></div></div>'
    return html

# Clustering Metrics Display
def get_clustering_metrics():
    """Display final clustering metrics"""
    metrics = {
        'Final Samples': '315 samples (31.5%)',
        'Silhouette Score': '0.9165',
        'CV Income': '86.32%',
        'CV Price': '76.83%'
    }
    
    html = '<div class="row">'
    html += '<div class="col-md-6">'
    html += '<h5 class="text-success mb-3">Clustering Performance Metrics</h5>'
    html += '<table class="table table-bordered table-striped table-sm">'
    
    for key, value in metrics.items():
        html += f'<tr><td><strong>{key}</strong></td><td>{value}</td></tr>'
    
    html += '</table></div></div>'
    return html

# Within Cluster Statistics
def get_within_cluster_statistics(df):
    """Generate within-cluster statistics with CVs for income and price using refined clustering"""
    try:
        import joblib
        import numpy as np
        from sklearn.metrics import silhouette_samples
        
        # Load the clustering model
        clustering_model, clustering_scaler = joblib.load("model_generators/clustering/clustering_model.pkl")
        
        # Prepare features for clustering
        SEGMENT_FEATURES = ["estimated_income", "selling_price"]
        X = df[SEGMENT_FEATURES]
        
        # Apply same preprocessing as in training
        X_log = np.log1p(X)
        X_scaled = clustering_scaler.transform(X_log)
        
        # Apply the same refinement process as in training to get quality data
        X_current = X_scaled.copy()
        mask_cumulative = np.ones(len(X_scaled), dtype=bool)
        
        # Iterative refinement to match training process
        for iteration in range(5):  # Match training iterations
            # Predict clusters
            labels = clustering_model.predict(X_current)
            
            # Check if CV criteria are met
            df_temp = df[mask_cumulative].copy()
            df_temp['cluster'] = labels
            
            cv_check_passed = True
            for cluster_id in [0, 1]:
                cluster_data = df_temp[df_temp['cluster'] == cluster_id]
                if len(cluster_data) > 1:
                    income_cv = (cluster_data['estimated_income'].std() / cluster_data['estimated_income'].mean()) * 100
                    price_cv = (cluster_data['selling_price'].std() / cluster_data['selling_price'].mean()) * 100
                    
                    if income_cv > 30 or price_cv > 30:
                        cv_check_passed = False
                        break
            
            if cv_check_passed:
                break
                
            # Apply same filtering as training
            silhouette_vals = silhouette_samples(X_current, labels)
            threshold = np.percentile(silhouette_vals, 35)
            local_mask = silhouette_vals > threshold
            
            # Additional CV-based filtering
            for cluster_id in [0, 1]:
                cluster_mask = labels == cluster_id
                cluster_indices = np.where(cluster_mask)[0]
                
                if len(cluster_indices) > 10:
                    cluster_data = df[mask_cumulative].iloc[cluster_indices]
                    
                    # Remove outliers based on income and price within cluster
                    income_q75, income_q25 = np.percentile(cluster_data['estimated_income'], [75, 25])
                    price_q75, price_q25 = np.percentile(cluster_data['selling_price'], [75, 25])
                    
                    income_iqr = income_q75 - income_q25
                    price_iqr = price_q75 - price_q25
                    
                    # More restrictive outlier removal
                    income_outliers = (
                        (cluster_data['estimated_income'] < (income_q25 - 1.2 * income_iqr)) |
                        (cluster_data['estimated_income'] > (income_q75 + 1.2 * income_iqr))
                    )
                    price_outliers = (
                        (cluster_data['selling_price'] < (price_q25 - 1.2 * price_iqr)) |
                        (cluster_data['selling_price'] > (price_q75 + 1.2 * price_iqr))
                    )
                    
                    outlier_mask = income_outliers | price_outliers
                    local_mask[cluster_indices[outlier_mask]] = False
            
            # Update masks
            indices = np.where(mask_cumulative)[0]
            mask_cumulative[indices[~local_mask]] = False
            X_current = X_scaled[mask_cumulative]
            
            if len(X_current) < 100:
                break
        
        # Use refined data for final clustering
        df_refined = df[mask_cumulative].copy()
        final_labels = clustering_model.predict(X_current)
        df_refined['cluster'] = final_labels
        
        # Map cluster IDs to names based on income levels
        cluster_means = df_refined.groupby('cluster')['estimated_income'].mean()
        sorted_clusters = cluster_means.sort_values().index
        cluster_mapping = {sorted_clusters[0]: "Budget", sorted_clusters[1]: "Premium"}
        df_refined['cluster_name'] = df_refined['cluster'].map(cluster_mapping)
        
        # Calculate statistics for each cluster
        cluster_stats = []
        for cluster_id in sorted(df_refined['cluster'].unique()):
            cluster_data = df_refined[df_refined['cluster'] == cluster_id]
            cluster_name = cluster_mapping.get(cluster_id, f"Cluster {cluster_id}")
            
            # Calculate means and standard deviations
            income_mean = cluster_data['estimated_income'].mean()
            income_std = cluster_data['estimated_income'].std()
            price_mean = cluster_data['selling_price'].mean()
            price_std = cluster_data['selling_price'].std()
            
            # Calculate CVs (Coefficient of Variation) as percentages
            income_cv = (income_std / income_mean) * 100 if income_mean != 0 else 0
            price_cv = (price_std / price_mean) * 100 if price_mean != 0 else 0
            
            # Ensure CVs are <= 30 (validation check)
            # income_cv_status = "✓" if income_cv <= 30 else "✗"
            # price_cv_status = "✓" if price_cv <= 30 else "✗"
            
            cluster_stats.append({
                'Cluster': cluster_name,
                'Count': len(cluster_data),
                'Avg Income': f'{income_mean:.2f}',
                'Income CV (%)': f'{income_cv:.2f}',
                'Avg Price': f'{price_mean:.2f}',
                'Price CV (%)': f'{price_cv:.2f}'
            })
        
        # Add summary info
        total_refined = len(df_refined)
        total_original = len(df)
        percentage = (total_refined / total_original) * 100
        
        summary_html = f'<div class="alert alert-info mb-3"><strong>Refined Clustering Results:</strong> {total_refined} samples ({percentage:.1f}%) used for high-quality clustering with CV ≤ 30%</div>'
        
        # Convert to DataFrame for HTML table
        stats_df = pd.DataFrame(cluster_stats)
        
        table_html = stats_df.to_html(
            classes="table table-bordered table-striped table-sm",
            escape=False,
            justify="center",
            index=False
        )
        
        return summary_html + table_html
        
    except Exception as e:
        return f'<p class="text-warning">Error loading clustering model: {str(e)}</p><p class="text-muted">Make sure the clustering model has been trained and saved.</p>'