"""Lightweight fallback model for environments that cannot load scikit-learn."""


SHIP_DAYS = {"Same Day": 0, "Express": 2, "Standard": 5}


class LeadTimeModel:
    def predict(self, rows):
        distances = rows["distance_km"].to_numpy()
        ship_days = rows["ship_mode"].map(SHIP_DAYS).to_numpy()
        return ship_days + distances / 400
