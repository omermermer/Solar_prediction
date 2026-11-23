from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import (RandomForestRegressor,
                              ExtraTreesRegressor,
                              GradientBoostingRegressor,
                              AdaBoostRegressor,
                              HistGradientBoostingRegressor)
from sklearn.neighbors import KNeighborsRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from sklearn.base import clone
from xgboost import XGBRegressor
from lightgbm import LGBMRegressor
import warnings
warnings.filterwarnings("ignore")


models = {
   "LR"     : LinearRegression(),
   "DT"     : DecisionTreeRegressor(max_depth=None, random_state=42),
   "RF"     : RandomForestRegressor(n_estimators=100, random_state=42),
   "ET"     : ExtraTreesRegressor(n_estimators=100, random_state=42),
   "GBM"    : GradientBoostingRegressor(n_estimators=100, learning_rate=0.1, max_depth=3, random_state=42),
   "HistGBRT": HistGradientBoostingRegressor(max_iter=100, learning_rate=0.1, max_depth=None, random_state=42),
   "LGBM"   : LGBMRegressor(n_estimators=100, learning_rate=0.1, verbose=-1, random_state=42),
   "XGBoost": XGBRegressor(n_estimators=100, eta=0.3, max_depth=6, verbosity=0, random_state=42),
   "AdaBoost": AdaBoostRegressor(n_estimators=100, learning_rate=0.1, random_state=42),
   "k-NN"   : Pipeline([("scaler", StandardScaler()), ("knn", KNeighborsRegressor(n_neighbors=5))]),
   "MLP"    : Pipeline([("scaler", StandardScaler()), ("mlp", MLPRegressor(hidden_layer_sizes=(100,), activation="relu", solver="adam", max_iter=1000, random_state=42))]),
}


import pandas as pd
from sklearn.pipeline import Pipeline

# 1. Boş bir liste oluşturup tüm model parametrelerini toplayalım
extracted_params = []

for name, model in models.items():
    # Model bir Pipeline mimarisi mi kontrol et
    if isinstance(model, Pipeline):
        # Pipeline'ın son adımındaki asıl tahminleyiciyi (regressor) al
        actual_model = model.steps[-1][1]
        params = actual_model.get_params()
        params['is_pipeline'] = "Yes"
    else:
        params = model.get_params()
        params['is_pipeline'] = "No"
    
    # Model adını parametre sözlüğüne ekle
    params['Model'] = name
    extracted_params.append(params)

# 2. Veriyi DataFrame'e dönüştür
df_raw = pd.DataFrame(extracted_params)

# 3. Görsel okunabilirliği artırmak için tabloyu transpoze edelim (Dikey Matris)
# Model isimlerini sütun başlığı yapacağız
df_table = df_raw.set_index('Model').T

# Tablonun en üstüne 'is_pipeline' bilgisini sabitleyip gerisini alfabetik sıralayalım
pipeline_row = df_table.loc[['is_pipeline']]
other_rows = df_table.drop('is_pipeline').sort_index()
df_final = pd.concat([pipeline_row, other_rows])

# 4. Tabloyu terminalde veya Jupyter Notebook'ta temizce göster
print(df_final.to_markdown()) # Markdown formatında çıktı almak için
# Jupyter için direkt: display(df_final)