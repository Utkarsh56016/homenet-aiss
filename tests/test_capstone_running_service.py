"""Running-service smoke test; uses temporary SQLite and the supplied frozen archive."""
import os
import socket
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

import httpx
import pytest

ROOT = Path(__file__).resolve().parents[1]
ARTIFACT = ROOT / 'experiments/track_a/HN-AISS-P1B-20260816-001/attempt_001/raw/Danmini_Doorbell/preprocessor.joblib'


@pytest.mark.skipif(not ARTIFACT.is_file(), reason='trusted frozen Danmini artifacts not provisioned')
def test_offline_service_restart_and_correlated_events(tmp_path):
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    base = f'http://127.0.0.1:{port}'
    db = tmp_path / 'events.sqlite3'
    env = {**os.environ, 'HOMENET_AISS_RESOURCE_ROOT': str(ROOT)}

    def start():
        process = subprocess.Popen([sys.executable, '-m', 'homenet_aiss.service', '--host', '127.0.0.1',
                                    '--port', str(port), '--db-path', str(db)],
                                   cwd=tmp_path, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(120):
            if process.poll() is not None:
                raise AssertionError('service exited before readiness')
            try:
                if httpx.get(base + '/health', timeout=0.5).status_code == 200:
                    return process
            except httpx.HTTPError:
                time.sleep(0.1)
        process.terminate()
        raise AssertionError('service did not start')

    process = start()
    try:
        sim = httpx.post(base + '/v1/demo/policy-simulation', json={'if_decision': 1, 'ae_decision': 0,
                         'vulnerability': 1, 'importance': 1, 'persist': True, 'idempotency_key': 'acceptance-1'}).json()
        assert sim['mode'] == 'POLICY_SIMULATION' and sim['model_scores'] is None
        response = httpx.post(base + '/v1/demo/run', json={'row_index': 0, 'persist': True}, timeout=30)
        assert response.status_code == 200, response.text
        record = response.json()
        assert record['decision_record']['detector_results']['isolation_forest']['anomaly_decision'] == 0
        assert record['decision_record']['action_receipt']['status'] == 'SIMULATED'
        event_id = record['event_id']
        stages = httpx.get(base + '/v1/stages', params={'correlation_id': event_id}).json()
        assert stages['total_count'] == 6
        assert stages['items'][-1]['stage'] == 'ACTION_SIMULATED'
        assert httpx.post(base + '/v1/demo/policy-simulation', json={'if_decision': 9}).status_code == 422
        with sqlite3.connect(db) as connection:
            connection.execute("CREATE TRIGGER reject_decision BEFORE INSERT ON demo_events BEGIN SELECT RAISE(ABORT, 'test'); END")
        failed = httpx.post(base + '/v1/demo/run', json={'row_index': 0, 'persist': True}, timeout=30)
        assert failed.status_code == 500
        failures = httpx.get(base + '/v1/failures').json()
        assert failures['total_count'] == 1
        assert failures['items'][0]['failure_stage'] == 'PERSISTENCE'
        assert httpx.get(base + '/v1/events').json()['total_count'] == 1
        with sqlite3.connect(db) as connection:
            connection.execute('DROP TRIGGER reject_decision')
        assert httpx.post(base + '/v1/demo/run', json={'row_index': 1, 'persist': True}, timeout=30).status_code == 200
    finally:
        process.terminate()
        process.wait(timeout=15)
    process = start()
    try:
        assert httpx.get(base + '/v1/events/' + event_id).status_code == 200
        assert httpx.get(base + '/v1/demo/policy-simulations', params={'correlation_id': sim['correlation_id']}).json()['total_count'] == 1
        assert httpx.get(base + '/v1/failures').json()['total_count'] == 1
        assert httpx.get(base + '/v1/stages', params={'correlation_id': event_id}).json()['total_count'] == 6
    finally:
        process.terminate()
        process.wait(timeout=15)
