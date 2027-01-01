"""Compares three models and keeps the one with the lowest RMSE."""
import pickle

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder

from pathlib import Path

from factory_optimizer.data import FEATURES, load_data

df = load_data()
X_train, X_test, y_train, y_test = train_test_split(
    df[FEATURES], df["lead_days"], test_size=0.2, random_state=42)

models = {
    "Linear Regression": LinearRegression(),
    "Random Forest": RandomForestRegressor(n_estimators=100, min_samples_leaf=5, random_state=42),
    "Gradient Boosting": GradientBoostingRegressor(random_state=42),
}
best_rmse, best = float("inf"), None
for name, model in models.items():
    encode = ColumnTransformer(
        [("cat", OneHotEncoder(handle_unknown="ignore"), ["ship_mode", "city"])],
        remainder="passthrough")
    pipe = make_pipeline(encode, model).fit(X_train, y_train)
    pred = pipe.predict(X_test)
    rmse = mean_squared_error(y_test, pred) ** 0.5
    print(f"{name}: MAE={mean_absolute_error(y_test, pred):.2f} "
          f"RMSE={rmse:.2f} R2={r2_score(y_test, pred):.3f}")
    if rmse < best_rmse:
        best_rmse, best = rmse, pipe

model_path = Path(__file__).resolve().parents[1] / "models" / "model.pkl"
model_path.parent.mkdir(parents=True, exist_ok=True)
with open(model_path, "wb") as f:
    pickle.dump(best, f)
print(f"Saved {model_path}")
