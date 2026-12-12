"""
Layer 3: Behavioral Biometrics Dataset Generator
Generates realistic benchmark keystroke and mouse dynamics dataset for laptops:
- Valid User (Legitimate Owner): Natural typing cadence, consistent hold/flight times, smooth mouse trajectories.
- Impostor 1 (Fast Aggressive Attacker): Shorter flight times, erratic high velocity mouse sweeps.
- Impostor 2 (Casual / Hesitant Intruder): Abnormally long flight times, high backspace error correction, low mouse straightness.
- Impostor 3 (Automated Bot / Script): Zero-variance synthetic intervals, robotic straight mouse vectors.
"""

import os
import numpy as np
import pandas as pd

def generate_behavioral_dataset(n_samples: int = 5000, random_seed: int = 42) -> pd.DataFrame:
    np.random.seed(random_seed)
    n_valid = int(n_samples * 0.55)
    n_impostor = n_samples - n_valid

    # Features:
    # 1. mean_hold_time_ms (time key is held down)
    # 2. std_hold_time_ms
    # 3. mean_flight_time_ms (time between key release and next key press)
    # 4. std_flight_time_ms
    # 5. typing_speed_wpm (words per minute)
    # 6. mouse_speed_mean (px / sec)
    # 7. mouse_curvature_ratio (trajectory length / direct distance, 1.0 = straight)
    # 8. mouse_jerk_mean (rate of change of acceleration)
    # 9. click_duration_ms
    # 10. error_correction_rate (backspace/delete keystroke ratio)

    # Valid User distribution (Normal, skilled laptop user)
    valid_data = {
        "mean_hold_time_ms": np.random.normal(82.0, 6.5, n_valid),
        "std_hold_time_ms": np.random.normal(14.0, 2.5, n_valid),
        "mean_flight_time_ms": np.random.normal(128.0, 15.0, n_valid),
        "std_flight_time_ms": np.random.normal(32.0, 5.0, n_valid),
        "typing_speed_wpm": np.random.normal(68.0, 7.0, n_valid),
        "mouse_speed_mean": np.random.normal(420.0, 45.0, n_valid),
        "mouse_curvature_ratio": np.random.normal(1.22, 0.08, n_valid),
        "mouse_jerk_mean": np.random.normal(1450.0, 180.0, n_valid),
        "click_duration_ms": np.random.normal(92.0, 10.0, n_valid),
        "error_correction_rate": np.random.normal(0.045, 0.015, n_valid),
        "is_valid_user": np.ones(n_valid, dtype=int),
        "user_profile": ["Legitimate_Owner"] * n_valid
    }

    # Impostors (divide into 3 groups)
    n_imp1 = n_impostor // 3
    n_imp2 = n_impostor // 3
    n_imp3 = n_impostor - n_imp1 - n_imp2

    # Impostor 1: Fast aggressive hacker
    imp1_data = {
        "mean_hold_time_ms": np.random.normal(55.0, 5.0, n_imp1),
        "std_hold_time_ms": np.random.normal(8.0, 1.5, n_imp1),
        "mean_flight_time_ms": np.random.normal(75.0, 10.0, n_imp1),
        "std_flight_time_ms": np.random.normal(18.0, 3.0, n_imp1),
        "typing_speed_wpm": np.random.normal(105.0, 9.0, n_imp1),
        "mouse_speed_mean": np.random.normal(780.0, 80.0, n_imp1),
        "mouse_curvature_ratio": np.random.normal(1.48, 0.12, n_imp1),
        "mouse_jerk_mean": np.random.normal(2600.0, 300.0, n_imp1),
        "click_duration_ms": np.random.normal(60.0, 8.0, n_imp1),
        "error_correction_rate": np.random.normal(0.02, 0.008, n_imp1),
        "is_valid_user": np.zeros(n_imp1, dtype=int),
        "user_profile": ["Impostor_Aggressive"] * n_imp1
    }

    # Impostor 2: Hesitant / Guest / Casual Intruder
    imp2_data = {
        "mean_hold_time_ms": np.random.normal(125.0, 14.0, n_imp2),
        "std_hold_time_ms": np.random.normal(26.0, 4.0, n_imp2),
        "mean_flight_time_ms": np.random.normal(245.0, 35.0, n_imp2),
        "std_flight_time_ms": np.random.normal(65.0, 10.0, n_imp2),
        "typing_speed_wpm": np.random.normal(36.0, 6.0, n_imp2),
        "mouse_speed_mean": np.random.normal(220.0, 35.0, n_imp2),
        "mouse_curvature_ratio": np.random.normal(1.65, 0.15, n_imp2),
        "mouse_jerk_mean": np.random.normal(820.0, 120.0, n_imp2),
        "click_duration_ms": np.random.normal(145.0, 18.0, n_imp2),
        "error_correction_rate": np.random.normal(0.12, 0.03, n_imp2),
        "is_valid_user": np.zeros(n_imp2, dtype=int),
        "user_profile": ["Impostor_Hesitant"] * n_imp2
    }

    # Impostor 3: Automated Bot / Synthetic replay attack
    imp3_data = {
        "mean_hold_time_ms": np.random.normal(80.0, 0.8, n_imp3),
        "std_hold_time_ms": np.random.normal(2.0, 0.4, n_imp3),
        "mean_flight_time_ms": np.random.normal(100.0, 1.0, n_imp3),
        "std_flight_time_ms": np.random.normal(3.0, 0.5, n_imp3),
        "typing_speed_wpm": np.random.normal(90.0, 1.5, n_imp3),
        "mouse_speed_mean": np.random.normal(550.0, 10.0, n_imp3),
        "mouse_curvature_ratio": np.random.normal(1.02, 0.01, n_imp3),
        "mouse_jerk_mean": np.random.normal(300.0, 30.0, n_imp3),
        "click_duration_ms": np.random.normal(80.0, 1.0, n_imp3),
        "error_correction_rate": np.random.normal(0.001, 0.0005, n_imp3),
        "is_valid_user": np.zeros(n_imp3, dtype=int),
        "user_profile": ["Impostor_SyntheticBot"] * n_imp3
    }

    df_valid = pd.DataFrame(valid_data)
    df_imp1 = pd.DataFrame(imp1_data)
    df_imp2 = pd.DataFrame(imp2_data)
    df_imp3 = pd.DataFrame(imp3_data)

    df_combined = pd.concat([df_valid, df_imp1, df_imp2, df_imp3], ignore_index=True)
    # Clip physical boundaries
    df_combined["error_correction_rate"] = df_combined["error_correction_rate"].clip(lower=0.0, upper=1.0)
    df_combined["mouse_curvature_ratio"] = df_combined["mouse_curvature_ratio"].clip(lower=1.0)

    # Shuffle dataset
    df_combined = df_combined.sample(frac=1.0, random_state=random_seed).reset_index(drop=True)
    return df_combined

if __name__ == "__main__":
    df = generate_behavioral_dataset(5000)
    out_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(out_dir, "behavioral_biometrics.csv")
    df.to_csv(data_path, index=False)
    print(f"Generated dataset with {len(df)} samples saved to: {data_path}")
    print(df["user_profile"].value_counts())
