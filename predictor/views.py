import pandas as pd
from django.shortcuts import render
import joblib
from model_generators.clustering.train_cluster import evaluate_clustering_model
from model_generators.classification.train_classifier import evaluate_classification_model
from model_generators.regression.train_regression import evaluate_regression_model
from predictor.data_exploration import (
    dataset_exploration, 
    data_exploration, 
    create_rwanda_district_map, 
    get_district_statistics,
    get_overall_statistics,
    get_clustering_metrics,
    get_within_cluster_statistics
)

# Load models once
regression_model = joblib.load("regression_model.pkl")
classification_model = joblib.load("classification_model.pkl")
clustering_model, clustering_scaler = joblib.load("model_generators/clustering/clustering_model.pkl")

# Path to the dataset
CSV_PATH = "dummy-data/vehicles_ml_dataset.csv"


def data_exploration_view(request):
    df = pd.read_csv(CSV_PATH)
    context = {
        "dataset_exploration": dataset_exploration(df),
        "overall_statistics": get_overall_statistics(df),
        "clustering_metrics": get_clustering_metrics(),
        "data_exploration": data_exploration(df),
        "rwanda_map": create_rwanda_district_map(df),
        "district_stats": get_district_statistics(df),
        "within_cluster_stats": get_within_cluster_statistics(df),
    }
    return render(request, "predictor/index.html", context)


def regression_analysis(request):
    context = {
        "evaluations": evaluate_regression_model()
    }
    if request.method == "POST":
        year = int(request.POST["year"])
        km = float(request.POST["km"])
        seats = int(request.POST["seats"])
        income = float(request.POST["income"])
        
        price = regression_model.predict([[year, km, seats, income]])[0]
        context["price"] = price
        
    return render(request, "predictor/regression_analysis.html", context)


def classification_analysis(request):
    context = {
        "evaluations": evaluate_classification_model()
    }
    if request.method == "POST":
        year = int(request.POST["year"])
        km = float(request.POST["km"])
        seats = int(request.POST["seats"])
        income = float(request.POST["income"])
        prediction = classification_model.predict([[year, km, seats, income]])[0]
        context["prediction"] = prediction
        
    return render(request, "predictor/classification_analysis.html", context)


def clustering_analysis(request):
    context = {
        "evaluations": evaluate_clustering_model()
    }
    if request.method == "POST":
        try:
            year = int(request.POST["year"])
            km = float(request.POST["km"])
            seats = int(request.POST["seats"])
            income = float(request.POST["income"])

            # Step 1: Predict price
            predicted_price = regression_model.predict([[year, km, seats, income]])[0]
            # Step 2: Scale features and predict cluster
            features_scaled = clustering_scaler.transform([[income, predicted_price]])
            cluster_id = clustering_model.predict(features_scaled)[0]
            mapping = {
                0: "Budget",
                1: "Premium"
            }
            context.update({
                "prediction": mapping.get(cluster_id, "Unknown"),
                "price": predicted_price
            })
        except Exception as e:
            context["error"] = str(e)
            
    return render(request, "predictor/clustering_analysis.html", context)