reREVISION RUN - instructions
===========================

1. Copy revision_experiments.py and revision_shap.py into the repository root
   (the Solar_prediction folder that contains main.py and data/processed/).

2. Open a terminal in that folder (the same Python environment that runs main.py;
   it needs pandas, numpy, scipy, scikit-learn, xgboost, matplotlib).
   The shap package is NOT required; Shapley values are computed exactly by the script.

3. Run, in this order:

       python revision_experiments.py
       python revision_shap.py

   The first command runs blocks A-G (about 1-4 hours depending on the computer;
   block F, the hyperparameter search, is the longest). Each block writes its CSV
   as soon as it finishes, so if the run stops you can restart only the missing blocks, e.g.
       python revision_experiments.py --blocks F G
   The second command takes roughly 10-40 minutes.

4. Zip the folder  outputs/revision  and attach the zip to the chat.

Please keep the computer awake (no sleep) while it runs.
