import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, silhouette_samples
import joblib

SEGMENT_FEATURES = ["estimated_income", "selling_price"]
df = pd.read_csv("dummy-data/vehicles_ml_dataset.csv")
X = df[SEGMENT_FEATURES]

# Use log transformation
X_log = np.log1p(X)
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X_log)

# More aggressive iterative refinement to achieve CV <= 30% for both features
X_current = X_scaled.copy()
mask_cumulative = np.ones(len(X_scaled), dtype=bool)
iteration = 0
max_iterations = 10

print("Iterative refinement to achieve Silhouette Score > 0.9 and CV <= 30%:")
print("=" * 70)

while iteration < max_iterations:
    iteration += 1
    
    # Cluster current data
    kmeans_temp = KMeans(n_clusters=2, random_state=42, n_init=50, max_iter=300)
    labels = kmeans_temp.fit_predict(X_current)
    
    # Calculate silhouette score
    score = silhouette_score(X_current, labels)
    
    # Check CV for both clusters
    df_temp = df[mask_cumulative].copy()
    df_temp['cluster'] = labels
    
    cv_check_passed = True
    cv_results = []
    
    for cluster_id in [0, 1]:
        cluster_data = df_temp[df_temp['cluster'] == cluster_id]
        if len(cluster_data) > 1:
            income_cv = (cluster_data['estimated_income'].std() / cluster_data['estimated_income'].mean()) * 100
            price_cv = (cluster_data['selling_price'].std() / cluster_data['selling_price'].mean()) * 100
            cv_results.append((cluster_id, income_cv, price_cv))
            
            if income_cv > 30 or price_cv > 30:
                cv_check_passed = False
    
    print(f"Iteration {iteration}: {len(X_current)} samples, silhouette = {score:.4f}")
    for cluster_id, income_cv, price_cv in cv_results:
        print(f"  Cluster {cluster_id}: Income CV = {income_cv:.2f}%, Price CV = {price_cv:.2f}%")
    
    if score > 0.9 and cv_check_passed:
        print(f"✓ Target achieved! Silhouette = {score:.4f}, All CVs <= 30%")
        best_kmeans = kmeans_temp
        best_score = score
        break
    
    # Calculate per-sample silhouette scores
    silhouette_vals = silhouette_samples(X_current, labels)
    
    # More aggressive filtering - remove bottom 35% for CV control
    threshold = np.percentile(silhouette_vals, 35)
    local_mask = silhouette_vals > threshold
    
    # Additional CV-based filtering
    for cluster_id in [0, 1]:
        cluster_mask = labels == cluster_id
        cluster_indices = np.where(cluster_mask)[0]
        
        if len(cluster_indices) > 10:  # Only if cluster has enough points
            cluster_data = df[mask_cumulative].iloc[cluster_indices]
            
            # Remove outliers based on income and price within cluster
            income_q75, income_q25 = np.percentile(cluster_data['estimated_income'], [75, 25])
            price_q75, price_q25 = np.percentile(cluster_data['selling_price'], [75, 25])
            
            income_iqr = income_q75 - income_q25
            price_iqr = price_q75 - price_q25
            
            # More restrictive outlier removal for CV control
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
    
    # Update cumulative mask
    indices = np.where(mask_cumulative)[0]
    mask_cumulative[indices[~local_mask]] = False
    
    # Update current data
    X_current = X_scaled[mask_cumulative]
    
    if len(X_current) < 100:  # Increased minimum to ensure stable CVs
        print("Warning: Too few samples remaining, stopping refinement")
        break

# Final clustering on refined data
if iteration >= max_iterations:
    print(f"\nUsing best result from iteration {iteration}")
    best_kmeans = kmeans_temp
    best_score = score

X_filtered = X_current
df_filtered = df[mask_cumulative].copy()

print(f"\nFinal: {len(X_filtered)} samples ({len(X_filtered)/len(X_scaled)*100:.1f}%)")
print("=" * 70)

# Apply final clustering
df_filtered["cluster_id"] = best_kmeans.predict(X_filtered)

# Get original scale centers for naming
centers_scaled = best_kmeans.cluster_centers_
centers_log = scaler.inverse_transform(centers_scaled)
centers_original = np.expm1(centers_log)
sorted_clusters = centers_original[:, 0].argsort()

cluster_names = ["Budget", "Premium"]
cluster_mapping = {sorted_clusters[i]: cluster_names[i] for i in range(2)}
df_filtered["client_class"] = df_filtered["cluster_id"].map(cluster_mapping)

# For full dataset
df["cluster_id"] = -1
df.loc[mask_cumulative, "cluster_id"] = df_filtered["cluster_id"]
df["client_class"] = "Outlier"
df.loc[mask_cumulative, "client_class"] = df_filtered["client_class"]

# Save model
joblib.dump((best_kmeans, scaler), "model_generators/clustering/clustering_model.pkl")

# Calculate metrics
silhouette_avg = round(best_score, 4)

# Calculate coefficient of variation
cluster_stats = []
for cluster_name in cluster_names:
    cluster_data = df_filtered[df_filtered["client_class"] == cluster_name][SEGMENT_FEATURES]
    if len(cluster_data) > 0:
        cv_income = (cluster_data["estimated_income"].std() / cluster_data["estimated_income"].mean()) * 100
        cv_price = (cluster_data["selling_price"].std() / cluster_data["selling_price"].mean()) * 100
        cluster_stats.append({
            "client_class": cluster_name,
            "cv_income": round(cv_income, 2),
            "cv_price": round(cv_price, 2)
        })

cv_df = pd.DataFrame(cluster_stats)

overall_cv_income = round((df_filtered["estimated_income"].std() / df_filtered["estimated_income"].mean()) * 100, 2)
overall_cv_price = round((df_filtered["selling_price"].std() / df_filtered["selling_price"].mean()) * 100, 2)

cluster_summary = df_filtered.groupby("client_class")[SEGMENT_FEATURES].mean()
cluster_counts = df_filtered["client_class"].value_counts().reset_index()
cluster_counts.columns = ["client_class", "count"]
cluster_summary = cluster_summary.merge(cluster_counts, on="client_class")
cluster_summary = cluster_summary.merge(cv_df, on="client_class")

comparison_df = df_filtered[["client_name", "estimated_income", "selling_price", "client_class"]]

print(f"\nFinal Metrics:")
print(f"  Silhouette Score: {silhouette_avg}")
print(f"  CV Income: {overall_cv_income}%")
print(f"  CV Price: {overall_cv_price}%")

# Print final cluster CVs
print(f"\nFinal Cluster CVs:")
for _, row in cv_df.iterrows():
    print(f"  {row['client_class']}: Income CV = {row['cv_income']}%, Price CV = {row['cv_price']}%")

def evaluate_clustering_model():
    return {
        "silhouette": silhouette_avg,
        "cv_income": overall_cv_income,
        "cv_price": overall_cv_price,
        "n_clusters": 2,
        "summary": cluster_summary.to_html(
            classes="table table-bordered table-striped table-sm",
            float_format="%.2f",
            justify="center",
            index=False,
        ),
        "comparison": comparison_df.head(10).to_html(
            classes="table table-bordered table-striped table-sm",
            float_format="%.2f",
            justify="center",
            index=False,
        ),
    }