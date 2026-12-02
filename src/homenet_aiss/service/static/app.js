/**
 * HomeNet-AiSS Web Operations Console
 * Client Logic and Polled Telemetry Visualizer (3-Second Polling)
 */

(function () {
  'use strict';

  document.getElementById('btn-policy-simulation').addEventListener('click', async () => {
    const output = document.getElementById('policy-simulation-result');
    output.hidden = false;
    output.textContent = 'POLICY_SIMULATION — evaluating hypothetical decisions…';
    try {
      const response = await fetch('/v1/demo/policy-simulation', {
        method: 'POST', headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({if_decision: 1, ae_decision: 0, vulnerability: 1, importance: 1, persist: true})
      });
      if (!response.ok) throw new Error('Policy simulation failed');
      const result = await response.json();
      output.textContent = `POLICY_SIMULATION — hypothetical IF=1, AE=0, V=1, D=1; no model inference or scores. P0 ${result.policy_decisions.P0} · P1 ${result.policy_decisions.P1} · P2 ${result.policy_decisions.P2}. Stored hypothetical simulation; no network enforcement.`;
    } catch (_) { output.textContent = 'POLICY_SIMULATION unavailable — no result recorded.'; }
  });


  // --- API Client ---
  const api = {
    async getHealth() {
      const res = await fetch('/health');
      if (!res.ok) throw new Error(`Health check failed: ${res.status}`);
      return res.json();
    },

    async getCapabilities() {
      const res = await fetch('/v1/runtime/capabilities');
      if (!res.ok) throw new Error(`Capabilities check failed: ${res.status}`);
      return res.json();
    },

    async getDevices() {
      const res = await fetch('/v1/devices');
      if (!res.ok) throw new Error(`Devices check failed: ${res.status}`);
      return res.json();
    },

    async listEvents(device = '', finalAction = '', limit = 100) {
      const params = new URLSearchParams({ limit: limit.toString(), offset: '0' });
      if (device) params.append('device', device);
      if (finalAction) params.append('final_action', finalAction);
      const res = await fetch(`/v1/events?${params.toString()}`);
      if (!res.ok) throw new Error(`List events failed: ${res.status}`);
      return res.json();
    },

    async getEvent(eventId) {
      const res = await fetch(`/v1/events/${encodeURIComponent(eventId)}`);
      if (!res.ok) throw new Error(`Get event failed: ${res.status}`);
      return res.json();
    },

    async runDemo(payload) {
      const res = await fetch('/v1/demo/run', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || errData.message || `Demo run failed: ${res.status}`);
      }
      return res.json();
    },
  };

  // --- State ---
  const state = {
    devices: [],
    events: [],
    selectedEvent: null,
    filterDevice: '',
    filterAction: '',
    pollIntervalMs: 3000,
    pollTimer: null,
  };

  // --- DOM Elements ---
  const dom = {
    statusDot: document.getElementById('status-dot'),
    statusText: document.getElementById('status-text'),
    hdrEventCount: document.getElementById('hdr-event-count'),
    hdrDeviceCount: document.getElementById('hdr-device-count'),

    // Sidebar Overview
    metricTotalEvents: document.getElementById('metric-total-events'),
    metricMonitorCount: document.getElementById('metric-monitor-count'),
    metricRateLimitCount: document.getElementById('metric-ratelimit-count'),
    metricBlockCount: document.getElementById('metric-block-count'),
    metricAgreeCount: document.getElementById('metric-agree-count'),
    metricDisagreeCount: document.getElementById('metric-disagree-count'),

    // Filters
    filterDevice: document.getElementById('filter-device'),
    filterAction: document.getElementById('filter-action'),
    deviceList: document.getElementById('device-list'),

    // Main Inspector
    inspEventId: document.getElementById('insp-event-id'),
    inspDeviceName: document.getElementById('insp-device-name'),
    inspInputHash: document.getElementById('insp-input-hash'),
    inspIfScore: document.getElementById('insp-if-score'),
    inspIfThresh: document.getElementById('insp-if-thresh'),
    inspIfDec: document.getElementById('insp-if-dec'),
    inspAeSeed: document.getElementById('insp-ae-seed'),
    inspAeScore: document.getElementById('insp-ae-score'),
    inspAeThresh: document.getElementById('insp-ae-thresh'),
    inspAeDec: document.getElementById('insp-ae-dec'),
    inspCVal: document.getElementById('insp-c-val'),
    inspCBadge: document.getElementById('insp-c-badge'),
    inspCtxV: document.getElementById('insp-ctx-v'),
    inspCtxD: document.getElementById('insp-ctx-d'),
    inspCtxR: document.getElementById('insp-ctx-r'),
    inspCtxPreset: document.getElementById('insp-ctx-preset'),
    inspP0Action: document.getElementById('insp-p0-action'),
    inspP0Sev: document.getElementById('insp-p0-sev'),
    inspP1Action: document.getElementById('insp-p1-action'),
    inspP1Sev: document.getElementById('insp-p1-sev'),
    inspP2Action: document.getElementById('insp-p2-action'),
    inspP2Sev: document.getElementById('insp-p2-sev'),
    inspDemotionBanner: document.getElementById('insp-demotion-banner'),
    demotionText: document.getElementById('demotion-text'),
    inspFinalAction: document.getElementById('insp-final-action'),
    receiptStatus: document.getElementById('receipt-status'),
    provReceipt: document.getElementById('prov-receipt'),

    // Provenance
    provEventId: document.getElementById('prov-event-id'),
    provCreated: document.getElementById('prov-created'),
    provSource: document.getElementById('prov-source'),
    provSchemaHash: document.getElementById('prov-schema-hash'),

    // Event Table
    eventTableBody: document.getElementById('event-table-body'),

    // Bottom Bar
    barApiStatus: document.getElementById('bar-api-status'),
    barStoreStatus: document.getElementById('bar-store-status'),
    barSelectedEvent: document.getElementById('bar-selected-event'),

    // Modal
    btnOpenRunDemo: document.getElementById('btn-open-run-demo'),
    btnRefresh: document.getElementById('btn-refresh'),
    runDemoModal: document.getElementById('run-demo-modal'),
    btnCloseModal: document.getElementById('btn-close-modal'),
    btnCancelModal: document.getElementById('btn-cancel-modal'),
    btnExecuteDemo: document.getElementById('btn-execute-demo'),
    demoSeed: document.getElementById('demo-seed'),
    demoPreset: document.getElementById('demo-preset'),
    demoPolicy: document.getElementById('demo-policy'),
    demoRowIdx: document.getElementById('demo-row-idx'),
  };

  // --- Helpers ---
  function formatActionClass(action) {
    if (!action) return 'none';
    const a = action.toLowerCase();
    if (a.includes('monitor')) return 'monitor';
    if (a.includes('rate_limit')) return 'rate_limit';
    if (a.includes('block')) return 'block_contain';
    return 'none';
  }

  function formatShortHash(h) {
    if (!h || h.length < 12) return h || '--';
    return `${h.substring(0, 8)}...${h.substring(h.length - 4)}`;
  }

  // --- Safe DOM Builders (XSS Prevention) ---

  function createDeviceRow(dev, latestAction, cVal, rVal, eventCount, isActive) {
    const item = document.createElement('div');
    item.className = `device-item ${isActive ? 'active' : ''}`;

    const top = document.createElement('div');
    top.className = 'device-top';

    const nameSpan = document.createElement('span');
    nameSpan.className = 'device-name';
    nameSpan.textContent = dev;

    const badgeSpan = document.createElement('span');
    badgeSpan.className = `badge ${formatActionClass(latestAction)}`;
    badgeSpan.textContent = latestAction;

    top.appendChild(nameSpan);
    top.appendChild(badgeSpan);

    const meta = document.createElement('div');
    meta.className = 'device-meta';

    // Span C
    const spanC = document.createElement('span');
    spanC.appendChild(document.createTextNode('C: '));
    const valC = document.createElement('span');
    valC.className = 'val';
    valC.textContent = String(cVal);
    spanC.appendChild(valC);

    // Span R
    const spanR = document.createElement('span');
    spanR.appendChild(document.createTextNode('R: '));
    const valR = document.createElement('span');
    valR.className = 'val';
    valR.textContent = String(rVal);
    spanR.appendChild(valR);

    // Span Events
    const spanEvents = document.createElement('span');
    spanEvents.appendChild(document.createTextNode('SHOWN: '));
    const valEvents = document.createElement('span');
    valEvents.className = 'val';
    valEvents.textContent = String(eventCount);
    spanEvents.appendChild(valEvents);

    meta.appendChild(spanC);
    meta.appendChild(spanR);
    meta.appendChild(spanEvents);

    item.appendChild(top);
    item.appendChild(meta);
    return item;
  }

  // --- Render Functions ---

  function renderHealth(health) {
    if (health.status === 'HEALTHY') {
      dom.statusDot.className = 'dot';
      dom.statusText.textContent = 'CONNECTED';
      dom.barApiStatus.textContent = 'CONNECTED (POLL 3s)';
      dom.barStoreStatus.textContent = `HEALTHY (SQLite, ${health.persistence?.event_count ?? 0} events)`;
    } else {
      dom.statusDot.className = 'dot degraded';
      dom.statusText.textContent = 'DEGRADED';
      dom.barApiStatus.textContent = 'DEGRADED';
      dom.barStoreStatus.textContent = 'DEGRADED';
    }
  }

  function renderOverviewMetrics(events, totalCount) {
    const total = totalCount !== undefined ? totalCount : events.length;
    let monitor = 0;
    let rateLimit = 0;
    let block = 0;
    let agree = 0;
    let disagree = 0;

    events.forEach((ev) => {
      const act = ev.final_action || '';
      if (act === 'MONITOR') monitor++;
      else if (act === 'RATE_LIMIT') rateLimit++;
      else if (act === 'BLOCK_CONTAIN') block++;

      const c = ev.detector_results?.detector_consensus?.c;
      if (c === 1) agree++;
      else if (c === 0) disagree++;
    });

    dom.metricTotalEvents.textContent = total.toString();
    dom.hdrEventCount.textContent = total.toString();
    dom.metricMonitorCount.textContent = monitor.toString();
    dom.metricRateLimitCount.textContent = rateLimit.toString();
    dom.metricBlockCount.textContent = block.toString();
    dom.metricAgreeCount.textContent = agree.toString();
    dom.metricDisagreeCount.textContent = disagree.toString();
  }

  function renderDeviceList() {
    dom.deviceList.replaceChildren();
    state.devices.forEach((dev) => {
      const devEvents = state.events.filter((e) => e.device_name === dev);
      const latest = devEvents[0] || null;
      const act = latest ? latest.final_action : 'NO MATCHES';
      const cVal = latest?.detector_results?.detector_consensus?.c ?? '--';
      const rVal = latest?.context?.composite_risk_r ?? '--';

      const item = createDeviceRow(
        dev,
        act,
        cVal,
        rVal,
        devEvents.length,
        state.filterDevice === dev
      );

      item.addEventListener('click', () => {
        if (state.filterDevice === dev) {
          state.filterDevice = '';
          dom.filterDevice.value = '';
        } else {
          state.filterDevice = dev;
          dom.filterDevice.value = dev;
        }
        refreshData();
      });

      dom.deviceList.appendChild(item);
    });
  }

  function renderSelectedEvent(ev) {
    if (!ev) {
      state.selectedEvent = null;
      dom.inspEventId.textContent = 'NO EVENT SELECTED';
      dom.inspDeviceName.textContent = '';
      dom.barSelectedEvent.textContent = 'NONE';
      dom.inspInputHash.textContent = '--';
      dom.inspIfScore.textContent = '--';
      dom.inspIfThresh.textContent = '--';
      dom.inspIfDec.textContent = '--';
      dom.inspAeSeed.textContent = '--';
      dom.inspAeScore.textContent = '--';
      dom.inspAeThresh.textContent = '--';
      dom.inspAeDec.textContent = '--';
      dom.inspCVal.textContent = '--';
      dom.inspCBadge.textContent = 'NO DATA';
      dom.inspCBadge.className = 'agreement-pill';
      dom.inspCtxV.textContent = '--';
      dom.inspCtxD.textContent = '--';
      dom.inspCtxR.textContent = '--';
      dom.inspCtxPreset.textContent = '--';
      dom.inspP0Action.textContent = '--';
      dom.inspP0Sev.textContent = '--';
      dom.inspP1Action.textContent = '--';
      dom.inspP1Sev.textContent = '--';
      dom.inspP2Action.textContent = '--';
      dom.inspP2Sev.textContent = '--';
      dom.inspDemotionBanner.style.display = 'none';
      dom.receiptStatus.textContent = 'RECEIPT UNAVAILABLE';
      dom.provReceipt.textContent = '--';
      dom.inspFinalAction.textContent = 'NO ACTION';
      dom.inspFinalAction.className = 'action-indicator';
      dom.provEventId.textContent = '--';
      dom.provCreated.textContent = '--';
      dom.provSource.textContent = '--';
      return;
    }

    state.selectedEvent = ev;
    dom.inspEventId.textContent = ev.event_id || 'TRANSIENT_RUN';
    dom.inspDeviceName.textContent = `(${ev.device_name})`;
    dom.barSelectedEvent.textContent = ev.event_id || 'TRANSIENT_RUN';

    // Stage 1
    dom.inspInputHash.textContent = formatShortHash(ev.canonical_input_hash);

    // Stage 2A: IF
    const ifRes = ev.detector_results?.isolation_forest || {};
    dom.inspIfScore.textContent = typeof ifRes.score === 'number' ? ifRes.score.toFixed(6) : '--';
    dom.inspIfThresh.textContent = typeof ifRes.threshold === 'number' ? ifRes.threshold.toFixed(6) : '--';
    dom.inspIfDec.textContent = ifRes.anomaly_decision === 1 ? 'ANOMALY (1)' : 'NORMAL (0)';
    dom.inspIfDec.className = `v ${ifRes.anomaly_decision === 1 ? 'red' : 'done'}`;

    // Stage 2B: AE
    const aeRes = ev.detector_results?.autoencoder || {};
    dom.inspAeSeed.textContent = `Seed ${aeRes.seed ?? 42}`;
    dom.inspAeScore.textContent = typeof aeRes.score === 'number' ? aeRes.score.toFixed(6) : '--';
    dom.inspAeThresh.textContent = typeof aeRes.threshold === 'number' ? aeRes.threshold.toFixed(6) : '--';
    dom.inspAeDec.textContent = aeRes.anomaly_decision === 1 ? 'ANOMALY (1)' : 'NORMAL (0)';
    dom.inspAeDec.className = `v ${aeRes.anomaly_decision === 1 ? 'red' : 'done'}`;

    // Stage 3: Consensus C
    const cVal = ev.detector_results?.detector_consensus?.c;
    dom.inspCVal.textContent = cVal !== undefined ? `C = ${cVal}` : '--';
    if (cVal === 1) {
      dom.inspCBadge.textContent = 'C=1 : MODEL AGREEMENT';
      dom.inspCBadge.className = 'agreement-pill agree';
    } else if (cVal === 0) {
      dom.inspCBadge.textContent = 'C=0 : MODEL DISAGREEMENT';
      dom.inspCBadge.className = 'agreement-pill disagree';
    } else {
      dom.inspCBadge.textContent = 'NO CONSENSUS';
      dom.inspCBadge.className = 'agreement-pill';
    }

    // Stage 4: Context
    const ctx = ev.context || {};
    dom.inspCtxV.textContent = ctx.vulnerability_score_v !== undefined ? `V = ${ctx.vulnerability_score_v}` : '--';
    dom.inspCtxD.textContent = ctx.device_criticality_d !== undefined ? `D = ${ctx.device_criticality_d}` : '--';
    dom.inspCtxR.textContent = ctx.composite_risk_r !== undefined ? `R = ${ctx.composite_risk_r}` : '--';
    dom.inspCtxPreset.textContent = ctx.preset || 'EXPLICIT';

    // Stage 5: Policies
    const pDec = ev.policy_decisions || {};
    const pSev = ev.policy_severities || {};
    dom.inspP0Action.textContent = pDec.P0 || '--';
    dom.inspP0Sev.textContent = pSev.P0 !== undefined ? pSev.P0 : '--';
    dom.inspP1Action.textContent = pDec.P1 || '--';
    dom.inspP1Sev.textContent = pSev.P1 !== undefined ? pSev.P1 : '--';
    dom.inspP2Action.textContent = pDec.P2 || '--';
    dom.inspP2Sev.textContent = pSev.P2 !== undefined ? pSev.P2 : '--';

    // Demotion highlight
    if (pDec.P1 && pDec.P2 && pDec.P1 !== pDec.P2) {
      dom.inspDemotionBanner.style.display = 'flex';
      dom.demotionText.textContent = `MODEL DISAGREEMENT (C=0) CAUSED P2 TO DEMOTE P1 ACTION FROM ${pDec.P1} TO ${pDec.P2}.`;
    } else {
      dom.inspDemotionBanner.style.display = 'none';
    }

    // Stage 6: Final Action
    const finalAct = ev.final_action || 'NO ACTION';
    dom.inspFinalAction.textContent = finalAct;
    dom.inspFinalAction.className = `action-indicator ${formatActionClass(finalAct)}`;

    dom.receiptStatus.textContent = ev.action_receipt?.status === 'SIMULATED' ? 'RECEIPT: SIMULATED' : 'RECEIPT UNAVAILABLE';
    dom.provReceipt.textContent = ev.action_receipt?.action_id || '--';

    // Provenance
    dom.provEventId.textContent = ev.event_id || '--';
    dom.provCreated.textContent = ev.created_at_utc || '--';
    dom.provSource.textContent = ev.source_identifier || 'DEMO_CLIENT';
  }

  function renderEventTable(events) {
    dom.eventTableBody.replaceChildren();
    if (events.length === 0) {
      const tr = document.createElement('tr');
      const td = document.createElement('td');
      td.colSpan = 9;
      td.style.textAlign = 'center';
      td.style.padding = '30px';
      td.style.color = 'var(--text-muted)';

      const titleDiv = document.createElement('div');
      titleDiv.className = 'empty-title';
      titleDiv.textContent = (state.filterDevice || state.filterAction) ? 'NO MATCHING DEMO EVENTS' : 'NO DEMO EVENTS RECORDED';

      const descDiv = document.createElement('div');
      descDiv.className = 'empty-desc';
      descDiv.style.marginTop = '4px';
      descDiv.textContent = (state.filterDevice || state.filterAction) ? 'Adjust filters to view other events.' : 'Click "+ RUN DEMO DECISION" to evaluate the governed fixture.';

      td.appendChild(titleDiv);
      td.appendChild(descDiv);
      tr.appendChild(td);
      dom.eventTableBody.appendChild(tr);
      return;
    }

    events.forEach((ev) => {
      const isSelected = state.selectedEvent && state.selectedEvent.event_id === ev.event_id;
      const tr = document.createElement('tr');
      tr.className = isSelected ? 'selected' : '';

      const timeStr = ev.created_at_utc ? ev.created_at_utc.replace('T', ' ').substring(0, 19) : '--';
      const cVal = ev.detector_results?.detector_consensus?.c ?? '-';
      const rVal = ev.context?.composite_risk_r ?? '-';
      const p0 = ev.policy_decisions?.P0 || '-';
      const p1 = ev.policy_decisions?.P1 || '-';
      const p2 = ev.policy_decisions?.P2 || '-';
      const act = ev.final_action || '-';
      const actCls = formatActionClass(act);

      // Safe cells
      const cells = [
        timeStr,
        ev.device_name || '--',
        cVal.toString(),
        rVal.toString(),
        p0,
        p1,
        p2,
      ];

      cells.forEach((text) => {
        const td = document.createElement('td');
        td.textContent = text;
        tr.appendChild(td);
      });

      // Action badge cell
      const tdAction = document.createElement('td');
      const badge = document.createElement('span');
      badge.className = `badge ${actCls}`;
      badge.textContent = act;
      tdAction.appendChild(badge);
      tr.appendChild(tdAction);

      // Short ID cell
      const tdId = document.createElement('td');
      tdId.style.fontFamily = 'var(--mono)';
      tdId.style.color = 'var(--accent)';
      tdId.textContent = formatShortHash(ev.event_id);
      tr.appendChild(tdId);

      tr.addEventListener('click', () => {
        renderSelectedEvent(ev);
        renderEventTable(state.events);
      });

      dom.eventTableBody.appendChild(tr);
    });
  }

  // --- Main Refresh Logic ---

  let refreshInProgress = false;
  async function refreshData() {
    if (refreshInProgress) return;
    refreshInProgress = true;
    let healthReachable = false;
    try {
      const health = await api.getHealth();
      healthReachable = true;
      renderHealth(health);
      const [eventsResp, failuresResp] = await Promise.all([
        api.listEvents(state.filterDevice, state.filterAction),
        fetch("/v1/failures?limit=1").then(r => { if (!r.ok) throw new Error("Failure history unavailable"); return r.json(); }),
      ]);
      const failure = failuresResp.items[0];
      document.getElementById("pipeline-failure-status").textContent = failure ? `LATEST FAILURE (RECORDED): ${failure.failure_stage} · last confirmed ${failure.last_confirmed_stage} · ${failure.correlation_id}` : "FAILURES: none recorded";

      state.events = eventsResp.items || [];

      renderOverviewMetrics(state.events, eventsResp.total_count);
      renderDeviceList();
      renderEventTable(state.events);

      // Verify selected event is still visible under current filters
      if (state.selectedEvent) {
        const stillVisible = state.events.find((e) => e.event_id === state.selectedEvent.event_id);
        if (stillVisible) {
          renderSelectedEvent(stillVisible);
        } else if (state.events.length > 0) {
          renderSelectedEvent(state.events[0]);
        } else {
          renderSelectedEvent(null);
        }
      } else if (state.events.length > 0) {
        renderSelectedEvent(state.events[0]);
      } else {
        renderSelectedEvent(null);
      }
      const selected = state.selectedEvent?.event_id;
      const stageEl = document.getElementById('prov-stages');
      if (selected) {
        const response = await fetch(`/v1/stages?correlation_id=${encodeURIComponent(selected)}&limit=6`);
        if (!response.ok) throw new Error('Stage history unavailable');
        const history = await response.json();
        stageEl.textContent = history.items.length ? history.items.map(item => item.stage).join(' → ') : 'NOT AVAILABLE FOR LEGACY EVENT';
      } else { stageEl.textContent = '--'; }
    } catch (err) {
      console.error('Error polling dashboard telemetry:', err);
      dom.statusDot.className = healthReachable ? 'dot degraded' : 'dot offline';
      dom.statusText.textContent = healthReachable ? 'DEGRADED' : 'OFFLINE';
      dom.barApiStatus.textContent = healthReachable ? 'CONNECTED (DATA UNAVAILABLE)' : 'API OFFLINE';
      dom.barStoreStatus.textContent = 'UNAVAILABLE';
      document.getElementById('pipeline-failure-status').textContent = 'FAILURE HISTORY: unavailable';
    } finally { refreshInProgress = false; }
  }

  async function refreshLabObservation() {
    try {
      const response = await fetch('/v1/lab/observation', {cache: 'no-store'});
      if (!response.ok) throw new Error('unavailable');
      const data = await response.json();
      document.getElementById('lab-status').textContent = data.status + (data.status === 'ACTIVE' ? ' (recent log; collector not verified)' : '');
      document.getElementById('lab-origin').textContent = data.origin;
      document.getElementById('lab-session').textContent = data.session_id || '—';
      document.getElementById('lab-count').textContent = data.session_id ? String(data.packet_count) : '—';
      const summary = data.capture_summary;
      document.getElementById('lab-summary').textContent = summary
        ? `Stopped ${summary.stop_timestamp_utc} · footer packets ${summary.observed_packet_count} · parse errors ${summary.parse_error_count} · queue drops ${summary.ingestion_queue_drop_count}`
        : data.status === 'ERROR' ? 'B5 capture log could not be read or validated.'
          : data.parse_error_count == null ? ''
            : `Parse errors ${data.parse_error_count} · queue drops ${data.ingestion_queue_drop_count}`;
      document.getElementById('lab-time').textContent = data.last_event_utc || '—';
      document.getElementById('lab-packets').textContent = data.packets.length ? data.packets.map(p => `${p.timestamp_utc} · ${p.src_ip || p.src_mac || '?'} → ${p.dst_ip || p.dst_mac || '?'} · ${p.protocol || '?'}`).join(' | ') : 'No packet observations.';
      document.getElementById('lab-devices').textContent = data.devices.length ? 'Devices: ' + data.devices.map(d => `${d.mac} (${d.ips.join(', ') || 'no IP'})`).join(' | ') : 'No discovered devices.';
    } catch (_) {
      document.getElementById('lab-status').textContent = 'ERROR';
      document.getElementById('lab-origin').textContent = '—';
      document.getElementById('lab-summary').textContent = 'B5 observation endpoint unavailable.';
      document.getElementById('lab-session').textContent = '—';
      document.getElementById('lab-count').textContent = '—';
      document.getElementById('lab-time').textContent = '—';
      document.getElementById('lab-packets').textContent = 'No packet observations.';
      document.getElementById('lab-devices').textContent = 'No discovered devices.';
    }
  }

  async function refreshLabShadow() {
    try {
      const response = await fetch('/v1/lab/shadow', {cache: 'no-store'});
      if (!response.ok) throw new Error('unavailable');
      const data = await response.json();
      document.getElementById('shadow-status').textContent = data.status;
      const row = data.items[0];
      document.getElementById('shadow-result').textContent = row
        ? `${row.source} · session ${row.session_id} · window ${row.window_id} · event-time [${row.window_start_epoch}, ${row.window_end_epoch}) · ${row.schema} · ${row.decision} · score ${row.score} / threshold ${row.threshold} · compute ${row.inference_latency_ms.toFixed(3)} ms · event-to-inference ${row.event_to_inference_ms === null ? 'NOT_AVAILABLE' : row.event_to_inference_ms.toFixed(3) + ' ms'} · model SHA-256 ${row.model_sha256} · config SHA-256 ${row.training_config_sha256} · source SHA-256 ${row.source_sha256} · features ${JSON.stringify(row.feature_names.map((name, i) => [name, row.features[i]]))} · SHADOW_NO_ACTION`
        : data.status === 'ERROR' ? 'V1 shadow store could not be read or validated.' : 'No experimental scores available.';
    } catch (_) {
      document.getElementById('shadow-status').textContent = 'ERROR';
      document.getElementById('shadow-result').textContent = 'V1 shadow endpoint unavailable.';
    }
  }

  async function refreshLabShadowV2() {
    try {
      const response = await fetch('/v1/lab/shadow-v2', {cache: 'no-store'});
      if (!response.ok) throw new Error('unavailable');
      const data = await response.json();
      document.getElementById('shadow-v2-status').textContent = data.status;
      const row = data.items[0];
      document.getElementById('shadow-v2-result').textContent = row
        ? `${row.source} · session ${row.session_id} · window ${row.window_id} · [${row.window_start_epoch}, ${row.window_end_epoch}) · ${row.model_version} · ${row.decision} · score ${row.score} / threshold ${row.threshold} · compute ${row.inference_latency_ms.toFixed(3)} ms · model ${row.model_sha256} · schema ${row.schema_sha256} · config ${row.config_sha256} · source ${row.source_sha256} · ${JSON.stringify(row.feature_names.map((name, i) => [name, row.features[i]]))} · SHADOW_NO_ACTION`
        : data.status === 'ERROR' ? 'V2 shadow store could not be read or validated.' : 'No V2 scores available.';
    } catch (_) {
      document.getElementById('shadow-v2-status').textContent = 'ERROR';
      document.getElementById('shadow-v2-result').textContent = 'V2 shadow endpoint unavailable.';
    }
  }

  async function refreshEnforcement() {
    const production = document.getElementById('production-enforcement');
    const history = document.getElementById('disposable-qualification');
    try {
      const response = await fetch('/v1/lab/enforcement', {cache: 'no-store'});
      if (!response.ok) throw new Error('unavailable');
      const data = await response.json();
      const proof = data.qualification;
      const replies = proof.echo_replies;
      production.textContent = `${data.production.status} · ${data.production.authorization}`;
      history.textContent = `${proof.source} · ${proof.scope} · ${proof.result} · run ${proof.run_id} · ${proof.finished_utc} · echo replies ${replies.before}/${replies.during}/${replies.after_expiry} (before/during/after expiry) · owned removal verified · production worker ${proof.production_worker}`;
    } catch (_) {
      production.textContent = 'NOT_AVAILABLE';
      history.textContent = 'R3-2C historical qualification record unavailable.';
    }
  }

  async function refreshMonitoring() {
    const health = document.getElementById('lab-monitor-health');
    try {
      const response = await fetch('/v1/lab/monitoring', {cache: 'no-store'});
      if (!response.ok) throw new Error('unavailable');
      const data = await response.json();
      health.hidden = data.status === 'NOT_AVAILABLE';
      const totals = data.completed_sessions == null ? '' : ` · ${data.completed_sessions} finalized · ${data.failed_sessions} failed · queue capacity ${data.queue_capacity} · retained session limit ${data.retention_sessions}`;
      const last = data.last_capture?.session;
      const counts = last ? ` · last finalized ${last.capture_session_id} · packets ${last.observed_packet_count} · parse errors ${last.parse_error_count} · queue drops ${last.ingestion_queue_drop_count}` : '';
      health.textContent = `Supervisor ${data.status}${data.reason ? ' · ' + data.reason : ''}${totals}${counts}`;
    } catch (_) {
      health.hidden = false;
      health.textContent = 'Supervisor status unavailable.';
    }
  }

  let labRefreshInProgress = false;

  async function refreshLabViews() {
    if (labRefreshInProgress) return;
    labRefreshInProgress = true;
    try {
      await Promise.all([refreshLabObservation(), refreshLabShadow(), refreshLabShadowV2(), refreshEnforcement(), refreshMonitoring()]);
    } finally {
      labRefreshInProgress = false;
    }
  }

  // --- Initialization ---

  async function init() {
    refreshLabViews();
    setInterval(refreshLabViews, 3000);
    try {
      // 1. Load capabilities & devices
      const [devices, caps] = await Promise.all([api.getDevices(), api.getCapabilities()]);
      state.devices = devices;
      dom.hdrDeviceCount.textContent = devices.length.toString();

      // Populate filter select
      dom.filterDevice.replaceChildren();
      const optAll = document.createElement('option');
      optAll.value = '';
      optAll.textContent = 'ALL DEVICES';
      dom.filterDevice.appendChild(optAll);

      devices.forEach((dev) => {
        const optFilter = document.createElement('option');
        optFilter.value = dev;
        optFilter.textContent = dev;
        dom.filterDevice.appendChild(optFilter);
      });

      // 2. Initial Data Refresh
      await refreshData();

      // 3. Start Polling
      state.pollTimer = setInterval(refreshData, state.pollIntervalMs);
    } catch (err) {
      console.error('Initialization error:', err);
      dom.statusDot.className = 'dot offline';
      dom.statusText.textContent = 'INITIALIZATION ERROR';
    }
  }

  // --- Event Listeners ---

  dom.btnRefresh.addEventListener('click', () => {
    refreshData();
  });

  dom.filterDevice.addEventListener('change', (e) => {
    state.filterDevice = e.target.value;
    refreshData();
  });

  dom.filterAction.addEventListener('change', (e) => {
    state.filterAction = e.target.value;
    refreshData();
  });

  // Modal handlers
  dom.btnOpenRunDemo.addEventListener('click', () => {
    dom.runDemoModal.classList.add('open');
  });

  function closeModal() {
    dom.runDemoModal.classList.remove('open');
  }

  dom.btnCloseModal.addEventListener('click', closeModal);
  dom.btnCancelModal.addEventListener('click', closeModal);

  dom.btnExecuteDemo.addEventListener('click', async () => {
    const payload = {
      ae_seed: parseInt(dom.demoSeed.value, 10),
      context_preset: dom.demoPreset.value,
      policy: dom.demoPolicy.value,
      row_index: parseInt(dom.demoRowIdx.value, 10),
      persist: true,
    };

    dom.btnExecuteDemo.disabled = true;
    dom.btnExecuteDemo.textContent = 'RUNNING...';

    try {
      const resp = await api.runDemo(payload);
      closeModal();
      await refreshData();
      if (resp.decision_record) {
        renderSelectedEvent(resp.decision_record);
      }
    } catch (err) {
      alert(`Demo Execution Error: ${err.message}`);
    } finally {
      dom.btnExecuteDemo.disabled = false;
      dom.btnExecuteDemo.textContent = 'RUN EVALUATION';
    }
  });

  // Start
  init();
})();
