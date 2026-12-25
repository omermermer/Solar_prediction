ONE MORE SHORT RUN (Reviewer 3)
===============================
1. Copy revision_experiments.py into the Solar_prediction folder (replace the old one).
2. In the same terminal/environment as before, run only the new block:

       python revision_experiments.py --blocks H

   It fits every 3-, 4- and 5-learner stacking combination of k-NN, DT, GB, RF and XGBoost
   on 2015-2022, scores them on 2023-2024, and records the meta-learner weights.
   Expected time: about 10-20 minutes.
3. Send back the two files it writes:
       outputs/revision/H_combinations.csv
       outputs/revision/H_meta_weights.csv
