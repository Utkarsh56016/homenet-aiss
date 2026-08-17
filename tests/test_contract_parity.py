"""Test contract parity between runtime configuration and governed Phase 0 contracts."""

import pytest
from pathlib import Path
from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.core.config import ExperimentConfig



def test_contract_loader_extracts_frozen_values():
    loader = GovernedContractLoader()
    
    # 1. Schema digest parity
    schema_digest = loader.get_frozen_schema_digest()
    assert schema_digest == "5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983"
    
    # 2. Seeds list parity
    seeds = loader.get_frozen_seeds()
    assert seeds == [42, 1337, 2026, 7, 99]
    
    # 3. Split ratios parity
    split_ratios = loader.get_frozen_split_ratios()
    assert split_ratios["train"] == 0.60
    assert split_ratios["validation"] == 0.20
    assert split_ratios["final_test"] == 0.20
    
    # 4. Primary IF config parity
    if_config = loader.get_primary_if_config()
    assert if_config["n_estimators"] == 100
    assert if_config["max_samples"] == "auto"
    assert if_config["max_features"] == 1.0
    assert if_config["bootstrap"] is False
    assert if_config["contamination"] == "auto"
    
    # 5. AE training hyperparameters parity
    ae_params = loader.get_ae_training_hyperparameters()
    assert ae_params["batch_size"] == 256
    assert ae_params["max_epochs"] == 100
    assert ae_params["early_stopping_patience"] == 10
    assert ae_params["activation"] == "LeakyReLU"
    assert ae_params["initialization"] == "kaiming_uniform"

    # 6. Resource benchmark contract parity
    res_contract = loader.load_resource_benchmark_contract()
    assert res_contract["record_id"] == "rq1-resource-benchmark-contract-00"
    assert res_contract["contract_status"] == "proposed"
    assert res_contract["protocol_status"] == "frozen"
    assert res_contract["amendment"]["amendment_id"] == "AMENDMENT-RQ1-RES-PLATFORM-20260816-001"
    assert res_contract["amendment"]["primary_measurement_platform"] == "DEVELOPMENT_HOST_X86_64"
    assert res_contract["amendment"]["primary_execution_backend"] == "CPU_ONLY_SINGLE_THREAD"
    assert res_contract["amendment"]["development_host_fingerprint_status"] == "OBSERVED_AND_FROZEN"
    assert res_contract["amendment"]["authorized_development_host_fingerprint_sha256"] == "8708b25b854e1c2982c1c95127282a55cb96ff06b60441d44966d004967b5bfc"
    spec = res_contract["records"][0]
    assert spec["record_id"] == "CONTRACT-RQ1-RESOURCE-BENCHMARK-001"
    assert spec["contract_status"] == "proposed"
    assert spec["protocol_status"] == "frozen"
    assert spec["primary_measurement_platform"] == "DEVELOPMENT_HOST_X86_64"
    assert spec["formal_resource_mode"] == "FORMAL_DEVELOPMENT_HOST_RESOURCE"
    assert spec["primary_execution_backend"] == "CPU_ONLY_SINGLE_THREAD"
    assert spec["if_execution_device"] == "CPU"
    assert spec["ae_execution_device"] == "CPU"
    assert spec["cuda_accelerated_x86_resource"] == "NOT_PRIMARY"
    assert spec["development_host_fingerprint_status"] == "OBSERVED_AND_FROZEN"
    assert spec["deployment_target"] == "NVIDIA Jetson Nano Developer Kit 4GB"
    assert spec["total_validation_rows"] == 111183
    assert loader.get_authorized_workload_manifest_sha256() == "278d58d1eed7cbe94dd5d8ecf17210c15befe77ab8c946ac2438dfc1850e8742"
    assert loader.get_authorized_host_fingerprint_sha256() == "8708b25b854e1c2982c1c95127282a55cb96ff06b60441d44966d004967b5bfc"






def test_experiment_config_factory_matches_contract():
    config = ExperimentConfig.from_governed_contracts()
    assert config.dataset.schema_header_sha256 == "5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983"

    assert config.seeds == (42, 1337, 2026, 7, 99)
    assert config.split.train_ratio == 0.60
    assert config.split.validation_ratio == 0.20
    assert config.split.final_test_ratio == 0.20
    assert config.isolation_forest.n_estimators == 100
    assert config.isolation_forest.max_samples == "auto"
    assert config.autoencoder.batch_size == 256
    assert config.autoencoder.max_epochs == 100
    assert config.autoencoder.early_stopping_patience == 10
    assert config.threshold.primary_target_fpr_q == 0.01
    assert config.threshold.ablation_target_fpr_q == 0.05
    assert config.threshold.interpolation_method == "linear"
    
    # Config hash must be deterministic
    h1 = config.compute_config_hash()
    h2 = config.compute_config_hash()
    assert len(h1) == 64
    assert h1 == h2


def test_rq1_integrated_results_artifacts_exist_and_match():
    repo_root = Path(__file__).resolve().parents[1]
    res_dir = repo_root / "research" / "results"

    char_p = res_dir / "rq1-resource-characterization.md"

    int_p = res_dir / "rq1-integrated-finding.md"
    sum_p = res_dir / "rq1-resource-summary.csv"
    pareto_p = res_dir / "rq1-detection-resource-pareto.csv"

    assert char_p.is_file()
    assert int_p.is_file()
    assert sum_p.is_file()
    assert pareto_p.is_file()

    import pandas as pd
    pareto_df = pd.read_csv(pareto_p)
    assert len(pareto_df) == 20  # 4 policies * 5 batch sizes
    assert set(pareto_df["policy"]) == {"IF", "AE", "OR", "AND"}
    assert set(pareto_df["batch_size"]) == {1, 16, 64, 256, 1024}

    # At B=1, AE latency < OR latency and AE F1 >= OR F1
    ae_b1 = pareto_df[(pareto_df["policy"] == "AE") & (pareto_df["batch_size"] == 1)].iloc[0]
    or_b1 = pareto_df[(pareto_df["policy"] == "OR") & (pareto_df["batch_size"] == 1)].iloc[0]
    assert ae_b1["pipeline_latency_us"] < or_b1["pipeline_latency_us"]
    assert ae_b1["macro_fpr_q01"] < or_b1["macro_fpr_q01"]
    assert ae_b1["macro_f1_q01"] >= or_b1["macro_f1_q01"]
